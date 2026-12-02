from flask import Blueprint, g, request
from sqlalchemy import and_, false, func, literal, or_
from sqlalchemy.exc import IntegrityError

from models.database.article_operation import Article, _serialize_article
from models.database.base import SessionLocal
from models.database.columns import ArticleColumn, ColumnArticle
from models.database.feed_revision import bump_feed_revision
from models.database.user_operation import (
    ADMIN_PERMISSION_LEVEL, TITLE_OFFICIAL, UserAuth, UserProfile, can_manage_target, require_owner_or_admin,
)
from services.article_services.publish_announcement import publish_announcement
from services.article_services.article_list_getter import _pagination
from utils.response import response as res
from .admin import admin_bp, requires_admin

columns_bp = Blueprint('Columns', __name__)


@columns_bp.get('')
def list_columns():
    with SessionLocal() as session:
        rows = session.query(
            ArticleColumn.Id, ArticleColumn.Name, func.count(ColumnArticle.ArticleId),
        ).outerjoin(ColumnArticle).group_by(ArticleColumn.Id, ArticleColumn.Name).order_by(ArticleColumn.Id)
        return res(400203, 200, 'Success', [
            {'id': key, 'name': name, 'articleCount': count} for key, name, count in rows
        ])


@admin_bp.get('/columns')
@requires_admin
def admin_columns():
    return list_columns()


@admin_bp.post('/columns')
@requires_admin
def create_column():
    data = request.get_json(silent=True)
    name = data.get('name') if isinstance(data, dict) else None
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 255:
        return res(100102, 400, '专栏名称须为 1 至 255 个字符')
    try:
        with SessionLocal.begin() as session:
            column = ArticleColumn(Name=name.strip())
            session.add(column)
            session.flush()
            result = {'id': column.Id, 'name': column.Name, 'articleCount': 0}
    except IntegrityError as error:
        if error.orig.args[0] != 1062:
            raise
        return res(100102, 409, '专栏名称已存在')
    return res(400203, 201, 'Success', result)


@admin_bp.delete('/columns/<int:column_id>')
@requires_admin
def delete_column(column_id):
    with SessionLocal.begin() as session:
        column = session.get(ArticleColumn, column_id, with_for_update=True)
        if column is None:
            return res(100106, 404, '专栏不存在')
        session.delete(column)
    return res(400203, 200, 'Success')


@columns_bp.get('/<int:column_id>/articles')
def column_members(column_id):
    return _list_articles(column_id, members_only=True)


@admin_bp.get('/articles')
@requires_admin
def search_articles():
    column_id = request.args.get('columnId', type=int)
    if 'columnId' in request.args and (not column_id or not 0 < column_id <= 2147483647):
        return res(100102, 400, '无效的专栏编号')
    members_only = request.args.get('members') == '1'
    if members_only and column_id is None:
        return res(100102, 400, '请选择专栏')
    return _list_articles(column_id, members_only, admin=True)


