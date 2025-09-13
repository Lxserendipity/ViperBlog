from flask import Flask
from flask_cors import CORS
import Interceptor

def create_app():
    app = Flask(__name__)
    CORS(app)

    app.config['SECRET_KEY'] = 'kveqbkjbbui93r99f'
    app.before_request(Interceptor.interceptor)

    from Controller.login.loginCheck import login_bp
    from Controller.login.register import register_bp
    from Controller.mainPanel import mainPanel_bp



    app.register_blueprint(login_bp,url_prefix='/login')
    app.register_blueprint(register_bp, url_prefix='/login')
    app.register_blueprint(mainPanel_bp, url_prefix='/index')
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug = True)
