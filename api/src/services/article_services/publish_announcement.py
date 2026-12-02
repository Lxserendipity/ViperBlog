from pathlib import Path
from shutil import rmtree
from tempfile import TemporaryDirectory
from uuid import uuid4

from flask import current_app, g, request, url_for
from PIL import Image, UnidentifiedImageError
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from models.database.article_operation import Article
from models.database.base import SessionLocal
from models.database.feed_revision import bump_feed_revision
from models.database.user_operation import ADMIN_PERMISSION_LEVEL, UserAuth
from schemas.article_info_schemas import ArticleInfoCheck
from services.file_services.upload_file import _filename
from utils.response import response as res


def publish_announcement():
    try:
        info = ArticleInfoCheck.model_validate_json(request.form.get('article', ''))
        content = request.form.get('content', '')
        if not content.strip() or '\0' in content:
            raise ValueError
        files = request.files.getlist('images')
        sources = request.form.getlist('imageUrls')
        if (len(files) != len(sources) or len(set(sources)) != len(sources)
                or any(not url.startswith('blob:') or len(url) > 2048 or url not in content for url in sources)):
            raise ValueError
        cover = request.files.get('cover')
        images = [(file, Path(_filename(file, 'resources')).suffix) for file in files]
        cover_ext = Path(_filename(cover, 'cover')).suffix if cover else None
    except (ValidationError, ValueError, OSError, SyntaxError, UnidentifiedImageError, Image.DecompressionBombError):
        return res(100102, 400, '请检查公告信息、正文与图片格式')

    root = Path(current_app.config['UPLOAD_FOLDER']).resolve()
    moved = None
    try:
        with TemporaryDirectory(dir=root) as temp, SessionLocal.begin() as session:
            author = session.get(UserAuth, g.admin_uuid, with_for_update=True)
            if not author or author.PermissionLevel < ADMIN_PERMISSION_LEVEL:
                raise PermissionError
            article = Article(AuthorUUID=author.UUID, Title=info.title, Summary=info.summary,
                              ReadingTime=info.readingTime, Tags=','.join(info.tags or []),
                              Category='公告', IsAnnouncement=True, CreatedAsAnnouncement=True, URL='', CoverLink='')
            session.add(article)
            session.flush()
            prefix = f'article/{article.ArticleId}'
            folder = Path(temp) / 'files'
            (folder / 'markdown').mkdir(parents=True)
            if images:
                (folder / 'resources').mkdir()
            for source, (file, extension) in zip(sources, images):
                name = f'{uuid4().hex}{extension}'
                file.save(folder / 'resources' / name)
                url = url_for('static', filename=f'{prefix}/resources/{name}')
                content = content.replace(source, url)
            if cover_ext:
                (folder / 'cover').mkdir()
                name = f'cover{cover_ext}'
                cover.save(folder / 'cover' / name)
                article.CoverLink = url_for('static', filename=f'{prefix}/cover/{name}')
            (folder / 'markdown' / 'announcement.md').write_text(content, encoding='utf-8')
            article.URL = url_for('static', filename=f'{prefix}/markdown/announcement.md')
            bump_feed_revision(session)
            session.flush()
            parent = root / 'article'
            if parent.resolve() != parent:
                raise OSError('Invalid article directory')
            parent.mkdir(exist_ok=True)
            # The database publishes the article only after its complete directory is in place.
            article_id = article.ArticleId
            destination = parent / str(article_id)
            folder.rename(destination)
            moved = destination
        return res(200201, 201, 'Success', {'articleId': article.ArticleId})
    except PermissionError:
        return res(400101, 403, '需要管理员权限')
    except (OSError, SQLAlchemyError):
        if moved is not None:
            # A lost commit reply can mean success. Only delete files after confirming a rollback.
            try:
                with SessionLocal() as check:
                    if check.get(Article, article_id) is not None:
                        return res(200201, 201, 'Success', {'articleId': article_id})
                    rmtree(moved)
            except (SQLAlchemyError, OSError):
                current_app.logger.exception('Could not reconcile announcement files for %s', article_id)
        current_app.logger.exception('Could not store announcement')
        return res(700101, 500, '公告文件保存失败')
