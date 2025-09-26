from flask import Flask
from flask_cors import CORS
import Interceptor
import OpenSSL




def create_app():
    app = Flask(__name__)
    CORS(app,supports_credentials=True,origins=["http://localhost:5173"])

    app.config['SECRET_KEY'] = 'kveqbkjbbui93r99f'
    app.before_request(Interceptor.interceptor)

    from Controller.UserOp.loginCheck import login_bp
    from Controller.UserOp.register import register_bp
    from Controller.UserOp.CheckLoginStore import CheckLoginStore_bp
    from Controller.UserOp.Logout import Logout_bp

    app.register_blueprint(login_bp, url_prefix='/UserOp')
    app.register_blueprint(register_bp, url_prefix='/UserOp')
    app.register_blueprint(CheckLoginStore_bp)
    app.register_blueprint(Logout_bp)
    return app


if __name__ == '__main__':
    app = create_app()
    context = ('cert.pem', 'key.pem')
    app.run(debug = True)
