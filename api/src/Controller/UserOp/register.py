import re
from flask import Blueprint, request, session, jsonify, g
from pydantic import BaseModel, Field, EmailStr, field_validator, ValidationError
from pydantic.functional_validators import FieldValidatorModes
from Response import response_token as res_t
from Response import response as res
from Token.Token import create_token
from dataBaseOperation import database
from dataBaseOperation.database import create_user, UserAlreadyRegister, UnknownDatabaseError, user_login_check

register_bp = Blueprint("Register", __name__)

class InputCheck(BaseModel):
    Username:str=Field(min_length=3,max_length=15)
    Email:EmailStr
    Password:str=Field(min_length=6,max_length=25)
    @field_validator("Password")
    def validate_password(cls, password):
        pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).+$"
        if not re.match(pattern, password):
            raise ValueError("密码必须包含大小写字母和数字")
        return password


@register_bp.route("/Register",methods =['POST'])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    email = data.get("email")
    try:
        InputCheck(Username=username,Email=email,Password=password)
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102, "Input Format Error", errorData),409

    try:
        create_user(email,username,password)
    except UserAlreadyRegister:
        return res(100103,"User already register"),409
    except UnknownDatabaseError:
        return res(500103,"Unknown database error"),500

    #登录操作获取全局用户信息
    user_login_check(email, password)
    userData={
        'username':g.userInfo['username'],
        'email':g.userInfo['email'],
        'character':g.userInfo['character'],
        'UUID':g.userInfo['UUID']
    }
#########################
    print('responseUserInfo:', userData)
#########################
    token = create_token({'email':email})
    return res_t(token,100100,"Success",userData),200