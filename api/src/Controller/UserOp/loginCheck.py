import datetime
import re
import time
from dataclasses import field

from flask import Flask, render_template, request, redirect, url_for, session, Blueprint, jsonify, Request, g
from pydantic import BaseModel, Field, EmailStr, ValidationError, field_validator
import jwt
from Response import response_token as res_t,response as res
from Token.Token import create_token
from dataBaseOperation.database import user_login_check, UserPasswordError, UserNotFoundError



class InputCheck(BaseModel):
    Password: str = Field(min_length=6,max_length=25)
    Email:EmailStr
    @field_validator("Password")
    def validate_password(cls, password):
        pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).+$"
        if not re.match(pattern, password):
            raise ValueError("密码必须包含大小写字母和数字")
        return password

login_bp = Blueprint('LoginCheck', __name__)
@login_bp.route('/LoginCheck', methods=['GET', 'POST'])
def login():
    print("/login")
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    try:
        InputCheck(Email = email,Password=password)
    except ValidationError as e:
        errorData = [item['msg'] for item in e.errors()]
        return res(100102,"Input Format Error",errorData)
    try:
        user_login_check(email,password)
    except UserNotFoundError:
        return res(100106,"User not found"),404
    except UserPasswordError:
        return res(100107,"Invalid Password"),400

    userData = {
        'username': g.userInfo['username'],
        'email': g.userInfo['email'],
        'character': g.userInfo['character'],
        'UUID': g.userInfo['UUID']
    }
    #########################
    print('responseUserInfo:', userData)
    #########################
    token = create_token({'email': email,'UUID':userData["UUID"]})
    return res_t(token,100101,"Success",userData),200