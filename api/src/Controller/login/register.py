import re

from flask import Blueprint, request, session
import Response as Res
from dataBaseOperation import database

register_bp = Blueprint("register", __name__)

@register_bp.route("/register",methods =['POST'])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return Res.response(400,"Missing required parameters",None),400


    result = database.checkUser(username)
    if result:
        return Res.response(409, "User already exists", None), 409
    else:
        pattern = re.compile("[A-Za-z0-9_]+")
        if (not pattern.fullmatch(password) or len(password) < 5 or len(password) > 15 or
                not pattern.fullmatch(username) or len(username) < 5 or len(username) > 15):
            return Res.response(400, "Invalid parameter format", None), 400

        token = database.Register(username, password)
        session["token"] = token
        session["username"] = username
        session["new"] = True
        return Res.response(200, "Success", None),200
