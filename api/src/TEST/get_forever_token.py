from flask import Blueprint

from utils.response import response_token
from utils.token import create_token

fToken_bp = Blueprint('fToken', __name__)
@fToken_bp.route('/fToken/liqiyun', methods = ['GET'])
def get_forever_token():
    token = create_token(validityPeriod=9999999999*999999999)
    res = response_token(token,200,200,'Token')
    res.set_cookie(
        key = 'TempToken',
        value = token,
        httponly = True,
        secure = True,
        samesite="Strict"
    )
    return res