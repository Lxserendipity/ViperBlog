import jwt
from flask import request

import config
from authorization_server.token import check_token, clear_session_cookies
from models.database.user_operation import UserNotFoundError, get_UUID
from utils.response import response as res


def interceptor():
    path = request.path
    if not path.startswith(('/api/', '/authorization/', '/file')):
        return None

    if request.method not in ('GET', 'HEAD', 'OPTIONS'):
        origin = request.headers.get('Origin')
        if origin is not None:
            allowed = (request.host_url.rstrip('/'), *config.CORS_ORIGINS)
            if origin not in allowed:
                return res(400101, 403, 'Untrusted request origin')
        elif request.headers.get('Sec-Fetch-Site') not in (None, 'same-origin'):
            return res(400101, 403, 'Untrusted request origin')

    if (request.method == 'OPTIONS' or path in ('/authorization/refresh', '/api/user/logout/self')
            or request.endpoint in ('Site.get_image', 'Site.get_favicon', 'Verification.request_email_code', 'Verification.reset_with_email')):
        return None

    token = request.cookies.get('Token')
    refresh = request.cookies.get('RefreshToken')
    account_entry = path.startswith('/api/auth/account') or request.endpoint == 'Verification.email_login'
    if token:
        try:
            check_token(token)
        except jwt.PyJWTError:
            if not account_entry and not refresh:
                if path == '/api/verification/login-status/self':
                    return clear_session_cookies(res(100104, 200, 'User is not logged in'))
                return clear_session_cookies(res(100104, 401, 'The session has expired'))
            token = None

    if account_entry:
        if token:
            return res(100108, 409, 'User Already Login')
        return None

    if not token and refresh:
        result = res(100111, 401, 'Access token renewal required')
        result.headers['Cache-Control'] = 'no-store'
        return result

    target_username = request.args.get('target_username')
    if target_username:
        try:
            get_UUID(target_username)
        except UserNotFoundError:
            return res(100106, 404, 'User Not Found')

    if path.startswith('/api/article/') and request.method in ('GET', 'HEAD'):
        return None

    if not token and path.startswith(('/api/user', '/api/article', '/file')):
        return res(100104, 401, 'User is not logged in')
    return None
