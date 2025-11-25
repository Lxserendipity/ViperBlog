import requests
from flask import request

from utils.response import response as res, response_delete_token as res_del_cookie

def logout_handler():
    print("logout_handler")
    Res = res(100202,200,'User already logout')
    Token = request.cookies.get('Token')
    TempToken = request.cookies.get('TempToken')

    if Token:
        Res = res_del_cookie('Token',Res)
    if TempToken:
        Res = res_del_cookie('TempToken',Res)
    return Res