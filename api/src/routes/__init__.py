from authorization_server.route.token import Token_bp
from .auth import Auth_bp
from .article import article_bp
from .admin import admin_bp
from . import admin_console
from .columns import columns_bp
from .file import File_bp
from .site import site_bp
from .security import security_bp
from .user import User_bp
from .verification import verification_bp


def register_blueprint(app):
    app.register_blueprint(Auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(columns_bp, url_prefix='/api/columns')
    app.register_blueprint(User_bp, url_prefix='/api/user')
    app.register_blueprint(verification_bp, url_prefix='/api/verification')
    app.register_blueprint(security_bp, url_prefix='/api/security')
    app.register_blueprint(article_bp, url_prefix='/api/article')
    app.register_blueprint(site_bp, url_prefix='/api/site')
    app.register_blueprint(File_bp, url_prefix='/file')
    app.register_blueprint(Token_bp, url_prefix='/authorization')
