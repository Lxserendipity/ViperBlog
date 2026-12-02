"""gunicorn 生产配置。"""

import multiprocessing
import os

bind = os.environ.get("GUNICORN_BIND", "0.0.0.0:5000")

# 进程数。常见的经验公式是 2*CPU+1，但这里必须封顶，原因是数据库连接：
# 每个 worker 各自持有一份 SQLAlchemy 连接池
# （DB_POOL_SIZE=10 + DB_MAX_OVERFLOW=5，即最多 15 条连接），
# 在一台 12 核机器上 2*12+1=25 个 worker 就意味着最多 375 条连接，
# 而 MySQL 默认 max_connections 只有 151 —— 高并发时会直接报
# "Too many connections"。
# 因此默认最多 8 个 worker（8*15=120，留出余量），需要更多时用
# WEB_CONCURRENCY 显式指定，并同步调大 MySQL 的 max_connections。
_default_workers = min(multiprocessing.cpu_count() * 2 + 1, 8)
workers = int(os.environ.get("WEB_CONCURRENCY", _default_workers))

# 本项目是同步的 SQLAlchemy 调用，用默认的同步 worker 最稳妥；
# 每个 worker 给几个线程来应对上传等 IO 等待
threads = int(os.environ.get("GUNICORN_THREADS", 4))
worker_class = "gthread"

# 超时：Markdown 与图片上传可能偏慢，30 秒默认值容易误杀
timeout = int(os.environ.get("GUNICORN_TIMEOUT", 60))
graceful_timeout = 30
# 必须大于 Nginx 的 keepalive_timeout，否则会出现上游连接被提前关闭的 502
keepalive = 65

# 定期重启 worker，缓解潜在的内存增长
max_requests = 1000
max_requests_jitter = 100

# 日志输出到标准流，交给 docker logs / 日志采集器处理
accesslog = "-"
errorlog = "-"
loglevel = os.environ.get("GUNICORN_LOG_LEVEL", "info")

# 记录真实客户端 IP。应用里用 request.remote_addr 绑定 RefreshToken，
# 若不解析转发头，所有请求的 IP 都会变成 Nginx 容器地址，导致刷新令牌校验异常
forwarded_allow_ips = os.environ.get("FORWARDED_ALLOW_IPS", "*")
