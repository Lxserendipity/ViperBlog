from pymysql import DatabaseError
from datetime import datetime

from sqlalchemy import Boolean, Column, Integer, String, DateTime, ForeignKey, INT, Index, case, func, literal_column, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import relationship

from .base import Base, SessionLocal
from .feed_revision import bump_feed_revision
from .user_operation import (
    ADMIN_PERMISSION_LEVEL, TITLE_OFFICIAL, UserAuth, UserFollow, UserNotFoundError, UserProfile, can_manage_target,
    require_owner_or_admin, title_info,
)


class ArticleNotFoundError(Exception):
    pass


class Article(Base):
    __tablename__ = "articles"

    ArticleId = Column(Integer, primary_key=True, autoincrement=True)  # 主键，自增
    Title = Column(String(30), nullable=False)                         # 标题
    AuthorUUID = Column(String(255), ForeignKey("user_auth.UUID"))  # 注销后保留文章，解除署名
    PublishedDateTime = Column(DateTime, nullable=False, server_default=func.now())               # 发布时间
    Category = Column(String(255), default="未分类", server_default="未分类")                   # 分类
    IsAnnouncement = Column(Boolean, nullable=False, server_default="0")
    CreatedAsAnnouncement = Column(Boolean, nullable=False, server_default="0")
    Tags = Column(String(255))                                         # 标签（建议后续拆分成多对多表）
    Summary = Column(String(200), nullable=False)                      # 摘要
    URL = Column(String(255), nullable=False)                          # 文章链接
    UpdateDateTime = Column(DateTime, nullable=False, server_default=func.now())                  # 更新时间
    CoverLink = Column(String(255), nullable=False)                    # 封面链接
    ReadingTime = Column(INT, nullable=False)
    # 关系映射（假设有 UserAuth 表）
    author = relationship("UserAuth", backref="articles")

    __table_args__ = (
        Index('ix_articles_published', 'PublishedDateTime', 'ArticleId'),
        Index('ix_articles_author_published', 'AuthorUUID', 'PublishedDateTime', 'ArticleId'),
    )

    def __repr__(self):
        return f"<Article(ArticleId={self.ArticleId}, Title='{self.Title}', AuthorUUID='{self.AuthorUUID}')>"

def _serialize_article(article):
    """列表接口统一的文章序列化。

    原来三个函数各自内嵌一份一模一样的 serialize_article，
    其中推荐接口那份写的是 `article.Tags.split(",")`，Tags 允许为 NULL，
    一篇没有标签的文章就会让整个首页接口 500。这里统一并做空值保护。
    """
    return {
        'articleId': article.ArticleId,
        'title': article.Title,
        'publishedDate': article.PublishedDateTime.strftime("%b %d, %Y"),
        'category': article.Category,
        'tags': article.Tags.split(",") if article.Tags else [],
        'summary': article.Summary,
        'coverLink': article.CoverLink,
        'readingTime': article.ReadingTime,
    }


def get_article_feed(feed, page, limit, user_uuid=None, query=''):
    if feed == 'search' and not query:
        return [], 0
    with SessionLocal() as session:
        articles = session.query(
            Article, UserAuth.Username, UserAuth.Nickname, UserProfile.AvatarLink,
            UserProfile.Title, UserProfile.TitleType,
        ).outerjoin(Article.author).outerjoin(UserProfile, UserProfile.UUID == Article.AuthorUUID)
        date = Article.PublishedDateTime
        if feed in ('recommendations', 'followings') and user_uuid:
            followed = session.query(UserFollow).filter(
                UserFollow.FromUUID == user_uuid, UserFollow.ToUUID == Article.AuthorUUID,
            ).exists()
            if feed == 'followings':
                articles = articles.filter(followed)
            else:
                # Followed authors get a three-day lead. The score is time-independent for a given snapshot.
                date = case((followed, func.timestampadd(literal_column('DAY'), 3, date)), else_=date)
        if feed == 'official':
            articles = articles.filter(Article.IsAnnouncement.is_(True), or_(
                UserProfile.TitleType == TITLE_OFFICIAL,
                Article.CreatedAsAnnouncement.is_(True) & (UserAuth.PermissionLevel >= ADMIN_PERMISSION_LEVEL),
            ))
        if feed == 'search':
            for term in query.split():
                articles = articles.filter(or_(*(
                    field.contains(term, autoescape=True) for field in (Article.Title, Article.Summary, Article.Tags)
                )))
        total = articles.count() if limit is not None else None
        articles = articles.order_by(date.desc(), Article.ArticleId.desc())
        if limit is not None:
            articles = articles.offset((page - 1) * limit).limit(limit)
        rows = [
            {
                **_serialize_article(article),
                'publishedAt': article.PublishedDateTime.isoformat(),
                'authorUsername': username or '',
                'authorNickname': nickname or username or '已注销用户',
                'authorAvatarLink': avatar,
                'authorTitle': title,
                'authorTitleType': title_type or 'normal',
            }
            for article, username, nickname, avatar, title, title_type in articles
        ]
        return rows, len(rows) if total is None else total


def get_author_UUID(article_id):
    Session = SessionLocal()
    try:
        article_query = Session.query(Article).filter(Article.ArticleId == article_id).first()
        # 原实现直接取 article_query.author.UUID，文章不存在时抛
        # AttributeError 而不是 ArticleNotFoundError，调用方无法正确处理
        if article_query is None:
            raise ArticleNotFoundError
        return article_query.AuthorUUID
    finally:
        Session.close()

