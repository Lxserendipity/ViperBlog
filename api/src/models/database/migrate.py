"""Run against the configured database with DB_AUTO_CREATE=false."""
from hashlib import sha256

from sqlalchemy import inspect, text

import config
from .base import Base, engine


def _columns(connection, table):
    return {column['name']: column for column in inspect(connection).get_columns(table)}


def _ensure_index(connection, table, name, columns, unique=False):
    indexes = inspect(connection).get_indexes(table)
    if any(index['column_names'] == columns and (not unique or index['unique']) for index in indexes):
        return
    kind = 'UNIQUE INDEX' if unique else 'INDEX'
    fields = ', '.join(f'`{column}`' for column in columns)
    connection.execute(text(f'ALTER TABLE `{table}` ADD {kind} `{name}` ({fields})'))


def _reject_duplicates(connection, table, columns):
    fields = ', '.join(f'`{column}`' for column in columns)
    count = connection.execute(text(
        f'SELECT COUNT(*) FROM (SELECT {fields} FROM `{table}` '
        f'GROUP BY {fields} HAVING COUNT(*) > 1) AS duplicated'
    )).scalar_one()
    if count:
        raise RuntimeError(f'{table} ({fields}): {count} duplicate groups require manual resolution')


def _migrate_columns(connection):
    for table in ('article_column', 'column_article'):
        Base.metadata.tables[table].create(connection, checkfirst=True)
    article_fields = _columns(connection, 'articles')
    if 'CreatedAsAnnouncement' not in article_fields:
        connection.execute(text('ALTER TABLE articles ADD CreatedAsAnnouncement BOOLEAN NOT NULL DEFAULT 0'))
    if 'IsAnnouncement' not in article_fields:
        connection.execute(text('ALTER TABLE articles ADD IsAnnouncement BOOLEAN NOT NULL DEFAULT 0'))
    connection.execute(text('CREATE TABLE IF NOT EXISTS schema_migration (Name VARCHAR(100) PRIMARY KEY)'))
    key = {'key': 'article_columns_v1'}
    if connection.execute(text('SELECT Name FROM schema_migration WHERE Name=:key'), key).first():
        return
    connection.execute(text("""
        INSERT INTO article_column (Name)
        SELECT DISTINCT TRIM(Category) FROM articles
        WHERE TRIM(Category) NOT IN ('', '未分类', '公告', '官方公告', '站点公告')
        ON DUPLICATE KEY UPDATE Name=article_column.Name
    """))
    connection.execute(text("""
        INSERT INTO column_article (ColumnId, ArticleId)
        SELECT c.Id, a.ArticleId FROM articles a JOIN article_column c ON c.Name=TRIM(a.Category)
        ON DUPLICATE KEY UPDATE ArticleId=column_article.ArticleId
    """))
    connection.execute(text("""
        UPDATE articles a JOIN user_profile p ON p.UUID=a.AuthorUUID
        SET a.IsAnnouncement=1 WHERE p.TitleType='official' AND TRIM(a.Category) IN ('公告', '官方公告', '站点公告')
    """))
    connection.execute(text('INSERT INTO feed_revision (Id, Version) VALUES (1, 1) ON DUPLICATE KEY UPDATE Version=Version+1'))
    connection.execute(text('INSERT INTO schema_migration (Name) VALUES (:key)'), key)
    connection.commit()


