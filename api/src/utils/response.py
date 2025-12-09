
import datetime
from flask import jsonify, make_response

def response(code,status,message, data=None):
    # print("data type:", type(data))
    # print("data content:", data)

    res = make_response(jsonify({
        "code": code,
        "message": message,
        "data": data
    }),status)
    res.headers['X-Content-Type-Options'] = 'nosniff'
    return res

def response_set_cookies (res,token,token_name = 'Token', validity_period=30*60):
    now = datetime.datetime.utcnow()
    res.set_cookie(
        key = token_name,
        value = token,
        httponly = True,
        secure = True,
        samesite="None",
        expires=now + datetime.timedelta(hours=validity_period)
    )
    return res

def response_delete_token(res,token_name):
    res.delete_cookie(
        key=token_name,
        httponly=True,
        secure=True,
        samesite="None",
    )
    return res
