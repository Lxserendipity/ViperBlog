import jwt
from flask import Flask, request, session, jsonify
from Response import response as res
from Token.Token import check_token


def interceptor():
    Token = request.cookies.get('Token')
    path = request.path
    if path.startswith('/UserOp'):
        if Token:
            try:
                check_token(Token)
            except jwt.InvalidTokenError:
                print("Pass Interceptor")
                return None
            print("User Already Login")
            return res(100108,'User Already Login'),409
        else:
            return None
    return None
