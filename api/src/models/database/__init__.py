"""导入全部模型后再建表。

建表必须在所有模型类注册到 Base.metadata 之后进行，
否则先导入哪个模块就只建哪几张表（原来的写法就有这个隐患）。
"""

from .base import Base, SessionLocal, engine, init_database
from . import user_operation  # noqa: F401  注册 user_auth / user_profile / user_follow
from . import article_operation  # noqa: F401  注册 articles
from . import feed_revision  # noqa: F401
from . import token_operation  # noqa: F401  注册 token

from . import columns  # noqa: F401
from . import site  # noqa: F401

init_database()

__all__ = ["Base", "SessionLocal", "engine", "init_database"]
