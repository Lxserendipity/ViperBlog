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

