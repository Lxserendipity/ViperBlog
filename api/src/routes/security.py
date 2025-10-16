from flask import Blueprint

from services.security_service.password_service import modify_password_handler
from services.security_service.two_factor_auth import two_factor_auth_handler

security_bp = Blueprint('Security',__name__)

@security_bp.route('/password/self',methods=['PATCH'])
def modify_password():
    return modify_password_handler()

@security_bp.route('/two-factor-auth',methods=['POST'])
def two_factor_auth():
    return two_factor_auth_handler()