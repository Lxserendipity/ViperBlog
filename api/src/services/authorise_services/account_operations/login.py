from flask import request
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from authorization_server.token import create_new_token
from utils.hash_schemas import verify_password
from utils.response import response as res
from models.database.user_operation import login_user, UserPasswordError, UserNotFoundError, get_user_info, record_login
from schemas.user_input_schemas import LoginInputCheck


def login_handler():
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return res(100102, 400, "Invalid request payload")
        checked = LoginInputCheck(**data)
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102,409,"Input Format Error",errorData)

    device_id = checked.deviceId
    password = checked.password
    #数据库验证
    # 原实现是 login_user(**request.get_json())，请求体多带一个字段就会
    # TypeError 变成 500；这里改为显式传参，只取校验过的字段。
    try:
        real_data = login_user(
            password=password,
            email=checked.email,
            username=checked.username,
            deviceId=device_id,
        )
        UUID = real_data["UUID"]
        real_psw = real_data["password"]
        if not verify_password(real_psw,password):
            return res(100107,400,"Invalid Password")
    except UserNotFoundError:
        return res(100106,404,"User not found")
    except UserPasswordError:
        return res(100107,400,"Invalid PasswordHash")
    try:
        record_login(UUID)
        userData = get_user_info(UUID)
    except UserNotFoundError:
        return res(100106, 404, "User not found")
    except SQLAlchemyError:
        return res(500103, 500, "Database Unknown Error")

    resp =  res(100101,200,"Success",data = userData)
    resp = create_new_token(UUID, resp, device_id, remember=checked.rememberMe, password_hash=real_psw)
    return resp
