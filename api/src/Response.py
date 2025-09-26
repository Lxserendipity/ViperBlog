from flask import jsonify, make_response

def response(code, message, data=None):
    # print("data type:", type(data))
    # print("data content:", data)
    return jsonify({
        "code": code,
        "message": message,
        "data": data
    })

def response_token(token, code, message, data=None):
    res= make_response(jsonify({
        "code": code,
        "message": message,
        "data": data
    }))
    res.set_cookie(
        key = 'Token',
        value = token,
        httponly = True,
        secure = True,
        samesite="Strict"
    )
    return res