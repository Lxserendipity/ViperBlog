# LxsBBS 的 Linux 生产部署

## 首次上线

准备可公网访问的 Linux 主机，安装 Docker Engine、Docker Compose 插件 2.24.4 或以上版本、Bash、OpenSSL 和 curl 7.71 或以上版本。将域名的 A 记录指向服务器。如果配置了 AAAA 记录，IPv6 也应能访问本站。在云安全组和主机防火墙放行 TCP 80、443，并让这两个端口留给 Caddy。服务器需要能拉取镜像和构建依赖。

将发布包上传至服务器，解压到固定目录，在含有 `deploy.sh` 的目录执行。以下命令使用示例域名，请替换成自己的域名。

```bash
bash deploy.sh bbs.example.com
bash deploy.sh admin yourname --create
```

第一条自动构建、迁移并开启 HTTPS。第二条创建最高级管理员，根据提示输入邮箱和密码。若已经导入旧站账号，用 `bash deploy.sh admin 你的用户名` 提升该账号。登录后从管理员面板进入「站点控制台」，或直接打开 `/console`。

首次部署生成的 `.env.production.local` 包含数据库密码和加密密钥。备份后续恢复要同时保留该文件。更新源码包后只需运行 `bash deploy.sh`。

生产数据使用 `lxsbbs-prod` 项目下的命名卷。空库部署后，已有账号、文章及图片需要从旧站迁入。

## 携带现有数据上线

要把这台 Windows 电脑上 18780 预览里的账号、文章和图片一起搬上去，可先在 **Git Bash** 中导出。当前预览实际使用 `lxsbbs_preview_copy` 库。选在没有人发文或上传图片的时候执行，命令会在当前目录新建一个带时间戳的备份目录。

```bash
set -e
umask 077
export MSYS_NO_PATHCONV=1
backup_dir="lxsbbs-data-$(date +%Y%m%d-%H%M%S)"
mkdir "$backup_dir"
docker exec lxsbbs-review-1201-mysql-1 sh -ec 'MYSQL_PWD="$MYSQL_PASSWORD" exec mysqldump --single-transaction --no-tablespaces --set-gtid-purged=OFF -u"$MYSQL_USER" lxsbbs_preview_copy' > "$backup_dir/forum.sql"
docker exec lxsbbs-review-1201-api-1 tar -czf - -C /srv/Resources . > "$backup_dir/resources.tar.gz"
gzip -t "$backup_dir/resources.tar.gz"
```

通过 SSH 将这两个文件传到服务器的私有目录，在下面的导入命令中填入它们的实际路径。生产发布包只携带程序和默认资源。

在新服务器首次上线时，可以先准备环境，导入旧站的 MySQL 库级逻辑备份与资源归档，然后启动应用。下面假设 SQL 来自原项目的 `forum` 库，压缩包以 `Resources` 的内容为根目录，内含 `article/`、`user/` 等。先确认导入目标是新建的空库。

```bash
bash deploy.sh init bbs.example.com
bash deploy.sh compose up -d --wait mysql redis
bash deploy.sh compose exec -T mysql sh -ec 'MYSQL_PWD="$MYSQL_PASSWORD" exec mysql -u"$MYSQL_USER" "$MYSQL_DATABASE"' < forum.sql
bash deploy.sh compose build api
bash deploy.sh compose run --rm --no-deps -T --entrypoint tar api -xzf - --no-same-owner -C /srv/Resources < resources.tar.gz
bash deploy.sh
```

用户权限、头衔和文章随数据库导入。资源路径要与数据库内的 `/Resources/…` 一致。若迁移报重复账号或旧表不完整，保留原始备份，按错误中指出的表、字段先在副本上核对，再重试。

## 更新、备份与恢复

日常查看状态和日志：

```bash
bash deploy.sh compose ps
bash deploy.sh compose logs --tail 100 api frontend gateway
```

升级前保留上一版发布包，并在业务低峰期做一致备份。下面的命令暂时停止接受写入，把数据库、资源和密钥写入当前用户私有的备份目录。最后一条命令恢复服务。

```bash
set -e
umask 077
backup_dir="$HOME/lxsbbs-backups/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$backup_dir"
bash deploy.sh compose stop frontend image-cleanup api
bash deploy.sh compose exec -T mysql sh -ec 'MYSQL_PWD="$MYSQL_PASSWORD" exec mysqldump --single-transaction --no-tablespaces --set-gtid-purged=OFF -u"$MYSQL_USER" "$MYSQL_DATABASE"' > "$backup_dir/forum.sql"
bash deploy.sh compose run --rm --no-deps -T --entrypoint tar api -czf - -C /srv/Resources . > "$backup_dir/resources.tar.gz"
cp -p .env.production.local "$backup_dir/"
bash deploy.sh compose up -d --wait
```

在原目录解压新版，保留原有 `.env.production.local`，再执行 `bash deploy.sh`。脚本先构建应用，再停写执行数据库迁移。迁移失败时按错误处理后重跑。若要恢复迁移前的版本，在干净主机或空生产卷中解压上一版发布包，恢复配套的环境文件，再按上节导入同一时点的 SQL 和资源归档。备份包含用户数据和认证密钥，请私下传输、保存。

## 日常站点设置

在「站点控制台 → 发信设置」填写邮箱服务商提供的 SMTP 主机、端口、加密方式和发件账号。常见组合为 SSL/TLS（465）或 STARTTLS（587），以服务商提供的配置为准。保存后可点击「发送测试邮件」。现有 163 配置可继续使用，默认是 `smtp.163.com`、465 和 SSL/TLS。

备案号和标签页图标也在控制台设置。图标支持 PNG、ICO，最大 1 MB，可恢复默认。以上设置保存后立即生效，网站刷新后会读取新图标。

新用户注册成功后，邮箱即可用于登录和找回密码。原有账号仍可用密码登录。原有邮箱没有验证记录时，可在「邮箱验证码登录」里先输入邮件验证码，再输入当前密码完成一次确认。确认后即可只用邮件验证码登录或重置密码。验证码 3 分钟有效，每个邮箱至少间隔 60 秒才可重发。

## 入口与认证保护

只有 Caddy 发布 80 和 443。MySQL、Redis、API、Nginx 使用容器内部网络，登录 Cookie 在生产环境强制使用 HTTPS，允许的站点来源取自配置的域名。

当前配置让 Caddy 直接接收公网连接，并重建转发头。生产 Nginx 用该访客 IP 对登录和注册两个接口共用每分钟 12 次的速率，允许额外突发 10 次，超限返回 429。使用外部 CDN 或负载均衡时，先在 Caddy 按供应商的网段配置信任代理及对应的访客 IP 头，再启用代理流量，否则来自同一代理的访客会共用限额。
