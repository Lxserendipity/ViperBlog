import jwt
from flask import request
from sqlalchemy.exc import SQLAlchemyError, DatabaseError

from models.database.article_operation import delete_article, ArticleNotFoundError
from models.database.user_operation import UserNotFoundError
from utils.response import response
from authorization_server.token import check_token


def delete_article_handler(article_id):
    try:
        # 原来这一段取令牌的代码整段重复了两遍（还留下一个没用到的
        # requester_uuid 变量），这里去重
        token = request.cookies.get("Token")
        if not token:
            return response(100104, 401, 'User is not logged in')
        payload = check_token(token)
        UUID = payload.get("UUID")

        delete_article(article_id, actor_uuid=UUID)

        return response(200203, 200, "Success", {"articleId": article_id})

    except UserNotFoundError:
        return response(100106, 404, 'User Not Found')
    except PermissionError:
        return response(400101, 403, 'Forbidden')
    # `except A or B` 在 Python 里等价于 `except A`（or 先求值），
    # SQLAlchemyError 实际从未被这条分支捕获，必须写成元组
    except (DatabaseError, SQLAlchemyError):
        return response(500103, 500, "Database Error")
    except ArticleNotFoundError:
        return response(200100, 404, "Article Not found")
    except jwt.InvalidTokenError:
        print("User token invalid or expired")
        return response(100105, 401, 'The token has expired')
    except Exception as e:
        print("删除文章异常:", e)
        return response(200101, 500, "System Error")
