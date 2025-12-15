from flask import request
from pydantic import ValidationError
from models.database.user_operation import modify_user_password
from schemas.user_input_schemas import PasswordInputCheck
from utils.hash_schemas import hash_psw_bcrypt
from utils.response import response as res
from authorization_server.token import check_token


def modify_password_handler():
    TempToken = request.cookies.get('TempToken')
    Token = TempToken if TempToken else request.cookies.get('Token')
    password = request.json.get("password")
    if not Token:
        print('NotToken')
        return res(100105, 401, 'Token is invalid or has expired')
    try:
        PasswordInputCheck(password=password)
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102, 409, "Input Format Error", errorData)
    try:
        payload = check_token(Token)
        permission_level = payload['permission_level']
        if permission_level < 10:
            return res(400101, 403, 'Insufficient permissions')
        else:
            password = hash_psw_bcrypt(password)
            modify_user_password(payload["UUID"],password)
            return res(400204,200,'Success')
    except Exception as e:
        print(e)
        return res(100105, 401, 'Token is invalid or has expired')