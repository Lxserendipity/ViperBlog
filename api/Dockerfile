# ---------- 后端镜像：Flask + gunicorn ----------
# 构建上下文是仓库根目录（见 docker-compose.yml 里的 context: .），
# 因为除了 api/ 之外还需要把 Resources/ 下的默认头像、默认封面打进镜像。
#
# 使用 slim 而不是 alpine：项目依赖 cryptography / bcrypt，
# alpine 用 musl libc，多数场景下没有预编译 wheel，需要现场编译，既慢又容易失败。
FROM python:3.13-slim

# Python 运行时行为：
#   PYTHONDONTWRITEBYTECODE 不生成 .pyc，保持镜像干净
#   PYTHONUNBUFFERED 日志实时输出，否则 docker logs 看不到内容
#   PYTHONPATH=/srv/api/src 是本项目的硬性要求：
#     模块之间以顶层包互相导入（from models.database... ），src 必须在路径上
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/srv/api/src \
    TZ=Asia/Shanghai

WORKDIR /srv/api

# 先单独拷贝依赖清单再安装：只要 requirements.txt 没变，
# 这一层就能命中缓存，改业务代码时不必重装依赖
COPY api/requirements.txt ./
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt

COPY api/src ./src
COPY api/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# 目录结构必须与仓库一致：app.py 里用
#   Path(__file__).parent.parent.parent / 'Resources'
# 推导上传目录，即 /srv/api/src -> /srv/api -> /srv -> /srv/Resources。
#
# 这里把 default/ 下的默认头像与默认封面一起打进镜像：
# 注册新用户时 create_user 会把 AvatarLink 指向
# /Resources/user/default/avatar/DefaultUserAvatar.png，
# 而命名卷首次创建时会用镜像里该路径的内容做初始化 ——
# 如果镜像里是空目录，卷也会是空的，新用户头像就会 404。
RUN mkdir -p /srv/Resources
COPY Resources/user/default /srv/Resources/user/default
COPY Resources/article/default /srv/Resources/article/default

# 以非 root 用户运行：即使应用被攻破，也拿不到容器内的 root 权限
RUN useradd --create-home --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /srv
USER appuser

EXPOSE 5000

ENTRYPOINT ["docker-entrypoint.sh"]
# gunicorn 才是生产环境的服务器；Flask 自带的 app.run() 是单线程开发服务器
CMD ["gunicorn", "--config", "/srv/api/src/gunicorn.conf.py", "app:app"]
