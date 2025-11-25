from flask import Blueprint

from services.post_services.recommendations import post_recommendations_handler

post_bp = Blueprint('Post', __name__)

@post_bp.route('/recommendations', methods=['GET'])
def recommendations():
    return post_recommendations_handler()