def get_user_articles(target_username):
    Session = SessionLocal()
    try:
        user_info = Session.query(UserAuth).filter(UserAuth.Username == target_username).first()
        if user_info is None:
            raise UserNotFoundError

        article_query = (
            Session.query(Article)
            .filter(Article.AuthorUUID == user_info.UUID)
            .order_by(Article.PublishedDateTime.desc(), Article.ArticleId.desc())
            .all()
        )
        return [_serialize_article(post) for post in article_query]
    finally:
        Session.close()

def get_the_article_details(article_id, requester_uuid=None):
    """文章详情。requester_uuid 用于判断当前访问者是否已关注作者。

    原实现的判断写成
        any(f.FromUUID == article_query.AuthorUUID for f in article_query.author.followers)
    即"作者是否关注了自己"，与访问者无关，因此 is_following 永远是 False
    （除非用户自己关注自己）。现在改为与访问者 UUID 比较。
    """
    Session = SessionLocal()
    try:
        article_query = Session.query(Article).filter(Article.ArticleId == article_id).first()
        if article_query is None:
            raise ArticleNotFoundError
        author = article_query.author
        profile = author.profile if author else None
        is_following = bool(requester_uuid and author) and Session.get(UserFollow, (requester_uuid, article_query.AuthorUUID)) is not None
        requester = Session.get(UserAuth, requester_uuid) if requester_uuid else None
        data = {
            'authorInfo': {
                **title_info(profile),
                'authorNickname': (author.Nickname or author.Username) if author else '已注销用户',
                'authorUsername': author.Username if author else '',
                'authorAvatarLink': profile.AvatarLink if profile else None,
                'is_following': is_following
            },
            'articleInfo': {
                'articleId': article_query.ArticleId,
                'title': article_query.Title,
                'publishedDateTime': article_query.PublishedDateTime.strftime("%Y年%m月%d日 %H:%M:%S"),
                'category': article_query.Category,
                'tags': article_query.Tags.split(",") if article_query.Tags else [],
                'summary': article_query.Summary,
                'URL': article_query.URL,
                'updateDataTime': article_query.UpdateDateTime.strftime("%Y年%m月%d日 %H:%M:%S"),
                'coverLink': article_query.CoverLink,
                'readingTime': article_query.ReadingTime,
                'canManage': requester is not None and can_manage_target(
                    requester_uuid, requester.PermissionLevel, article_query.author
                ),
            }
        }
        return data

    # ArticleNotFoundError 必须先于 Exception 捕获后原样抛出：
    # 原实现只有 `except Exception` 一条分支，会把"文章不存在"
    # 转换成 DatabaseError，于是访问已删除的文章返回 500 而不是 404。
    except ArticleNotFoundError:
        raise
    except Exception as e:
        Session.rollback()
        print(f"数据库查询出错: {e}")
        raise DatabaseError

    finally:
        Session.close()

def article_exist(article_id):
    # 原实现没有 finally，走 except 分支时会话不会被关闭，
    # 连接一直挂在池上不释放，接口被频繁调用后连接池会被耗尽
    Session = SessionLocal()
    try:
        return Session.query(Article).filter(Article.ArticleId == article_id).first() is not None
    except SQLAlchemyError:
        return False
    finally:
        Session.close()

def create_article(article_info, author_uuid):
    Session = SessionLocal()
    try:
        # 检查作者是否存在
        user_info = Session.query(UserAuth).filter(UserAuth.UUID == author_uuid).first()
        if user_info is None:
            Session.close()
            raise UserNotFoundError
        new_article = Article(
            Title=article_info['title'],
            AuthorUUID=author_uuid,
            PublishedDateTime=datetime.now(),
            Category=article_info.get('category', "未分类"),
            Tags=",".join(article_info.get('tags') or []),
            Summary=article_info['summary'],
            URL=article_info['URL'],
            UpdateDateTime=datetime.now(),
            CoverLink=article_info['coverLink'],
            ReadingTime=article_info['readingTime']
        )

        Session.add(new_article)
        Session.flush()
        bump_feed_revision(Session)
        Session.commit()
        return {"articleId": new_article.ArticleId}

    except Exception as e:
        Session.rollback()
        print(f"新建文章失败: {e}")
        raise DatabaseError
    finally:
        Session.close()

def update_article(article_info, article_id, *, actor_uuid):
    Session = SessionLocal()
    try:
        article_query = Session.get(Article, article_id, with_for_update=True)
        if article_query is None:
            raise ArticleNotFoundError
        _check_article_writer(Session, actor_uuid, article_query)

        # 更新字段
        article_query.Title = article_info['title']
        article_query.Category = article_info.get('category', "未分类")
        article_query.Tags = ",".join(article_info.get('tags') or [])
        article_query.Summary = article_info['summary']
        article_query.URL = article_info['URL']
        article_query.UpdateDateTime = datetime.now()
        article_query.CoverLink = article_info['coverLink']
        article_query.ReadingTime = article_info['readingTime']

        Session.flush()
        bump_feed_revision(Session)
        Session.commit()
        return {"articleId": article_query.ArticleId}

    except SQLAlchemyError:
        Session.rollback()
        raise
    finally:
        Session.close()

def _check_article_writer(session, actor_uuid, article):
    owner = session.get(UserAuth, article.AuthorUUID, with_for_update=True) if article.AuthorUUID else None
    require_owner_or_admin(session, actor_uuid, owner)


def delete_article(article_id: int, *, actor_uuid) -> None:

    Session = SessionLocal()
    try:
        article = Session.get(Article, article_id, with_for_update=True)
        if not article:
            raise ArticleNotFoundError
        _check_article_writer(Session, actor_uuid, article)
        Session.delete(article)
        Session.flush()
        bump_feed_revision(Session)
        Session.commit()
    except SQLAlchemyError as e:
        Session.rollback()
        print(f"数据库删除文章失败: {e}")
        raise
    finally:
        Session.close()
