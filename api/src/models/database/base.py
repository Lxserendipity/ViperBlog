"""共享的 SQLAlchemy 引擎 / 会话 / Base。

原先 user_operation、article_operation、token_operation 各自 create_engine，
等于三份互不相干的连接池；同时还各自建了一个从未被使用的 PooledDB。
这里统一成一份引擎，并开启 pool_pre_ping 与 pool_recycle。
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

import config

engine = create_engine(
    config.database_uri(),
    pool_size=config.DB_POOL_SIZE,
    max_overflow=config.DB_MAX_OVERFLOW,
    pool_recycle=config.DB_POOL_RECYCLE,
    # 生产环境 MySQL 会主动断开空闲连接，取用前 ping 一次可避免
    # "MySQL server has gone away" 这类偶发 500
    pool_pre_ping=True,
    future=True,
)

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

Base = declarative_base()


def init_database() -> None:
    """建表。仅在 DB_AUTO_CREATE 打开时执行（默认开发环境开、生产环境关）。

    必须在所有模型类都已导入之后调用，否则 metadata 里没有表。
    """
    if config.DB_AUTO_CREATE:
        Base.metadata.create_all(engine)
