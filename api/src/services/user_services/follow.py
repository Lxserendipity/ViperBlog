import jwt
from flask import request

from models.database.user_operation import create_follow, UnknownDatabaseError, UserNotFoundError, \
    OperationAlreadyExist, get_follow_list, InvalidOperation, is_following, get_user_info
from utils.response import response as res
from authorization_server.token import check_token


def create_follow_handler(to_username):
    Token = request.cookies.get('Token')
    # check_token 原来在 try 之外，令牌过期时抛 PyJWTError 直接 500
    try:
        payload = check_token(Token)
    except jwt.PyJWTError:
        return res(100105, 401, 'The token has expired')
    try:
        create_follow(payload["UUID"],to_username)
    except UnknownDatabaseError:
        return res(500103, 500, "Unknown database error")
    except UserNotFoundError:
        return res(100106, 404, "User not found")
    except OperationAlreadyExist:
        return res(400102, 409, "Follow relationship already exists")
    except InvalidOperation:
        return res(100109, 409, "Self-following is not permitted")
    return res(400202,200,"Success")


def get_follow_list_handler(username):
    try:
        data = get_follow_list(username)
    except UserNotFoundError:
        return res(100106, 404, "User not found")
    return res(400201, 200, "Success",data)

def check_is_following(target_username):
    Token = request.cookies.get('Token')
    if Token:
        try:
            payload = check_token(Token)
            requester_username = get_user_info(payload['UUID'])['username']
            result = is_following(requester_username,target_username)
            return res(400201,200,'Success',{'result':result})
        except UserNotFoundError:
            return res(100106, 404, "User not found")
        except Exception as e:
            return res(500103, 500, "Database Unknown Error",str(e))
    else:
        return res(100104, 401, "User Not Login")

