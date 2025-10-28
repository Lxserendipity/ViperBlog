from flask import request
from pydantic import ValidationError

from utils.response import response_token as res_t, response as res
from utils.token import create_token
from models.database.user_operation import user_login_check, UserPasswordError, UserNotFoundError, get_user_info
from schemas.user_input_schemas import LoginInputCheck


def login_handler():
    print("login_handler")
    #数据格式验证
    print(request.get_json())
    try:
        LoginInputCheck(**request.get_json())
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
    token = create_token({'UUID':UUID})

    return res_t(token,100101,200,"Success",data = userData)