from operator import truediv

import pymysql
from dbutils.pooled_db import PooledDB
from pymysql import DatabaseError
from datetime import datetime

from sqlalchemy.exc import SQLAlchemyError

from .user_operation import Base, UserAuth, UserNotFoundError
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, create_engine, INT
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

class ArticleNotFoundError(Exception):
    pass

pool = PooledDB (
    blocking=True,
    mincached = 5,
    maxcached = 10,
    maxconnections = 15,
    host = "127.0.0.1",
    port = 3306,
    user = "root",
    password = "15935724685",
    database = "forum",
    ping = 1,
    charset = 'utf8mb4',
    creator=pymysql
)

class Article(Base):
    __tablename__ = "articles"

    ArticleId = Column(Integer, primary_key=True, autoincrement=True)  # 主键，自增
    Title = Column(String(30), nullable=False)                         # 标题
    AuthorUUID = Column(String(255), ForeignKey("user_auth.UUID"), nullable=False)  # 作者UUID
    PublishedDateTime = Column(DateTime, nullable=False)               # 发布时间
    Category = Column(String(255), default="未分类")                   # 分类
    Tags = Column(String(255))                                         # 标签（建议后续拆分成多对多表）
    Summary = Column(String(300), nullable=False)                      # 摘要
    URL = Column(String(255), nullable=False)                          # 文章链接
    UpdateDateTime = Column(DateTime, nullable=False)                  # 更新时间
    CoverLink = Column(String(255), nullable=False)                    # 封面链接
    ReadingTime = Column(INT, nullable=False)
    # 关系映射（假设有 UserAuth 表）
    author = relationship("UserAuth", backref="articles")

    def __repr__(self):
        return f"<Article(ArticleId={self.ArticleId}, Title='{self.Title}', AuthorUUID='{self.AuthorUUID}')>"

engine = create_engine('mysql+pymysql://root:15935724685@127.0.0.1/forum')
SessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(engine)



def get_recommendations_base_info(step, UUID = None):
    def serialize_article(article):
        return {
            'articleId': article.ArticleId,  # 主键，自增
            'title': article.Title,  # 标题
            'publishedDate': article.PublishedDateTime.strftime("%b %d, %Y"),
            'category': article.Category,
            'tags': article.Tags.split(","),
            'summary': article.Summary,
            'coverLink': article.CoverLink,
            'readingTime': article.ReadingTime
        }

    Session = SessionLocal()
    article_query = Session.query(Article).all()
    if article_query is None:
        raise DatabaseError
    article_list = [serialize_article(article) for article in article_query]
    Session.commit()
    Session.close()
    return article_list

def get_author_UUID(article_id):
    Session = SessionLocal()
    article_query = Session.query(Article).filter(Article.ArticleId == article_id).first()
    UUID = article_query.author.UUID
    Session.commit()
    Session.close()
    return UUID

def get_following_articles(UUID):
    Session = SessionLocal()

    def serialize_article(post):
        return {
            'articleId': post.ArticleId,
            'title': post.Title,
            'publishedDate': post.PublishedDateTime.strftime("%b %d, %Y"),
            'category': post.Category,
            'tags': post.Tags.split(",") if post.Tags else [],
            'summary': post.Summary,
            'coverLink': post.CoverLink,
            'readingTime': post.ReadingTime
        }
    user_info = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    following_UUID_list = [follow.ToUUID for follow in user_info.following]

    result = []
    for f_uuid in following_UUID_list:
        # 查询该用户的所有文章
        articles = Session.query(Article).filter(Article.AuthorUUID == f_uuid).all()
        article_list = [serialize_article(post) for post in articles]
        target_user_info = Session.query(UserAuth).filter(UserAuth.UUID == f_uuid).first()
        result.append({
            "nickname": target_user_info.Nickname,
            "username": target_user_info.Username,
            "avatarLink": target_user_info.profile.AvatarLink,
            "postList": article_list
        })
    # 查询这些人发布的文章
    article_query = Session.query(Article).filter(Article.AuthorUUID.in_(following_UUID_list)).all()
    article_list = [serialize_article(post) for post in article_query]

    Session.commit()
    Session.close()
    return article_list

