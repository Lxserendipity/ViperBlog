#其实是通过拦截器检测
import jwt
from flask import request
from utils.response import response as res
from utils.token import check_token
from models.database.user_operation import get_user_info, UserNotFoundError


def login_status_handler():
    Token = request.cookies.get('Token')
    if Token:
        try:
            payload = check_token(Token)
            UUID = payload["UUID"]
            userData = get_user_info(UUID)
            Res = res(400203,200,'Success',userData)
            Res.delete_cookie('TempToken')
        except jwt.InvalidTokenError:
            Res = res(100105, 200, 'The token has expired')
        except UserNotFoundError:
            ##这一状态是Token正常而用户已从数据库删除
            Res = res(100104,401,'The user account has been deleted.')
            Res.delete_cookie('Token')
    else:
        Res = res(100104,200,'User is not logged in')
    Res.delete_cookie('TempToken')
    return Res
