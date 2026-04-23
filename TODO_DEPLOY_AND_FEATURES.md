# EaseBlog 部署与功能待办

> 目标：完成 Ubuntu Docker 部署，并补齐 Docker/Nginx/Redis 学习、推荐分页、移动端适配。

## 一、基础学习待办（先做）

- 学习 Docker 基础概念：镜像、容器、卷、网络、Compose
- 本地运行最小示例：`docker run -d -p 8080:80 nginx`
- 掌握 Docker 常用命令：`docker ps`、`docker logs`、`docker exec -it <container> sh`
- 学习 Nginx 基础：反向代理、静态托管、SPA 回退
- 练习 Nginx 配置校验与重载：`nginx -t`、`nginx -s reload`
- 学习 Redis 基础：`SET/GET/EX`、TTL 与缓存思路
- 本地跑 Redis 并测试：`SET key value EX 60` / `GET key`

## 二、部署改造待办（Docker 方案）

- 新增根目录 `docker-compose.yml`（服务：`mysql`、`redis`、`api`、`frontend`、`nginx`）
- 新增 `api/Dockerfile`（Python + gunicorn）
- 新增 `frontend/Dockerfile`（Node 构建 + Nginx 托管）
- 新增 `nginx/default.conf`（`/api` 转发 + SPA 路由）
- 修复 `api/requirements.txt`（补齐 Flask、SQLAlchemy、PyMySQL、PyJWT、gunicorn 等）
- 后端改造为环境变量配置（DB、SECRET、JWT）
- 新增 `frontend/.env.production` 并配置生产 API 地址
- Ubuntu 安装 Docker/Compose 并开放 `80/22` 端口
- 服务器执行：`docker compose up -d --build`
- 检查状态与日志：`docker compose ps`、`docker compose logs -f api`

## 三、功能开发待办

### 1) 首页推荐功能

- 实现推荐 V1 评分公式（示例：`likes*3 + comments*2 + favorites*2 + recency_decay`）
- 新增推荐接口（支持分类与扩展参数）
- 保证排序稳定与可解释

### 2) 翻页功能

- 设计分页协议（优先游标分页，V1 可先 offset/limit）
- 后端返回分页字段（`items`、`has_more`、`next_cursor` 或 `total/page/size`）
- 前端接入“加载更多/下一页”，处理防抖与重复请求

### 3) 前端手机端适配

- 确认 viewport 配置：`width=device-width, initial-scale=1`
- 核心页面（首页、详情、登录注册、个人页）完成移动端布局
- 使用媒体查询和弹性布局替换固定宽度
- 断点验收：`375`、`390`、`414`、`768`

### 4) Redis 接入

- 在 Compose 中加入 Redis 服务与数据卷
- 后端封装 Redis 客户端（环境变量配置连接）
- 推荐列表实现 cache-aside（读缓存 -> miss 查库 -> 回填缓存）
- 数据更新后删除相关缓存 key，避免脏数据

## 四、联调与验收待办

- 前后端可访问，登录注册正常
- 文章读写、上传资源正常
- 推荐接口性能可接受（含缓存命中验证）
- 分页边界正常（空页、最后一页）
- 移动端关键页面可用
- Redis 异常时系统可降级可用

## 五、后续可选

- 接入域名并升级 HTTPS（Let's Encrypt + Nginx）
- 增加数据库备份与恢复脚本
- 增加 CI/CD 自动部署





部署到服务器首先cookie、cors、