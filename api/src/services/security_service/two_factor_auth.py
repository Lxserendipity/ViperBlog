from flask import request
from pydantic import ValidationError

from models.database.user_operation import verify_password, UserPasswordError
from schemas.user_input_schemas import PasswordInputCheck
from utils.response import response as res, response_set_cookies
from authorization_server.token import check_token, create_token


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
        return res(100107,400,"Invalid PasswordHash")
    except:
        return res(500103,500,"Unknown database error")

    resp = res(600201,200,'Success')
    token = create_token({'UUID': payload['UUID'], "permission_level": 10}, validity_period=60 * 5)
    resp = response_set_cookies(resp,token,token_name='TempToken',validity_period = 60 * 20)
    return resp