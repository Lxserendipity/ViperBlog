from flask import jsonify, make_response

import config


def response(code, status, message, data=None):
    res = make_response(jsonify({
        "code": code,
        "message": message,
        "data": data
    }), status)
    res.headers['X-Content-Type-Options'] = 'nosniff'
    return res


def response_set_cookies(res, token, token_name='Token', validity_period=config.ACCESS_TOKEN_TTL):
    """写入 JWT Cookie。

    validity_period 单位为秒。使用 max_age 而不是 expires，
    避免服务器与客户端时钟不一致导致 Cookie 立即失效。

    Secure / SameSite 由环境变量控制：跨站携带凭证需要 Secure=True + SameSite=None，
    而本地 HTTP 调试必须把 COOKIE_SECURE 设为 false，否则浏览器根本不会保存 Cookie。
    """
    res.set_cookie(
        key=token_name,
        value=token,
        httponly=True,
        secure=config.COOKIE_SECURE,
        samesite=config.COOKIE_SAMESITE,
        domain=config.COOKIE_DOMAIN,
        max_age=validity_period,
        path="/",
    )
    return res


def response_delete_token(res, token_name):
    """删除 Cookie。属性必须与写入时完全一致，否则浏览器不会删掉它。"""
    res.delete_cookie(
        key=token_name,
        httponly=True,
        secure=config.COOKIE_SECURE,
        samesite=config.COOKIE_SAMESITE,
        domain=config.COOKIE_DOMAIN,
        path="/",
    )
    return res
