import time

import jwt

Secret_key = "woshiliqiyun"

def create_token (data=None, validityPeriod = 30*60):
    if data is None:
        data = {}
    payload = {
        **data,
        "exp": int(time.time()) + validityPeriod,#过期时间
        "iat": int(time.time())
    }
    token = jwt.encode(payload, Secret_key, algorithm="HS256")
    return token


def check_token(token):
    try:
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        return jwt.decode(token, key = Secret_key, algorithms="HS256")
    except Exception as e:
        raise e
