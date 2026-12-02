import jwt
from flask import request
from sqlalchemy.exc import DatabaseError

from authorization_server.token import check_token
from models.database.article_operation import get_the_article_details, ArticleNotFoundError, article_exist
from utils.response import response


def _current_uuid():
    """文章详情是公开接口，未登录也能访问，所以令牌无效时只当作匿名。"""
    Token = request.cookies.get('Token')
    if not Token:
        return None
    try:
        return check_token(Token)['UUID']
    except jwt.PyJWTError:
        return None


def article_details_handler(article_id):
    try:
        data = get_the_article_details(article_id, requester_uuid=_current_uuid())
    except ArticleNotFoundError:
        return response(200100,404,'Article Not Found')
    except DatabaseError:
        return response(500103,500,'Database Unknown Error')
    return response(200200,200,'Success',data)

def article_exist_handler(article_id):
    result = article_exist(article_id)
    if result:
        return response(200200,200,'Success')
    else:
        return response(200100, 404, 'Article Not Found')
