from flask import request
from pydantic import ValidationError
from sqlalchemy.exc import DatabaseError
from datetime import datetime

from models.database.article_operation import create_article, get_author_UUID
from models.database.user_operation import get_user_info, UserNotFoundError
from schemas.article_info_schemas import ArticleInfoCheck
from utils.response import response
from utils.token import check_token


def create_article_handler():
    try:
        data = request.get_json()
        ArticleInfoCheck(**data)
        token = request.cookies.get("Token")
        if not token:
            return response(100104, 401, 'User is not logged in')
        payload = check_token(token)
        UUID = payload.get("UUID")


        article_id = create_article(data, UUID)

        return response(200201, 200, "Success", article_id)

    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return response(100102, 409, "Input Format Error", str(errorData))
    except UserNotFoundError:
        return response(100106, 404, 'User Not Found')
    except DatabaseError:
        return response(500103, 500, "Database Error")
    except Exception as e:
        print("创建文章异常:", e)
        return response(200101, 500, "System Error")
