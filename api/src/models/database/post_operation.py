import pymysql
from dbutils.pooled_db import PooledDB
from pymysql import DatabaseError

from .user_operation import Base, UserAuth
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, create_engine, INT
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

pool = PooledDB (
    blocking=True,
    mincached = 5,
    maxcached = 10,
    maxconnections = 15,
    host = "127.0.0.1",
    port = 3306,
    user = "root",
    password = "15935724685",
    database = "Blog",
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

engine = create_engine('mysql+pymysql://root:15935724685@127.0.0.1/Blog')
SessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(engine)

def get_recommendations_base_info(step, UUID = None):
    def serialize_post(post):
        return{
            'articleId': post.ArticleId,   # 主键，自增
            'title': post.Title,          # 标题
            'publishedDate' : post.PublishedDateTime.strftime("%b %d, %Y"),
            'category':post.Category,
            'tags' : post.Tags.split(","),
            'summary':post.Summary,
            'coverLink':post.CoverLink,
            'readingTime':post.ReadingTime
        }
    Session = SessionLocal()
    postQuery = Session.query(Article).all()
    if postQuery is None:
        raise DatabaseError
    post_list = [serialize_post(post) for post in postQuery]
    Session.commit()
    Session.close()
    return post_list