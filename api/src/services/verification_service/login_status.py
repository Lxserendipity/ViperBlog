#其实是通过拦截器检测
import jwt
from flask import request
from utils.response import response as res, response_delete_token
from utils.token import check_token
from models.database.user_operation import get_user_info, UserNotFoundError


def login_status_handler():
    Token = request.cookies.get('Token')
    print(Token)
    Res = res(100104, 200, 'Error')
    if Token:
        try:
            payload = check_token(Token)
            UUID = payload["UUID"]
            userData = get_user_info(UUID)
            Res = res(400203,200,'Success',userData)
        except jwt.InvalidTokenError:
            Res = res(100105, 200, 'The token has expired')
    else:
        Res = res(100104,200,'User is not logged in')

    TempToken = request.cookies.get('TempToken')
    if TempToken:
        Res = response_delete_token('TempToken',Res)
    return Res
