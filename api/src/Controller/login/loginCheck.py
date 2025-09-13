from flask import Flask, render_template, request, redirect, url_for, session, Blueprint, jsonify, Request
import re
from dataBaseOperation import database
import Response as Res

login_bp = Blueprint('loginCheck', __name__)
@login_bp.route('/loginCheck', methods=['GET', 'POST'])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    print(username,password)
    ##检查输入用户信息
    if not username or not password:
        return Res.response(400,"Missing required parameters",None),400

    pattern = re.compile("[A-Za-z0-9_]+")
    if (not pattern.fullmatch(password) or len(password) < 5 or len(password) > 15 or
        not pattern.fullmatch(username) or len(username) < 5 or len(username) > 15):
        return Res.response(400, "Invalid parameter format", None),400

    result = database.checkUser(username)
    if not result:
        return Res.response(404, "User Not Found", None),404

    sql_username, sql_password, token = result

    if password != sql_password:
        return Res.response(400,"password error",None),400
    ##校验成功
    token = database.changeToken(username)
    session["token"] = token
    session["username"] = username
    session["new"] = False
    return Res.response(200,"Success",None),200
    ##发放TOKEN