import jwt
from flask import request

from models.database.token_operation import delete_refresh_token
from models.database.user_operation import UserNotFoundError, get_user_status, get_UUID
from utils.response import response as res, response_delete_token

from authorization_server.token import check_token


def interceptor():
    path = request.path
    if path.startswith('/authorization/refresh'):
        return None
    Token = request.cookies.get('Token')
    if Token:
        try:
            UUID = check_token(Token)['UUID']
            if not get_user_status(UUID):
                Res = res(100106, 404,'User Not Exist')
                Res = response_delete_token(Res,'Token')
                Res = response_delete_token(Res,'TempToken')
                Res = response_delete_token(Res,'RefreshToken')
                RefreshToken = request.cookies.get('RefreshToken')
                delete_refresh_token(RefreshToken)
                return Res
        except jwt.PyJWTError as e:
            print(e)
            #200只是为了防止更换token报错
            Res = res(100105, 200, 'The token invalid')
            Res = response_delete_token(Res, 'Token')
            Res = response_delete_token(Res, 'TempToken')
            return Res
    params = request.args
    target_username = params.get('target_username')
    if target_username:
        try:
            get_UUID(target_username)
        except UserNotFoundError:
            return res(100106, 404, 'User Not Found')



    if request.method == 'OPTIONS':
        print("OPTIONS preflight request, passing through")
        return None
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

    #是登陆后可进行的操作
    if path.startswith("/api/article/list/recommendations") or (path.startswith(
            "/api/article/") and request.method == "GET"):
        return None
    if path.startswith('/api/user') or path.startswith("/api/article"):
        if not Token:
            print("No token provided")
            return res(100104, 401, 'User is not logged in')
    return None
