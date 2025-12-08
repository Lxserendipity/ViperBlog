import jwt
from flask import request
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError, DatabaseError

from models.database.article_operation import article_exist, get_author_UUID, delete_article, ArticleNotFoundError
from models.database.user_operation import get_user_info, UserNotFoundError
from utils.response import response
from utils.token import check_token


def delete_article_handler(article_id):
    try:
        token = request.cookies.get("Token")
        if not token:
            return response(100104, 401, 'User is not logged in')
        payload = check_token(token)
        requester_uuid = payload.get("UUID")
        if not token:
            return response(100104, 401, 'User is not logged in')
        payload = check_token(token)
        UUID = payload.get("UUID")

        if not article_exist(article_id):
            return response(200100,404,'Article Not Found')

        requester_info = get_user_info(UUID)
        print('测试',requester_info['permissionLevel'],get_author_UUID(article_id))
        if requester_info['permissionLevel'] <= 50 and get_author_UUID(article_id) != UUID:
            return response (400101,403,'Forbidden')

        # 4) Delete
        delete_article(article_id)

        return response(200203, 200, "Success", {"articleId": article_id})

    except UserNotFoundError:
        return response(100106, 404, 'User Not Found')
    except DatabaseError or SQLAlchemyError:
        return response(500103, 500, "Database Error")
    except ArticleNotFoundError:
        return response(200100, 404, "Article Not found")
    except jwt.InvalidTokenError:
        print("User token invalid or expired")
        return response(100105, 401, 'The token has expired')
    except Exception as e:
        print("删除文章异常:", e)
        return response(200101, 500, "System Error")