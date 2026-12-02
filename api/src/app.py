from pathlib import Path

from flask import Flask, request
from werkzeug.middleware.proxy_fix import ProxyFix

import config
from middleware import register_middleware
from routes import register_blueprint
from utils.hash_schemas import bcrypt

UPLOAD_FOLDER = Path(__file__).resolve().parent.parent.parent / 'Resources'
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)


def create_app():
    # static_folder 指向 Resources，static_url_path 因此默认为 /Resources
    app = Flask(__name__, static_folder=str(UPLOAD_FOLDER))

    app.config['SECRET_KEY'] = config.SECRET_KEY
    # 原来这一行只写在 __main__ 分支里，用 gunicorn 启动时 create_app()
    # 不会执行到，upload_file 读 config["UPLOAD_FOLDER"] 直接 KeyError，
    # 所有上传都会返回 700101。必须放进 create_app。
    app.config['UPLOAD_FOLDER'] = str(UPLOAD_FOLDER)
    app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH
    app.config['JSON_AS_ASCII'] = False

    # Flask-Bcrypt 需要 init_app 才能读取 BCRYPT_LOG_ROUNDS 配置
    bcrypt.init_app(app)

    # 在 Nginx 反向代理后面运行时必须解析 X-Forwarded-* 头。
    # 解析反向代理传入的来源信息，用于请求来源校验和生成外部 URL。
    if config.IS_PRODUCTION:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    register_blueprint(app)
    register_middleware(app)

    @app.after_request
    def prevent_admin_caching(response):
        if request.path.startswith('/api/admin/'):
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.after_request
    def resource_headers(result):
        if request.endpoint == 'static':
            result.headers['X-Content-Type-Options'] = 'nosniff'
            result.headers['Content-Security-Policy'] = "sandbox; default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'"
            if request.path.lower().endswith('.md') and result.status_code == 200:
                result.content_type = 'text/plain; charset=utf-8'
        return result

    # 健康检查：供 docker compose healthcheck 与 Nginx 探活使用。
    # 路径不在 /api 前缀下，因此不会被 Interceptor 要求登录。
    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}, 200

    return app


app = create_app()

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=config.DEBUG)
