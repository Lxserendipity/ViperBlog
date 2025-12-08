import os

import jwt
from flask import request

from models.database.user_operation import UserNotFoundError, get_user_status, get_UUID
from utils.response import response as res, response_delete_token

from utils.token import check_token


def interceptor():
    Token = request.cookies.get('Token')
    if Token:
        try:
            UUID = check_token(Token)['UUID']
            if not get_user_status(UUID):
                Res = res(100105, 404,'User Not Exist')
                Res = response_delete_token('Token',Res)
                Res = response_delete_token('TempToken', Res)
                return Res
        except jwt.PyJWTError:
            Res = res(100105, 200, 'The token invalid')
            Res = response_delete_token('Token', Res)
            Res = response_delete_token('TempToken', Res)
            return Res
    params = request.args
    target_username = params.get('target_username')
    if target_username:
        try:
            get_UUID(target_username)
        except UserNotFoundError:
            return res(100106, 404, 'User Not Found')


    path = request.path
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
        if Token:
            try:
                check_token(Token)
                print("Pass Interceptor")
                return None
            except jwt.InvalidTokenError:
                print("User token invalid or expired")
                return res(100105, 401, 'The token has expired')
            except UserNotFoundError:
                print("User account deleted")
                return res(100104, 401, 'The user account has been deleted.')
        else:
            print("No token provided")
            return res(100104, 401, 'User is not logged in')
    return None
