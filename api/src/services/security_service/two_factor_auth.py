from hashlib import sha256
import jwt

from flask import request
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

import config
from models.database.user_operation import UserNotFoundError, get_password_hash
from schemas.user_input_schemas import PasswordInputCheck
from utils.hash_schemas import verify_password
from utils.response import response as res, response_set_cookies
from authorization_server.token import check_token, create_token


def two_factor_auth_handler():
    #数据格式验证
    Token = request.cookies.get('Token')
    data = request.get_json(silent=True)
    input_password = data.get("password") if isinstance(data, dict) else None
    try:
        PasswordInputCheck(password=input_password)
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102, 409, "Input Format Error", errorData)

    if not Token:
        return res(100105, 401, 'Token is invalid or has expired')
    try:
        payload = check_token(Token)
        if payload.get('purpose'):
            return res(100105, 401, 'Token is invalid or has expired')
    except jwt.PyJWTError:
        return res(100105, 401, 'Token is invalid or has expired')

    #数据库验证
    # 原实现调用 user_operation.verify_password，内部是
    # `PasswordHash == input_password` 的明文比较：左边是 bcrypt 摘要，
    # 右边是前端传来的 SHA-256，两者永远不相等，二次验证必然失败。
    # 这里改成取出 bcrypt 摘要再用 bcrypt 校验。
    try:
        real_hash = get_password_hash(payload['UUID'])
    except UserNotFoundError:
        return res(100106, 404, "User not found")
    except SQLAlchemyError:
        return res(500103, 500, "Unknown database error")

    if not verify_password(real_hash, input_password):
        return res(100107, 400, "Invalid PasswordHash")

    resp = res(600201,200,'Success')
    token = create_token(
        {'UUID': payload['UUID'], 'sid': payload['sid'], 'purpose': 'change_password',
         'password_version': sha256(real_hash.encode()).hexdigest()},
        validity_period=config.TEMP_TOKEN_TTL
    )
    resp = response_set_cookies(
        resp, token, token_name='TempToken', validity_period=None
    )
    return resp
