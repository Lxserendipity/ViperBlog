from sqlalchemy import Column, ForeignKey, Integer, String

from .base import Base


class ArticleColumn(Base):
    __tablename__ = 'article_column'
    Id = Column(Integer, primary_key=True)
    Name = Column(String(255), nullable=False, unique=True)


class ColumnArticle(Base):
    __tablename__ = 'column_article'
    ColumnId = Column(Integer, ForeignKey('article_column.Id', ondelete='CASCADE'), primary_key=True)
    ArticleId = Column(Integer, ForeignKey('articles.ArticleId', ondelete='CASCADE'), primary_key=True)
