#!/bin/sh
# 后端容器启动脚本：先等 MySQL 就绪，再启动 gunicorn。
#
# 为什么需要这一步：compose 的 depends_on 只保证容器"已启动"，
# 不保证 MySQL 已经可以接受连接。而本项目在导入模块时就会建立连接
# （models/database/__init__.py 里的 init_database），
# 数据库没准备好会直接启动失败。
set -e

MYSQL_HOST="${MYSQL_HOST:-mysql}"
MYSQL_PORT="${MYSQL_PORT:-3306}"
WAIT_TIMEOUT="${DB_WAIT_TIMEOUT:-60}"

echo "等待数据库 ${MYSQL_HOST}:${MYSQL_PORT} 就绪 ..."
elapsed=0
while [ "$elapsed" -lt "$WAIT_TIMEOUT" ]; do
    if python -c "
import socket, sys
s = socket.socket()
s.settimeout(2)
try:
    s.connect(('${MYSQL_HOST}', ${MYSQL_PORT}))
except Exception:
    sys.exit(1)
finally:
    s.close()
" 2>/dev/null; then
        echo "数据库已就绪。"
        break
    fi
    sleep 2
    elapsed=$((elapsed + 2))
done

if [ "$elapsed" -ge "$WAIT_TIMEOUT" ]; then
    echo "等待数据库超时（${WAIT_TIMEOUT}s），仍然尝试启动，由 restart 策略兜底。" >&2
fi

exec "$@"
