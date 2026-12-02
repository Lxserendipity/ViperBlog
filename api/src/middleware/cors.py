from flask_cors import CORS

import config


def apply_cors(app):
    """统一由 Flask-CORS 处理跨域。

    原实现除了 CORS() 之外还挂了一个 after_request 手工补响应头，
    两者都会写 Access-Control-Allow-* ，重复设置容易出现头冲突；
    而且手工那份把 Allow-Headers 限死成 Content-Type，
    并把来源硬编码为 localhost:5173，上线后前端域名一定被拒。
    现在来源改为读环境变量 CORS_ORIGINS。
    """
    CORS(
        app,
        # 必须是明确的来源列表，不能用 "*"：带 credentials 的请求
        # 浏览器不接受通配符来源
        origins=config.CORS_ORIGINS,
        supports_credentials=True,
        allow_headers=["Content-Type", "Authorization"],
        expose_headers=["X-Has-More", "X-Total-Count"],
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"],
        max_age=86400,
    )
