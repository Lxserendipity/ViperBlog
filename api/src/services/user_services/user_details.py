from flask import request
from models.database.user_operation import get_user_details, modify_user_details, get_user_info, get_permission_level, \
    UserNotFoundError
from utils.token import check_token
from utils.response import response as res

##所有人都能查到，只不过不同身份查到的不一样
def retrieve_user_details_handler(target_username):
    Token = request.cookies.get('Token')
    payload = check_token(Token)
    try:
        data = get_user_details(payload["UUID"],target_username)
    except UserNotFoundError:
        return res(100106, 404, 'User Not Found')
    print(data)
    return res(400203, 200, 'Success', data=data)

##只有管理员和自己可以改，需要先鉴权
def update_user_details_handler(target_username):
    Token = request.cookies.get('Token')
    payload = check_token(Token)
    requester_info = get_user_info(payload['UUID'])
    permission_level = get_permission_level(payload['UUID'])
    if permission_level >= 50 or requester_info['username'] == target_username:
        modify_user_details(payload['UUID'],data=request.get_json())
        return res(400203,200,'Success')
    else:
        return res(400101, 403, 'You are not authorized to perform this action.')
