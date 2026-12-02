#其实是通过拦截器检测
from flask import request
from utils.response import response as res
from authorization_server.token import check_token
from models.database.user_operation import get_user_info


def login_status_handler():
    Token = request.cookies.get('Token')
    Res = res(100104, 200, 'Error')
    if Token:
        #有关Token Interceptor已经检查过了
        payload = check_token(Token)
        UUID = payload["UUID"]
        userData = get_user_info(UUID)
        Res = res(400203,200,'Success',userData)
    else:
        Res = res(100104,200,'User is not logged in')

    Res.headers['Cache-Control'] = 'no-store'
    return Res
