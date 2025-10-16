from flask import Flask
from middleware import register_middleware
from routes import register_blueprint

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = 'WoAiTaoYueXiang20061025'

    register_blueprint(app)
    register_middleware(app)

    for rule in app.url_map.iter_rules():
        print(rule)
    return app


if __name__ == '__main__':
    app = create_app()
    # context = ('cert.pem', 'key.pem')
    app.run(debug = True)
