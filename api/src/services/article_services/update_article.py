import jwt
from flask import request
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from models.database.article_operation import update_article, ArticleNotFoundError
from models.database.user_operation import UserNotFoundError
from schemas.article_info_schemas import ArticleInfoCheck
from utils.response import response
from authorization_server.token import check_token


def update_article_handler(article_id):
    try:
        data = request.get_json()
        ArticleInfoCheck(**data)
        token = request.cookies.get("Token")
        if not token:
            return response(100104, 401, 'User is not logged in')
        payload = check_token(token)
        UUID = payload.get("UUID")

        update_article(data, article_id, actor_uuid=UUID)

        return response(200202, 200, "Success", article_id)

    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        print(e)
        return response(100102, 409, "Input Format Error", errorData)
    except UserNotFoundError:
        return response(100106, 404, 'User Not Found')
    except PermissionError:
        return response(400101, 403, 'Forbidden')
    except SQLAlchemyError:
        return response(500103, 500, "Database Error")
    except ArticleNotFoundError:
        return response(200100, 404, "Article Not found")
    except jwt.InvalidTokenError:
        print("User token invalid or expired")
        return response(100105, 401, 'The token has expired')
    except Exception as e:
        print("修改文章异常:", e)
        return response(200101, 500, "System Error")
