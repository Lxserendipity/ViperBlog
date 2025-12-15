from flask import request
from pydantic import ValidationError

from utils.hash_schemas import hash_psw_bcrypt
from utils.response import response as res
from authorization_server.token import create_new_token
from models.database.user_operation import create_user, UserAlreadyRegister, UnknownDatabaseError, get_user_info, UsernameAlreadyUsed, \
    EmailAlreadyUsed
from schemas.user_input_schemas import RegisterInputCheck


def register_handler():
    try:
        data = request.get_json()
        RegisterInputCheck(**request.get_json())
        password = data.get('password')
        device_id = data.get('deviceId')
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102,409,"Input Format Error", errorData)
    #数据库验证
    try:
        data['password'] = hash_psw_bcrypt(password)
        UUID = create_user(**request.get_json())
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
    resp = res(100101, 200, "Success", data=userData)
    resp = create_new_token(UUID, resp, device_id)
    return resp