# ---------- 前端镜像：Node 构建 + Nginx 托管 ----------
# 多阶段构建：Node 只在构建阶段使用，最终镜像里不含 node_modules 与源码，
# 体积从数百 MB 降到几十 MB，也减少了攻击面。

# ---- 第一阶段：构建 ----
FROM node:24-alpine AS builder

WORKDIR /app

# 先只拷贝依赖清单，命中缓存后改源码不会重新装依赖
COPY package.json package-lock.json ./
# npm ci 严格按 lock 文件安装，保证可复现；npm install 可能悄悄升级版本
RUN npm ci

COPY . .

# vite build 会自动读取 .env.production
# （其中 VITE_API_URL 留空，走同源相对路径）
RUN npm run build

# ---- 第二阶段：运行 ----
FROM nginx:1.29-alpine

# 用自己的配置替换默认站点配置
RUN rm -f /etc/nginx/conf.d/default.conf
COPY nginx/default.conf /etc/nginx/conf.d/default.conf
COPY nginx/proxy-headers.conf /etc/nginx/lxsbbs/proxy-headers.conf

# 只拷贝构建产物
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

# nginx 官方镜像的入口已经处理了信号转发，这里用 daemon off 保持前台运行
CMD ["nginx", "-g", "daemon off;"]
