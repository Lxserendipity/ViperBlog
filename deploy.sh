#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
umask 077
env_file=.env.production.local
project=lxsbbs-prod
fail() { echo "$*" >&2; exit 1; }
valid_domain() {
    local label='[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?'
    [[ ${#1} -le 253 && $1 =~ ^($label\.)+[a-z]([a-z0-9-]{0,61}[a-z0-9])?$ ]]
}
compose() {
    docker compose --env-file "$env_file" -p "$project" -f docker-compose.yml -f compose.production.yml "$@"
}

# Production credentials come from the site's own file even in a development shell.
unset SITE_DOMAIN MYSQL_HOST MYSQL_PORT MYSQL_DATABASE MYSQL_USER MYSQL_PASSWORD MYSQL_ROOT_PASSWORD
unset SECRET_KEY JWT_SECRET_KEY HTTP_PORT
if [[ ${1:-} == compose ]]; then
    [[ -f $env_file ]] || fail '请先运行 bash deploy.sh init 你的域名'
    shift
    compose "$@"
    exit
fi
if [[ ${1:-} == admin ]]; then
    [[ -f $env_file ]] || fail '请先运行 bash deploy.sh 你的域名'
    shift
    [[ $# == 1 || ( $# == 2 && $2 == --create ) ]] || fail '用法：bash deploy.sh admin 用户名 [--create]'
    compose exec api python -m services.admin_services.set_super_admin "$@"
    exit
fi

init_only=false
if [[ ${1:-} == init ]]; then
    init_only=true
    shift
fi
(( $# <= 1 )) || fail '用法：bash deploy.sh [init] [域名]，或 bash deploy.sh admin 用户名 [--create]'
requested_domain=${1:-}
if [[ -n $requested_domain ]]; then
    valid_domain "$requested_domain" || fail '请填入小写域名，例如 bbs.example.com'
fi
docker info >/dev/null
docker compose version >/dev/null
if [[ ! -f $env_file ]]; then
    [[ -n $requested_domain ]] || fail '首次使用：bash deploy.sh bbs.example.com'
    existing_volume=$(docker volume ls -q --filter "name=^${project}_mysql_data$")
    [[ -z $existing_volume ]] || fail '检测到已有生产数据库，请先恢复 .env.production.local 备份。'
    tmp_env=$(mktemp "./${env_file}.XXXXXX")
    trap 'rm -f -- "$tmp_env"' EXIT
    printf 'SITE_DOMAIN=%s\n' "$requested_domain" > "$tmp_env"
    for key in MYSQL_ROOT_PASSWORD MYSQL_PASSWORD SECRET_KEY JWT_SECRET_KEY; do
        secret=$(openssl rand -hex 32)
        printf '%s=%s\n' "$key" "$secret" >> "$tmp_env"
    done
    ln -- "$tmp_env" "$env_file" || fail '生产配置已由其他进程创建，请重新运行。'
    rm -f -- "$tmp_env"
    trap - EXIT
fi
domain=$(sed -n 's/^SITE_DOMAIN=//p' "$env_file")
valid_domain "$domain" || fail '生产配置中的 SITE_DOMAIN 无效。'
[[ -z $requested_domain || $requested_domain == "$domain" ]] || fail '域名与已有配置不一致。如需改域名，请编辑 .env.production.local。'

compose config --quiet
if "$init_only"; then
    echo "生产配置已就绪，请妥善备份 $env_file。"
    exit
fi
compose build api image-cleanup frontend
compose pull gateway
compose up -d --wait mysql redis
compose stop frontend api image-cleanup
compose run --rm --no-deps api python -m models.database.migrate
compose up -d --wait --wait-timeout 180
compose exec -T gateway caddy reload --config /etc/caddy/Caddyfile
for path in /healthz /api/site/settings /; do
    curl -fsS --max-time 8 --retry 10 --retry-delay 3 --retry-all-errors \
        --resolve "$domain:443:127.0.0.1" "https://$domain$path" -o /dev/null || \
        fail 'HTTPS 检查未通过，请检查 DNS、80/443 与 bash deploy.sh compose logs gateway。'
done
echo "LxsBBS 已就绪：https://$domain"
