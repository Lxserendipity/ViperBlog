from flask import Flask, request, session
from dataBaseOperation.database import checkToken
import Response as Res

def interceptor():
    token = session.get('token')
    path = request.path
    if path.startswith ('/login'):
        tokenAccepted = checkToken(token)
        if tokenAccepted:
            return Res.response(302, "Already login", None), 302
        else:
            ##token过期
            if token:
                session[token] = ''
            return
    else :
        print('a>')
        if not token:
            return Res.response(401, "Unauthorized", None), 401
        tokenAccepted = checkToken(token)
        if not tokenAccepted:
            return Res.response(401, "Invalid token", None), 401
        return
