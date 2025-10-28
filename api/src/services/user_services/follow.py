from flask import request

from models.database.user_operation import create_follow, UnknownDatabaseError, UserNotFoundError, \
    OperationAlreadyExist, get_follow_list, InvalidOperation
from utils.response import response as res
from utils.token import check_token


def create_follow_handler(to_username):
    Token = request.cookies.get('Token')
    payload = check_token(Token)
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