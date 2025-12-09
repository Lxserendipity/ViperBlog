import jwt
import datetime

from flask import request, jsonify

from models.database.token_operation import query_refresh_token, create_refresh_token, delete_refresh_token
from utils.response import response, response_set_cookies, response_delete_token

SECRET_KEY = "woshiliqiyun"
ALGORITHM = "HS256"
def create_new_refresh_token(UUID, device_id, ip, validity_period: int = 60*60*12*7):
    try:
        refresh_token = create_token({'UUID':UUID},validity_period = validity_period)
        if isinstance(refresh_token, bytes):
            refresh_token = refresh_token.decode("utf-8")
        create_refresh_token(UUID,device_id, ip, refresh_token)
        return refresh_token
    except Exception as e:
        raise e


def create_token(data: dict = None, validity_period: int = 30 * 60) -> str:
    if data is None:
        data = {}

    now = datetime.datetime.utcnow()
    payload = {
        **data,
        "exp": now + datetime.timedelta(hours=validity_period),  # 过期时间
        "iat": now,  # 签发时间
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


def check_token(token):
    try:
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        return jwt.decode(token, key = SECRET_KEY, algorithms="HS256")
    except Exception as e:
            raise e


def refresh():
    try:
        data = request.get_json()
        if not data:
            return response(700100, 400, "Invalid request payload")
        refresh_token = request.cookies.get("RefreshToken")
        device_id = data.get("deviceId")
        ip = request.remote_addr
        if not refresh_token or not device_id or not ip:
            return response(600102, 400, 'Device Exception',{"refresh_token":refresh_token,"device_id":device_id,"ip":ip})
        payload = check_token(refresh_token)
        UUID = payload['UUID']
        #如果这个过期就报401
        token_entry = query_refresh_token(UUID,refresh_token, device_id, ip)
        if not token_entry:
            res = response(100105, 401, 'The token has expired')
            res = response_delete_token(res,'RefreshToken')
            return res
        #如果不符合我的登陆设备和账号也报401
        delete_refresh_token(refresh_token)
        res = response( 200, 200, "Token refreshed")
        res = create_new_token(UUID,res,device_id)
        return res
    except jwt.PyJWTError:
        res = response(100105, 401, 'The token has expired')
        res = response_delete_token(res, 'RefreshToken')
        return res
    except Exception as e:
        return response(500102, 500, f"Internal server error: {str(e)}")

def create_new_token(UUID,res,device_id):
    try:
        access_token = create_token({"UUID": UUID},validity_period=1) #1hours
        ip = request.remote_addr
        refresh_token = create_new_refresh_token(UUID, device_id, ip,validity_period=12*7)#7days
        if not refresh_token or not device_id or not ip or not access_token:
            return response(600102, 400, 'Device Exception',{"refresh_token":refresh_token,"device_id":device_id,"ip":ip})
        res = response_delete_token(res,"Token")
        res = response_delete_token(res, "RefreshToken")
        res = response_set_cookies(res, access_token, token_name="Token", validity_period= 12*7)  # 7days
        res = response_set_cookies(res, refresh_token, token_name="RefreshToken", validity_period=12*8)  # 8days没啥用，直接过期就得了上边没了又refresh不到
        return res
    except Exception as e:
        return response(500102, 500, f"Failed to create new token: {str(e)}")
