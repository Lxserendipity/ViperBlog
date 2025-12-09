from flask import request
from pydantic import ValidationError

from authorization_server.token import create_new_token
from utils.response import response_set_cookies, response as res
from models.database.user_operation import user_login_check, UserPasswordError, UserNotFoundError, get_user_info
from schemas.user_input_schemas import LoginInputCheck


def login_handler():
    try:
        data = request.get_json()
        LoginInputCheck(**data)
        device_id = data.get('deviceId')
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102,409,"Input Format Error",errorData)
    #数据库验证
    try:
        UUID = user_login_check(**request.get_json())
    except UserNotFoundError:
        return res(100106,404,"User not found")
    except UserPasswordError:
        return res(100107,400,"Invalid Password")
    #提取数据库用户数据
    userData = get_user_info(UUID)

    resp =  res(100101,200,"Success",data = userData)
    resp = create_new_token(UUID,resp,device_id)
    return resp