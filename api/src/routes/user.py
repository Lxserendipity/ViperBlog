from flask import Blueprint

from services.user_services.user_update import user_update_handler
from services.user_services.follow import create_follow_handler, get_follow_list_handler, check_is_following
from services.user_services.user_details import retrieve_user_details_handler
from services.user_services.logout import logout_handler
from services.user_services.user_exists import user_exists_handler

User_bp = Blueprint("User", __name__)



@User_bp.route('/logout/self',methods=['POST'])
def logout():
    return logout_handler()

@User_bp.route('/details/<string:target_username>',methods=['GET'])
def retrieve_user_details(target_username):
    return retrieve_user_details_handler(target_username)

@User_bp.route('/details/<string:target_username>',methods=['PATCH', 'OPTIONS'])
def update_user_details(target_username):
    return user_update_handler(target_username)

@User_bp.route('/<string:target_username>/exists',methods=['GET'])
def user_exists(target_username):
    return user_exists_handler(target_username)

@User_bp.route('/follow/<string:target_username>',methods=['POST'])
def create_follow(target_username):
    return create_follow_handler(target_username)

@User_bp.route('/follow/list/<string:target_username>',methods=['GET'])
def get_follow_list(target_username):
    return get_follow_list_handler(target_username)

@User_bp.route('/following/<string:target_username>',methods=['GET'])
def is_following(target_username):
    return check_is_following(target_username)