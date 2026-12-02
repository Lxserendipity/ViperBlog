from flask import request
from pydantic import ValidationError

from utils.hash_schemas import hash_psw_bcrypt
from utils.response import response as res
from authorization_server.token import create_new_token
from models.database.user_operation import create_user, UserAlreadyRegister, UnknownDatabaseError, get_user_info, UsernameAlreadyUsed, \
    EmailAlreadyUsed
from schemas.user_input_schemas import PASSWORD_HINT, RegisterInputCheck
from services.verification_service.email_verification_code import (
    EmailCodeUnavailable, email_response, invalid_code, unavailable, verify_code,
)


def register_handler():
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return res(100102, 400, "Invalid request payload")
        checked = RegisterInputCheck(**data)
    except ValidationError as e:
        if any(item['loc'] == ('password',) for item in e.errors()):
            return res(100112, 400, PASSWORD_HINT)
        errorData = [item['msg'] for item in e.errors()]
        return res(100102,409,"Input Format Error", errorData)

    device_id = checked.deviceId
    #数据库验证
    # 原实现写的是 data['password'] = hash_psw_bcrypt(password) 之后
    # create_user(**request.get_json())。Flask 会缓存已解析的 JSON 并返回
    # 同一个 dict，所以这里其实是"碰巧"生效的；而且请求体多带字段就会 TypeError。
    # 改为显式传入已校验字段。
    try:
        if not verify_code(checked.email, 'register', checked.code):
            return invalid_code()
        UUID = create_user(
            email=checked.email.lower(),
            username=checked.username,
            password=hash_psw_bcrypt(checked.password),
            deviceId=device_id,
            email_verified=True,
        )
    except EmailCodeUnavailable:
        return unavailable()
    except UserAlreadyRegister:
        return res(100103,409,"User already register")
    except UsernameAlreadyUsed:
        return res(100109,409,"Username already used")
    except EmailAlreadyUsed:
        return res(100110,409,"Email already used")
    except UnknownDatabaseError:
        return res(500103,500,"Unknown database error")
    #获取用户信息
    userData = get_user_info(UUID)
    resp = email_response(100101, 200, "Success", userData)
    resp = create_new_token(UUID, resp, device_id)
    return resp
