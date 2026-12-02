"""集中式配置：所有敏感信息与环境相关参数统一从环境变量读取。

生产环境必须显式提供 SECRET_KEY / JWT_SECRET_KEY / MYSQL_PASSWORD，
缺失时直接启动失败，避免带着默认弱密钥上线。
"""

import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    # api/.env —— 本地开发用，容器里直接用 compose 注入的环境变量
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:  # 没装 python-dotenv 时不影响运行
    pass


class ConfigError(RuntimeError):
    pass


def _env(name: str, default: str | None = None, *, required: bool = False) -> str:
    value = os.environ.get(name, default)
    if required and not value:
        raise ConfigError(
            f"缺少必需的环境变量 {name}。请在 .env 或部署环境中配置后再启动。"
        )
    return value or ""


def _env_bool(name: str, default: bool = False) -> bool:
    return _env(name, "true" if default else "false").strip().lower() in (
        "1",
        "true",
        "yes",
        "on",
    )


def _env_int(name: str, default: int) -> int:
    raw = _env(name, str(default)).strip()
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigError(f"环境变量 {name} 必须是整数，当前值为 {raw!r}") from exc


# 运行环境：development / production
ENV = _env("APP_ENV", "development").strip().lower()
IS_PRODUCTION = ENV == "production"
DEBUG = _env_bool("FLASK_DEBUG", not IS_PRODUCTION)

# 生产环境下密钥必须来自环境变量；开发环境保留可用的默认值方便本地起服务
SECRET_KEY = _env("SECRET_KEY", None if IS_PRODUCTION else "dev-only-flask-secret", required=IS_PRODUCTION)
JWT_SECRET_KEY = _env("JWT_SECRET_KEY", None if IS_PRODUCTION else "dev-only-jwt-secret", required=IS_PRODUCTION)
JWT_ALGORITHM = _env("JWT_ALGORITHM", "HS256")

# 数据库
MYSQL_HOST = _env("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = _env_int("MYSQL_PORT", 3306)
MYSQL_USER = _env("MYSQL_USER", "root")
MYSQL_PASSWORD = _env("MYSQL_PASSWORD", None if IS_PRODUCTION else "", required=IS_PRODUCTION)
MYSQL_DATABASE = _env("MYSQL_DATABASE", "forum")

# 连接池：生产环境长时间空闲连接会被 MySQL 断开，pre_ping + recycle 是必须的
DB_POOL_SIZE = _env_int("DB_POOL_SIZE", 10)
DB_MAX_OVERFLOW = _env_int("DB_MAX_OVERFLOW", 5)
DB_POOL_RECYCLE = _env_int("DB_POOL_RECYCLE", 3600)

# 是否在启动时自动建表。生产环境建议关闭，改用迁移脚本
DB_AUTO_CREATE = _env_bool("DB_AUTO_CREATE", not IS_PRODUCTION)


def database_uri() -> str:
    from urllib.parse import quote_plus

    password = quote_plus(MYSQL_PASSWORD)
    user = quote_plus(MYSQL_USER)
    return (
        f"mysql+pymysql://{user}:{password}@{MYSQL_HOST}:{MYSQL_PORT}"
        f"/{MYSQL_DATABASE}?charset=utf8mb4"
    )


REDIS_URL = _env('REDIS_URL')
SMTP_HOST = _env('SMTP_HOST').strip()
SMTP_SECURITY = _env('SMTP_SECURITY', 'ssl').strip().lower()
SMTP_PORT = _env('SMTP_PORT').strip() or ('587' if SMTP_SECURITY == 'starttls' else '465')
SMTP_USERNAME = _env('SMTP_USERNAME').strip()
SMTP_PASSWORD = _env('SMTP_PASSWORD')
SMTP_FROM = _env('SMTP_FROM').strip() or SMTP_USERNAME
FEED_CACHE_TTL = _env_int('FEED_CACHE_TTL', 120)
IMAGE_TTL_SECONDS = max(1, _env_int('IMAGE_TTL_SECONDS', 86400))
IMAGE_CLEANUP_SECONDS = max(1, _env_int('IMAGE_CLEANUP_SECONDS', 60))

# CORS：逗号分隔的完整来源（含协议与端口）
CORS_ORIGINS = [
    origin.strip()
    for origin in _env(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

# Cookie：跨站携带凭证要求 Secure + SameSite=None，本地 HTTP 调试可关掉 Secure
COOKIE_SECURE = _env_bool("COOKIE_SECURE", True)
COOKIE_SAMESITE = _env("COOKIE_SAMESITE", "None")
COOKIE_DOMAIN = _env("COOKIE_DOMAIN", "") or None

# 令牌有效期，单位统一为“秒”
ACCESS_TOKEN_TTL = _env_int("ACCESS_TOKEN_TTL", 60 * 60)  # 1 小时
REFRESH_TOKEN_TTL = _env_int("REFRESH_TOKEN_TTL", 60 * 60 * 24 * 7)  # 7 天
TEMP_TOKEN_TTL = _env_int("TEMP_TOKEN_TTL", 60 * 20)  # 20 分钟

# 上传限制
MAX_CONTENT_LENGTH = _env_int("MAX_CONTENT_LENGTH", 16 * 1024 * 1024)  # 16MB
