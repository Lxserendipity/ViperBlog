from flask import request
from pydantic import ValidationError

from authorization_server.token import create_new_token
from utils.hash_schemas import hash_psw_bcrypt, verify_password
from utils.response import response_set_cookies, response as res
from models.database.user_operation import login_user, UserPasswordError, UserNotFoundError, get_user_info
from schemas.user_input_schemas import LoginInputCheck


def login_handler():
    try:
        data = request.get_json()
        LoginInputCheck(**data)
        device_id = data.get('deviceId')
        password = data.get('password')
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102,409,"Input Format Error",errorData)
    #数据库验证
    try:
        data["password"] = password
        real_data = login_user(**request.get_json())
        UUID = real_data["UUID"]
        real_psw = real_data["password"]
        if not verify_password(real_psw,password):
            return res(100107,400,"Invalid Password")
    except UserNotFoundError:
        return res(100106,404,"User not found")
    except UserPasswordError:
        return res(100107,400,"Invalid PasswordHash")
    #提取数据库用户数据
    userData = get_user_info(UUID)

    resp =  res(100101,200,"Success",data = userData)
    resp = create_new_token(UUID,resp,device_id)
    return resp