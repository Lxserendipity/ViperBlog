import jwt
from flask import request

from models.database.user_operation import UserNotFoundError
from utils.response import response as res
from utils.token import check_token


def interceptor():
    Token = request.cookies.get('Token')
    path = request.path
    #账户授权操作
    if path.startswith('/api/auth/account'):
        if Token:
            try:
                check_token(Token)
                print("User Already Login")
                return res(100108,409,'User Already Login')
            except jwt.InvalidTokenError:
                print("Pass Interceptor")
                return None
        else:
            return None
    #user都是登陆后可进行的操作
    if path.startswith('/api/user'):
        if Token:
            try:
                check_token(Token)
                print("Pass Interceptor")
                return None
            except jwt.InvalidTokenError:
                print("User is not logged in")
                return res(100105,401,'The token has expired')
            except UserNotFoundError:
                ##这一状态是Token正常而用户已从数据库删除
                Res = res(100104, 401, 'The user account has been deleted.')
        else:
            return res(100104,401,'User is not logged in')
    return None
