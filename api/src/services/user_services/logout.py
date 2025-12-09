import requests
from flask import request

from models.database.token_operation import delete_refresh_token
from utils.response import response as res, response_delete_token as res_del_cookie

def logout_handler():
    print("logout_handler")
    Res = res(100202,200,'User already logout')
    Token = request.cookies.get('Token')
    TempToken = request.cookies.get('TempToken')
    RefreshToken = request.cookies.get('RefreshToken')
    if Token:
        Res = res_del_cookie(Res,'Token')
    if TempToken:
        Res = res_del_cookie(Res,'TempToken')
    if RefreshToken:
        Res = res_del_cookie(Res,'RefreshToken')
    delete_refresh_token(RefreshToken)
    return Res