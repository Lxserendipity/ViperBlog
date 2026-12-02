import datetime
from time import time
from uuid import uuid4

import jwt
from flask import g, has_request_context, request
from sqlalchemy.exc import SQLAlchemyError

import config
from models.database.token_operation import create_refresh_token, revoke_session, rotate_refresh_token, session_exists
from models.database.user_operation import UserNotFoundError, UserPasswordError
from utils.response import response, response_delete_token, response_set_cookies

ACCESS_SECONDS = 15 * 60
SESSION_SECONDS = 12 * 60 * 60
REMEMBER_SECONDS = 30 * 24 * 60 * 60
IDLE_SECONDS = 7 * 24 * 60 * 60


def create_token(data=None, validity_period=ACCESS_SECONDS, *, expires_at=None):
    now = datetime.datetime.now(datetime.timezone.utc)
    payload = {
        **(data or {}),
        'exp': expires_at if expires_at is not None else now + datetime.timedelta(seconds=validity_period),
        'iat': now,
        'jti': str(uuid4()),
    }
    return jwt.encode(payload, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)


def check_token(token, purpose=None, *, verify_exp=True):
    if purpose is None and verify_exp and has_request_context():
        cached = g.get('access_token')
        if cached and cached[0] == token:
            return cached[1]
    payload = jwt.decode(token, key=config.JWT_SECRET_KEY, algorithms=[config.JWT_ALGORITHM],
                         options={'require': ['exp', 'iat', 'jti'], 'verify_exp': verify_exp})
    if (payload.get('purpose') != purpose or 'permission_level' in payload
            or not isinstance(payload.get('UUID'), str) or not isinstance(payload.get('sid'), str)):
        raise jwt.InvalidTokenError('Invalid token claims')
    if purpose is None and verify_exp:
        if not session_exists(payload['UUID'], payload['sid']):
            raise jwt.InvalidTokenError('Session revoked')
        if has_request_context():
            g.access_token = (token, payload)
    return payload


def clear_session_cookies(res):
    for name in ('Token', 'RefreshToken', 'TempToken'):
        response_delete_token(res, name)
    return res


def _issue_pair(user_uuid, session_id, deadline, remember, now):
    claims = {'UUID': user_uuid, 'sid': session_id}
    access_exp = min(deadline, now + ACCESS_SECONDS)
    refresh_exp = min(deadline, now + IDLE_SECONDS)
    access = create_token(claims, expires_at=access_exp)
    refresh = create_token({**claims, 'purpose': 'refresh', 'deadline': deadline, 'remember': remember},
                           expires_at=refresh_exp)
    return (access, access_exp), (refresh, refresh_exp)


def _set_pair(res, pair, remember):
    for name, (token, expires) in zip(('Token', 'RefreshToken'), pair):
        response_set_cookies(res, token, token_name=name,
                             validity_period=max(0, expires - int(time())) if remember else None)
    res.headers['Cache-Control'] = 'no-store'
    return res


def create_new_token(user_uuid, res, device_id, remember=False, password_hash=None, *, verified_email=None):
    if not isinstance(device_id, str) or not 1 <= len(device_id) <= 255 or not device_id.strip():
        return response(600102, 400, 'Invalid device')
    now = int(time())
    session_id = str(uuid4())
    deadline = now + (REMEMBER_SECONDS if remember else SESSION_SECONDS)
    pair = _issue_pair(user_uuid, session_id, deadline, remember, now)
    try:
        create_refresh_token(user_uuid, session_id, device_id, request.remote_addr or '', pair[1][0],
                             password_hash, verified_email)
    except (UserNotFoundError, UserPasswordError):
        return response(100107, 401, 'Credentials changed')
    except SQLAlchemyError:
        return response(500102, 500, 'Failed to create session')
    return _set_pair(response_delete_token(res, 'TempToken'), pair, remember)


def refresh():
    token = request.cookies.get('RefreshToken')
    data = request.get_json(silent=True)
    device_id = data.get('deviceId') if isinstance(data, dict) else None
    if not isinstance(device_id, str) or not 1 <= len(device_id) <= 255 or not device_id.strip():
        return response(600102, 400, 'Invalid device')
    try:
        payload = check_token(token, purpose='refresh')
        deadline = payload.get('deadline')
        remember = payload.get('remember')
        now = int(time())
        if type(deadline) is not int or deadline <= now or type(remember) is not bool:
            raise jwt.InvalidTokenError('Invalid session lifetime')
        pair = _issue_pair(payload['UUID'], payload['sid'], deadline, remember, now)
        result = rotate_refresh_token(payload['UUID'], payload['sid'], device_id, token, pair[1][0])
        if result == 'rotated':
            return response(100105, 409, 'Refresh token already rotated')
        if result != 'success':
            raise jwt.InvalidTokenError('Session revoked')
    except jwt.PyJWTError:
        return clear_session_cookies(response(100105, 401, 'The session has expired'))
    except SQLAlchemyError:
        return response(500102, 500, 'Failed to refresh session')
    return _set_pair(response(200, 200, 'Token refreshed'), pair, remember)


def revoke_request_session():
    for name, purpose in (('RefreshToken', 'refresh'), ('Token', None)):
        try:
            payload = check_token(request.cookies.get(name), purpose=purpose, verify_exp=False)
        except jwt.PyJWTError:
            continue
        revoke_session(payload['UUID'], payload['sid'])
        break
