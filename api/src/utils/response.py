from datetime import datetime, timedelta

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


def response_token(token, code,status, message,token_name = 'Token', data=None):
    res= make_response(jsonify({
        "code": code,
        "message": message,
        "data": data
    }),status)
    res.set_cookie(
        key = token_name,
        value = token,
        httponly = True,
        secure = True,
        samesite="None",
        expires=datetime.utcnow() + timedelta(days=1)
    )
    res.headers['X-Content-Type-Options'] = 'nosniff'
    return res
def response_delete_token(token_name,res):
    res.delete_cookie(
        key=token_name,
        httponly=True,
        secure=True,
        samesite="None",
    )
    return res
