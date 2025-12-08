import os
from pathlib import Path

from flask import Flask
from middleware import register_middleware
from routes import register_blueprint

UPLOAD_FOLDER = Path(__file__).resolve().parent.parent.parent / 'Resources'
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
def create_app():
    app = Flask(__name__, static_folder=UPLOAD_FOLDER)

    app.config['SECRET_KEY'] = 'WoAiTaoYueXiang20061025'

    register_blueprint(app)
    register_middleware(app)

    for rule in app.url_map.iter_rules():
        print(rule)
    return app


if __name__ == '__main__':
    app = create_app()
    # context = ('cert.pem', 'key.pem')
    print(UPLOAD_FOLDER)
    # 自动创建目录
    # UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    # 设置到 Flask 配置
    app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
    app.run(debug = True)
