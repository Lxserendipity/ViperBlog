import jwt
from flask import request
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from authorization_server.token import check_token, clear_session_cookies
from models.database.user_operation import UserNotFoundError, UserPasswordError, modify_user_password
from schemas.user_input_schemas import PASSWORD_HINT, NewPasswordInput
from utils.hash_schemas import hash_psw_bcrypt
from utils.response import response as res


def modify_password_handler():
    token = request.cookies.get('Token')
    proof = request.cookies.get('TempToken')
    if not token or not proof:
        return res(100105, 401, 'Password confirmation is required')
    try:
        payload = check_token(token)
        confirmed = check_token(proof, purpose='change_password')
        if (payload.get('purpose') or confirmed.get('purpose') != 'change_password'
                or confirmed['UUID'] != payload['UUID'] or confirmed['sid'] != payload['sid']):
            return res(400101, 403, 'Insufficient permissions')
    except jwt.PyJWTError:
        return res(100105, 401, 'Token is invalid or has expired')

    try:
        checked = NewPasswordInput.model_validate(request.get_json(silent=True))
    except ValidationError:
        return res(100112, 400, PASSWORD_HINT)

    try:
        proof_version = confirmed.get('password_version')
        if not isinstance(proof_version, str):
            return res(100105, 401, 'Password confirmation is required')
        modify_user_password(payload['UUID'], hash_psw_bcrypt(checked.password), proof_version)
    except UserPasswordError:
        return res(100105, 401, 'Password confirmation has expired')
    except UserNotFoundError:
        return res(100106, 404, 'User not found')
    except SQLAlchemyError:
        return res(500103, 500, 'Unknown database error')
    return clear_session_cookies(res(400204, 200, 'Success'))
