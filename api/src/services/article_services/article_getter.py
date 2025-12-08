from sqlalchemy.exc import DatabaseError

from models.database.article_operation import get_the_article_details, ArticleNotFoundError, article_exist
from utils.response import response


def article_details_handler(article_id):
    try:
        data = get_the_article_details(article_id)
    except ArticleNotFoundError:
        return response(200100,404,'Article Not Found')
    except DatabaseError:
        return response(500103,500,'Database Unknown Error')
    return response('200200',200,'Success',data)

def article_exist_handler(article_id):
    result = article_exist(article_id)
    if result:
        return response('200200',200,'Success')
    else:
        return response('200100', 404, 'Article Not Found')