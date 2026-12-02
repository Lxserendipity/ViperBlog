from flask import request
from pydantic import ValidationError

from models.database.user_operation import UserNotFoundError, modify_user_details, get_UUID
from schemas.user_input_schemas import DetailsInputCheck
from authorization_server.token import check_token
from utils.response import response as res

def user_update_handler(target_username):
    try:
        DetailsInputCheck(**request.get_json())
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102, 409, "Input Format Error", errorData)
    #先验证合法性
    Token = request.cookies.get('Token')
    payload = check_token(Token)
    try:
        UUID = get_UUID(username = target_username)
        modify_user_details(UUID, data=request.get_json(), actor_uuid=payload['UUID'])
    except UserNotFoundError:
        return res(100106, 404, 'User not found')
    except PermissionError:
        return res(400101, 403, 'You are not authorized to perform this action.')
    return res(400203, 200, 'Success')