def _list_articles(column_id, members_only, admin=False):
    try:
        page, limit = _pagination('columns')
    except ValueError:
        return res(100102, 400, '无效的页码')
    search = request.args.get('q', '').strip()
    field = request.args.get('field', 'all')
    fields = {
        'title': (Article.Title,), 'author': (UserAuth.Username, UserAuth.Nickname),
        'category': (Article.Category,), 'tag': (Article.Tags,), 'id': (),
    }
    if field != 'all' and field not in fields:
        return res(100102, 400, '搜索字段无效')
    if len(search) > 80:
        return res(100102, 400, '搜索内容不能超过 80 个字符')
    with SessionLocal() as session:
        if column_id is not None and session.get(ArticleColumn, column_id) is None:
            return res(100106, 404, '专栏不存在')
        rows = session.query(Article, UserAuth, UserProfile.TitleType).outerjoin(Article.author).outerjoin(
            UserProfile, UserProfile.UUID == Article.AuthorUUID,
        )
        if column_id is not None:
            rows = rows.outerjoin(ColumnArticle, and_(
                ColumnArticle.ArticleId == Article.ArticleId, ColumnArticle.ColumnId == column_id,
            )).add_columns(ColumnArticle.ArticleId)
            if members_only:
                rows = rows.filter(ColumnArticle.ArticleId.isnot(None))
        else:
            rows = rows.add_columns(literal(None))
        if admin and request.args.get('official') == '1':
            rows = rows.filter(or_(UserProfile.TitleType == TITLE_OFFICIAL,
                                   Article.CreatedAsAnnouncement.is_(True)))
        if search:
            selected = (column for group in fields.values() for column in group) if field == 'all' else fields[field]
            matches = [column.contains(search, autoescape=True) for column in selected]
            if field in ('all', 'id') and search.isascii() and search.isdigit() and int(search) <= 2147483647:
                matches.append(Article.ArticleId == int(search))
            rows = rows.filter(or_(false(), *matches))
        total = rows.count()
        rows = rows.order_by(Article.PublishedDateTime.desc(), Article.ArticleId.desc()).offset((page - 1) * limit).limit(limit)
        actor_level = session.get(UserAuth, g.admin_uuid).PermissionLevel if admin else None
        items = []
        for article, owner, title_type, linked in rows:
            item = {
                **_serialize_article(article), 'publishedAt': article.PublishedDateTime.isoformat(),
                'username': owner.Username if owner else '', 'nickname': (owner.Nickname or owner.Username) if owner else '已注销用户',
                'titleType': title_type or 'normal', 'isAnnouncement': article.IsAnnouncement,
            }
            if admin:
                item['inColumn'] = linked is not None
                item['canManage'] = can_manage_target(g.admin_uuid, actor_level, owner, admin_only=True)
            items.append(item)
    return res(400203, 200, 'Success', {'items': items, 'total': total, 'page': page, 'limit': limit})


def _managed_article(session, article_id):
    article = session.get(Article, article_id, with_for_update=True)
    if article:
        owner = session.get(UserAuth, article.AuthorUUID, with_for_update=True) if article.AuthorUUID else None
        require_owner_or_admin(session, g.admin_uuid, owner, admin_only=True)
    return article


@admin_bp.route('/columns/<int:column_id>/articles/<int:article_id>', methods=['PUT', 'DELETE'])
@requires_admin
def change_membership(column_id, article_id):
    with SessionLocal.begin() as session:
        if session.get(ArticleColumn, column_id, with_for_update=True) is None:
            return res(100106, 404, '专栏不存在')
        if _managed_article(session, article_id) is None:
            return res(100106, 404, '文章不存在')
        link = session.get(ColumnArticle, (column_id, article_id))
        if request.method == 'PUT' and link is None:
            session.add(ColumnArticle(ColumnId=column_id, ArticleId=article_id))
        if request.method == 'DELETE' and link is not None:
            session.delete(link)
    return res(400203, 200, 'Success')


@admin_bp.patch('/articles/<int:article_id>/announcement')
@requires_admin
def set_announcement(article_id):
    data = request.get_json(silent=True)
    enabled = data.get('isAnnouncement') if isinstance(data, dict) else None
    if not isinstance(enabled, bool):
        return res(100102, 400, '公告状态无效')
    with SessionLocal.begin() as session:
        article = _managed_article(session, article_id)
        if article is None:
            return res(100106, 404, '文章不存在')
        profile = session.get(UserProfile, article.AuthorUUID, with_for_update=True) if article.AuthorUUID else None
        admin_author = bool(article.AuthorUUID) and session.get(UserAuth, article.AuthorUUID).PermissionLevel >= ADMIN_PERMISSION_LEVEL
        if enabled and not (article.CreatedAsAnnouncement and admin_author) and (profile is None or profile.TitleType != TITLE_OFFICIAL):
            return res(100102, 400, '请从官方作者的文章中选择，或直接新建公告')
        if article.IsAnnouncement != enabled:
            article.IsAnnouncement = enabled
            bump_feed_revision(session)
    return res(400203, 200, 'Success', {'articleId': article_id, 'isAnnouncement': enabled})


@admin_bp.post('/announcements')
@requires_admin
def create_announcement():
    return publish_announcement()
