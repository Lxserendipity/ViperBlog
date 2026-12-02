import jwt
from flask import jsonify, request
from pymysql import DatabaseError
from sqlalchemy.exc import SQLAlchemyError

from authorization_server.token import check_token
from models.database.article_operation import get_article_feed, get_user_articles
from models.database.user_operation import UserNotFoundError
from utils.response import response

from .feed_cache import read_feed


def _pagination(feed):
    default = '10' if feed == 'recommendations' else '12'
    if feed == 'followings' and 'page' not in request.args and 'limit' not in request.args:
        return 1, None
    page = request.args.get('page', '1')
    limit = request.args.get('limit', default)
    if (not page.isascii() or not page.isdigit() or len(page) > 6
            or not limit.isascii() or not limit.isdigit() or len(limit) > 2
            or int(page) < 1 or not 1 <= int(limit) <= 50):
        raise ValueError('Invalid pagination')
    return int(page), int(limit)


def article_feed_handler(feed):
    user_uuid = None
    token = request.cookies.get('Token')
    if feed == 'followings' and not token:
        return response(100104, 401, 'User is not logged in')
    try:
        if token and feed in ('recommendations', 'followings'):
            user_uuid = check_token(token)['UUID']
    except jwt.PyJWTError:
        return response(100105, 401, 'The token has expired')

    try:
        page, limit = _pagination(feed)
        query = ' '.join(request.args.get('q', '').split()) if feed == 'search' else ''
        if len(query) > 80:
            raise ValueError('Search text must be at most 80 characters')
        result = read_feed(
            feed, user_uuid, query, page, limit,
            lambda: get_article_feed(feed, page, limit, user_uuid, query),
        )
    except ValueError as error:
        return response(100102, 400, str(error))
    except (DatabaseError, SQLAlchemyError):
        return response(500103, 500, 'Database Unknown Error')

    items, total = result
    has_more = limit is not None and page * limit < total
    if feed == 'recommendations':
        # Existing clients receive a bare array.
        result = jsonify(items)
    else:
        result = response(400203, 200, 'Success', items)
    result.headers['X-Has-More'] = 'true' if has_more else 'false'
    result.headers['X-Total-Count'] = str(total)
    result.headers['Cache-Control'] = 'private, no-store'
    return result


def article_user_handler(target_username):
    try:
        data = get_user_articles(target_username)
    except UserNotFoundError:
        return response(100106, 404, 'User Not Exist')
    except (DatabaseError, SQLAlchemyError):
        return response(500103, 500, 'Database Unknown Error')
    return response(400203, 200, 'Success', data)
