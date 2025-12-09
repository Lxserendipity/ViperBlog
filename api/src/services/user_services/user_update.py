from flask import request
from pydantic import ValidationError

from models.database.user_operation import get_user_info, get_permission_level, modify_user_details, get_UUID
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
    requester_info = get_user_info(payload['UUID'])
    permission_level = get_permission_level(payload['UUID'])
    if permission_level >= 50 or requester_info['username'] == target_username:
        UUID = get_UUID(username = target_username)
        modify_user_details(UUID, data=request.get_json())
        return res(400203, 200, 'Success')
    else:
        return res(400101, 403, 'You are not authorized to perform this action.')