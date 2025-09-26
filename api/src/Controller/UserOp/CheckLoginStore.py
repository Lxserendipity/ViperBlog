#其实是通过拦截器检测
import jwt
from flask import Blueprint, g, request
from Response import response as res
from Token.Token import check_token
from dataBaseOperation.database import get_user_info

CheckLoginStore_bp = Blueprint('CheckLoginStore',__name__)

@CheckLoginStore_bp.route('/CheckLoginStore',methods=['POST'])
def CheckLoginStore():
    Token = request.cookies.get('Token')
    if(Token):
        try:
            payload = check_token(Token)
        except jwt.InvalidTokenError:
            return res(100108,'User no Login'),409
        uuid = payload["UUID"]
        get_user_info(uuid)
        userData = {
            'username': g.userInfo['username'],
            'email': g.userInfo['email'],
            'character': g.userInfo['character'],
            'UUID': g.userInfo['UUID']
        }
        return res(100105,'User Already Login',userData),200
    else:
        return res(100108,'User Already Login'),409
