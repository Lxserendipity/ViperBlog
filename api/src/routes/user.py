import re
import jwt
from flask import Blueprint, request
from authorization_server.token import check_token, clear_session_cookies
from services.user_services.account_removal import remove_account
from utils.response import response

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
@User_bp.delete('/self/account')
def close_own_account():
    try:
        uid = check_token(request.cookies.get('Token') or '')['UUID']
    except jwt.PyJWTError:
        return response(100104, 401, 'Login required')
    data = request.get_json(silent=True)
    password = data.get('password') if isinstance(data, dict) else None
    if not isinstance(password, str) or not re.fullmatch(r'[0-9a-f]{64}', password):
        return response(100102, 400, 'Invalid password confirmation')
    result = remove_account(uid, password=password)
    return clear_session_cookies(result) if result.status_code == 200 else result
