from flask import Blueprint

from services.article_services.article_getter import article_details_handler, article_exist_handler
from services.article_services.article_list_getter import article_recommendations_handler, article_followings_handler, \
    article_user_handler
from services.article_services.create_article import create_article_handler
from services.article_services.delete_article import delete_article_handler
from services.article_services.update_article import update_article_handler

article_bp = Blueprint('Article', __name__)

@article_bp.route('/list/recommendations', methods=['GET'])
def recommendations():
    return article_recommendations_handler()

@article_bp.route('/list/followings', methods=['GET'])
def followings():
    return article_followings_handler()

@article_bp.route('/list/<string:target_username>', methods=['GET'])
def user(target_username):
    return article_user_handler(target_username)

@article_bp.route('/<string:article_id>', methods=['GET'])
def article_details(article_id):
    return article_details_handler(article_id)

@article_bp.route('/<string:article_id>/exist/', methods=['GET'])
def article_exist(article_id):
    return article_exist_handler(article_id)

@article_bp.route('/<string:article_id>', methods=['PATCH'])
def article_update(article_id):
    return update_article_handler(article_id)

@article_bp.route('', methods=['POST'])
def article_create():
    return create_article_handler()

@article_bp.route('/<string:article_id>', methods=['DELETE'])
def article_delete(article_id):
    return delete_article_handler(article_id)