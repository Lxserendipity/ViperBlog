from flask import Blueprint

from authorization_server.token import refresh

Token_bp = Blueprint('Token', __name__)

@Token_bp.route('/refresh', methods=['POST'])
def refresh_token():
    return refresh()