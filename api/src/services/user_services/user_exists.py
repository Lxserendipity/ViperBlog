from models.database.user_operation import get_UUID, UserNotFoundError
from utils.response import response as res


def user_exists_handler(username):
    try:
        get_UUID(username)
    except UserNotFoundError:
        return res(100106,404,'User Not Found')
    return res(400201,200,'User Exist')
