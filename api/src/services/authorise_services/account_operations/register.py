from flask import request
from pydantic import ValidationError

from utils.response import response as res
from utils.response import response_token as res_t
from utils.token import create_token
from models.database.user_operation import create_user, UserAlreadyRegister, UnknownDatabaseError, get_user_info, UsernameAlreadyUsed, \
    EmailAlreadyUsed
from schemas.user_input_schemas import RegisterInputCheck


def register_handler():
    #数据格式验证
    # print(**request.get_json())
    try:
        RegisterInputCheck(**request.get_json())
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102,409,"Input Format Error", errorData),
    #数据库验证
    try:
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
    token = create_token({'UUID':UUID})
    return res_t(token,100100,200,"Success",data = userData)