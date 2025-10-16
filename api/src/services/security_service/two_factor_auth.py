from flask import request
from pydantic import ValidationError

from models.database import user_login_check, verify_password, UserPasswordError
from schemas.user_input_schemas import LoginInputCheck, PasswordInputCheck
from utils.response import response as res,response_token as res_t
from utils.token import check_token, create_token


def two_factor_auth_handler():
    #数据格式验证
    print(request.get_json())
    Token = request.cookies.get('Token')
    input_password = request.json.get("password")
    try:
        PasswordInputCheck(password=input_password)
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102, 409, "Input Format Error", errorData)

    try:
        payload = check_token(Token)
    except Exception as e:
        print(e)
        return res(100105, 401, 'Token is invalid or has expired')

    #数据库验证
    try:
        verify_password(payload['UUID'],input_password)
    except UserPasswordError:
        return res(100107,400,"Invalid Password")
    except:
        return res(500103,500,"Unknown database error")
    token = create_token({'UUID': payload['UUID'], "permission_level": 10}, validityPeriod=60*10)
    return res_t(token,600201,200,'Success',token_name = 'TempToken')