def migrate():
    # MySQL DDL commits implicitly. Serialize migration runs and check each statement's state on retry.
    lock = 'lxsbbs:' + sha256(config.MYSQL_DATABASE.encode()).hexdigest()[:48]
    with engine.connect() as connection:
        if connection.execute(text('SELECT GET_LOCK(:lock, 15)'), {'lock': lock}).scalar_one() != 1:
            raise RuntimeError('Could not acquire the schema migration lock')
        try:
            schemas = {'user_auth', 'user_profile', 'user_follow', 'articles', 'token'}
            existing = schemas.intersection(inspect(connection).get_table_names())
            if not existing:
                Base.metadata.create_all(connection)
                _migrate_columns(connection)
                return
            if existing != schemas:
                raise RuntimeError(f'Incomplete legacy schema, missing {sorted(schemas - existing)}')

            for column in ('Email', 'Username'):
                _reject_duplicates(connection, 'user_auth', [column])
            follow_pk = inspect(connection).get_pk_constraint('user_follow')['constrained_columns']
            if follow_pk not in ([], ['FromUUID', 'ToUUID']):
                raise RuntimeError(f'Unexpected user_follow primary key: {follow_pk}')
            if not follow_pk:
                _reject_duplicates(connection, 'user_follow', ['FromUUID', 'ToUUID'])
            token_pk = inspect(connection).get_pk_constraint('token')['constrained_columns']
            if token_pk not in ([], ['RefreshToken']):
                raise RuntimeError(f'Unexpected token primary key: {token_pk}')
            if 'SessionId' not in _columns(connection, 'token'):
                connection.execute(text('ALTER TABLE token ADD SessionId VARCHAR(36) NULL'))
            connection.execute(text('DELETE FROM token WHERE SessionId IS NULL'))
            connection.commit()
            if not token_pk:
                _reject_duplicates(connection, 'token', ['RefreshToken'])

            for column in ('Email', 'Username'):
                _ensure_index(connection, 'user_auth', 'uq_user_auth_' + column.lower(), [column], unique=True)
            if not follow_pk:
                connection.execute(text('ALTER TABLE user_follow ADD PRIMARY KEY (FromUUID, ToUUID)'))
            token_type = _columns(connection, 'token')['RefreshToken']['type']
            if token_type.length < 512 or token_type.collation != 'utf8mb4_bin':
                connection.execute(text(
                    'ALTER TABLE token MODIFY RefreshToken VARCHAR(512) '
                    'CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL'
                ))
            if not token_pk:
                connection.execute(text('ALTER TABLE token ADD PRIMARY KEY (RefreshToken)'))
            _ensure_index(connection, 'token', 'uq_token_session_id', ['SessionId'], unique=True)

            user = _columns(connection, 'user_auth')
            if getattr(user['Email']['type'], 'length', 0) < 50:
                connection.execute(text('ALTER TABLE user_auth MODIFY Email VARCHAR(50) NOT NULL'))
            if 'EmailVerifiedAt' not in user:
                connection.execute(text('ALTER TABLE user_auth ADD EmailVerifiedAt DATETIME NULL'))
            # The real legacy database stores several date formats as text. Keep the original values.
            if not getattr(user['LastLoginAt']['type'], 'length', None):
                connection.execute(text('ALTER TABLE user_auth MODIFY LastLoginAt VARCHAR(255) NULL'))

            profile = _columns(connection, 'user_profile')
            if 'Title' not in profile:
                connection.execute(text('ALTER TABLE user_profile ADD Title VARCHAR(30) NULL'))
            if 'TitleType' not in profile:
                connection.execute(text(
                    "ALTER TABLE user_profile ADD TitleType VARCHAR(8) NOT NULL DEFAULT 'normal'"
                ))
            if 'Homepage' not in profile:
                connection.execute(text('ALTER TABLE user_profile ADD Homepage VARCHAR(255) NULL'))
            if 'CanHostPermanent' not in profile:
                connection.execute(text('ALTER TABLE user_profile ADD CanHostPermanent BOOLEAN NOT NULL DEFAULT 0'))
            constraints = inspect(connection).get_check_constraints('user_profile')
            if not any(item['name'] == 'ck_user_profile_title_type' for item in constraints):
                connection.execute(text(
                    "ALTER TABLE user_profile ADD CONSTRAINT ck_user_profile_title_type "
                    "CHECK (BINARY TitleType IN ('normal', 'official'))"
                ))

            article = _columns(connection, 'articles')
            if not article['AuthorUUID']['nullable']:
                connection.execute(text(f"ALTER TABLE articles MODIFY AuthorUUID {article['AuthorUUID']['type'].compile(dialect=connection.dialect)} NULL"))
            if getattr(article['Category']['type'], 'length', 0) < 255:
                connection.execute(text(
                    "ALTER TABLE articles MODIFY Category VARCHAR(255) NULL DEFAULT '未分类'"
                ))
            for table, field in (
                ('user_profile', 'CreatedAt'), ('user_follow', 'FollowTime'),
                ('articles', 'PublishedDateTime'), ('articles', 'UpdateDateTime'),
            ):
                column = _columns(connection, table)[field]
                if column['default'] is None:
                    nullability = 'NULL' if column['nullable'] else 'NOT NULL'
                    connection.execute(text(
                        f'ALTER TABLE `{table}` MODIFY `{field}` {column["type"]} '
                        f'{nullability} DEFAULT CURRENT_TIMESTAMP'
                    ))

            for table, name, columns in (
                ('user_profile', 'ix_user_profile_title_type', ['TitleType', 'UUID']),
                ('user_follow', 'ix_user_follow_to', ['ToUUID']),
                ('articles', 'ix_articles_published', ['PublishedDateTime', 'ArticleId']),
                ('articles', 'ix_articles_author_published', ['AuthorUUID', 'PublishedDateTime', 'ArticleId']),
            ):
                _ensure_index(connection, table, name, columns)
            for name in ('feed_revision', 'site_settings', 'hosted_image'):
                Base.metadata.tables[name].create(connection, checkfirst=True)
            site = _columns(connection, 'site_settings')
            for field, definition in (
                ('Favicon', 'MEDIUMBLOB'), ('FaviconHash', 'VARCHAR(64)'),
                ('HomeTitle', 'VARCHAR(80)'), ('BrowserTitle', 'VARCHAR(80)'),
                ('SMTPHost', 'VARCHAR(253)'), ('SMTPPort', 'INT'), ('SMTPSecurity', 'VARCHAR(8)'),
                ('SMTPUsername', 'VARCHAR(254)'), ('SMTPSecret', 'VARBINARY(2048)'), ('SMTPTestAt', 'DATETIME'),
            ):
                if field not in site:
                    connection.execute(text(f'ALTER TABLE site_settings ADD `{field}` {definition} NULL'))
            hosted = _columns(connection, 'hosted_image')
            if 'OwnerUUID' not in hosted:
                connection.execute(text('ALTER TABLE hosted_image ADD OwnerUUID VARCHAR(36) NULL'))
            if 'UploadedAt' not in hosted:
                connection.execute(text('ALTER TABLE hosted_image ADD UploadedAt DATETIME NULL'))
            _ensure_index(connection, 'hosted_image', 'ix_hosted_image_owner_uploaded',
                          ['OwnerUUID', 'UploadedAt', 'Id'])
            _migrate_columns(connection)
        finally:
            connection.execute(text('SELECT RELEASE_LOCK(:lock)'), {'lock': lock})


if __name__ == '__main__':
    if config.DB_AUTO_CREATE:
        raise SystemExit('Set DB_AUTO_CREATE=false before running this migration')
    migrate()
    print('LxsBBS schema is up to date')
