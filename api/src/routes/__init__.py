from TEST.get_forever_token import fToken_bp
from .auth import Auth_bp
from .post import post_bp
from .security import security_bp
from .user import User_bp
from .verification import verification_bp


def register_blueprint(app):
    app.register_blueprint(Auth_bp, url_prefix='/api/auth')
    app.register_blueprint(User_bp, url_prefix='/api/user')
    app.register_blueprint(verification_bp, url_prefix='/api/verification')
    app.register_blueprint(security_bp, url_prefix='/api/security')
    app.register_blueprint(post_bp, url_prefix='/api/post')
    app.register_blueprint(fToken_bp, url_prefix='')