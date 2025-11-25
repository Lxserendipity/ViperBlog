from flask import request
from pymysql import DatabaseError

from models.database.post_operation import get_recommendations_base_info
from utils.response import response
from utils.token import check_token


def post_recommendations_handler():
    Token = request.cookies.get('Token')

    try:
        if Token:
            UUID = check_token(Token)['UUID']
            data = get_recommendations_base_info(UUID,10)
        else:
            data = get_recommendations_base_info(10)
        return data
    except DatabaseError:
        return response('500103', 500, 'Database Unknown Error')

