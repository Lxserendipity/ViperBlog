from flask import request
from pymysql import DatabaseError

from models.database.article_operation import get_recommendations_base_info, get_following_articles, get_user_articles
from models.database.user_operation import UserNotFoundError
from utils.response import response
from authorization_server.token import check_token


def article_recommendations_handler():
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


def article_followings_handler():
    Token = request.cookies.get('Token')
    UUID = check_token(Token)['UUID']
    try:
        data = get_following_articles(UUID)
    except DatabaseError:
        return response('500103', 500, 'Database Unknown Error')
    return response('400203', 200, 'Success',data)


def article_user_handler(target_username):
    try:
        data = get_user_articles(target_username)
    except DatabaseError:
        return response('500103', 500, 'Database Unknown Error')
    except UserNotFoundError:
        return response('100106',404,'User Not Exist')
    return response('400203', 200, 'Success',data)