def get_user_articles(target_username):
    Session = SessionLocal()
    def serialize_article(post):
        return {
            'articleId': post.ArticleId,
            'title': post.Title,
            'publishedDate': post.PublishedDateTime.strftime("%b %d, %Y"),
            'category': post.Category,
            'tags': post.Tags.split(",") if post.Tags else [],
            'summary': post.Summary,
            'coverLink': post.CoverLink,
            'readingTime': post.ReadingTime
        }
    user_info = Session.query(UserAuth).filter(UserAuth.Username == target_username).first()
    if user_info is None:
        Session.close()
        raise UserNotFoundError

    article_query = Session.query(Article).filter(Article.AuthorUUID == user_info.UUID).all()
    article_list = [serialize_article(post) for post in article_query]

    Session.commit()
    Session.close()
    return article_list

def get_the_article_details(article_id):
    Session = SessionLocal()
    try:
        article_query = Session.query(Article).filter(Article.ArticleId == article_id).first()
        if article_query is None:
            raise ArticleNotFoundError
        data = {
            'authorInfo': {
                'authorNickname': article_query.author.Nickname,
                'authorUsername': article_query.author.Username,
                'authorAvatarLink': article_query.author.profile.AvatarLink,
                'is_following': any(f.FromUUID == article_query.AuthorUUID for f in article_query.author.followers)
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
                'readingTime': article_query.ReadingTime
            }
        }
        Session.commit()
        return data

    except Exception as e:
        Session.rollback()
        print(f"数据库查询出错: {e}")
        raise DatabaseError

    finally:
        Session.close()

def article_exist(article_id):
    Session = SessionLocal()
    try:
        article_query = Session.query(Article).filter(Article.ArticleId == article_id).first()
        if article_query:
            return True
        else:
            return False
    except:
        return False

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
            Tags=",".join(article_info.get('tags', [])),
            Summary=article_info['summary'],
            URL=article_info['URL'],
            UpdateDateTime=datetime.now(),
            CoverLink=article_info['coverLink'],
            ReadingTime=article_info['readingTime']
        )

        Session.add(new_article)
        Session.commit()
        return {"articleId": new_article.ArticleId}

    except Exception as e:
        Session.rollback()
        print(f"新建文章失败: {e}")
        raise DatabaseError
    finally:
        Session.close()

def update_article(article_info, article_id):
    Session = SessionLocal()
    try:
        article_query = Session.query(Article).filter(Article.ArticleId == article_id).first()
        if article_query is None:
            Session.close()
            raise ArticleNotFoundError

        # 更新字段
        article_query.Title = article_info['title']
        article_query.Category = article_info.get('category', "未分类")
        article_query.Tags = ",".join(article_info.get('tags', []))
        article_query.Summary = article_info['summary']
        article_query.URL = article_info['URL']
        article_query.UpdateDateTime = datetime.now()
        article_query.CoverLink = article_info['coverLink']
        article_query.ReadingTime = article_info['readingTime']

        Session.commit()
        return {"articleId": article_query.ArticleId}

    except Exception as e:
        Session.rollback()
        print(f"修改文章失败: {e}")
        raise DatabaseError
    finally:
        Session.close()

def delete_article(article_id: int) -> None:

    Session = SessionLocal()
    try:
        article = Session.query(Article).filter(Article.ArticleId == article_id).first()
        if not article:
            raise ArticleNotFoundError
        Session.delete(article)
        Session.commit()
    except SQLAlchemyError as e:
        Session.rollback()
        print(f"数据库删除文章失败: {e}")
        raise
    finally:
        Session.close()