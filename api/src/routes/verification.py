from flask import Blueprint

from services.verification_service.email_verification_code import send_code_handler, verify_code_handler
from services.verification_service.login_status import login_status_handler

verification_bp = Blueprint('Verification', __name__)
@verification_bp.route('/email-code/send', methods=['POST'])
def send_code():
    return send_code_handler()

@verification_bp.route('/email-code/verify', methods=['POST'])
def verify_code():
    return verify_code_handler()

@verification_bp.route('/login-status/self',methods=['GET'])
def login_status():
    return login_status_handler()
