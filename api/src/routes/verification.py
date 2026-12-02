from hashlib import sha256

from flask import Blueprint, request
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from authorization_server.token import clear_session_cookies, create_new_token
from models.database.base import SessionLocal
from models.database.user_operation import (
    UserAuth, UserNotFoundError, UserPasswordError, get_user_info, modify_user_password, record_login,
)
from schemas.user_input_schemas import PASSWORD_HINT, EmailCodeRequest, EmailLoginInput, EmailResetInput
from services.verification_service.email_verification_code import (
    EmailCodeUnavailable, email_response, invalid_code, send_code, unavailable, verify_code,
)
from services.verification_service.login_status import login_status_handler
from utils.hash_schemas import hash_psw_bcrypt, verify_password

verification_bp = Blueprint('Verification', __name__)


def _find_account(email):
    with SessionLocal() as session:
        return session.query(UserAuth).filter_by(Email=email).one_or_none()


def _password_version(account):
    return sha256(account.PasswordHash.encode()).hexdigest()


def _binding(account):
    return f'{account.UUID}:{_password_version(account)}'


@verification_bp.route('/email-code/send', methods=['POST'])
def request_email_code():
    try:
        data = EmailCodeRequest.model_validate(request.get_json(silent=True))
        account = _find_account(data.email)
        binding = None
        address = account.Email if account else data.email.lower()
        if data.purpose == 'register' and not account:
            binding = ''
        elif account and (data.purpose == 'login' or (data.purpose == 'reset' and account.EmailVerifiedAt)):
            binding = _binding(account)
        return send_code(address, data.purpose, request.remote_addr or '', binding)
    except ValidationError:
        return email_response(100102, 400, 'Invalid email verification request')
    except (EmailCodeUnavailable, SQLAlchemyError):
        return unavailable()


@verification_bp.route('/email-code/login', methods=['POST'])
def email_login():
    try:
        data = EmailLoginInput.model_validate(request.get_json(silent=True))
        account = _find_account(data.email)
        if not account:
            return invalid_code()
        binding = _binding(account)
        if not account.EmailVerifiedAt:
            if not verify_code(account.Email, 'login', data.code, binding, consume=False):
                return invalid_code()
            if not data.password:
                return email_response(600106, 409, 'Current password is required to verify this address')
            if not verify_password(account.PasswordHash, data.password):
                return email_response(600107, 400, 'Invalid current password')
        if not verify_code(account.Email, 'login', data.code, binding):
            return invalid_code()
        record_login(account.UUID)
        result = email_response(100101, 200, 'Success', get_user_info(account.UUID))
        return create_new_token(account.UUID, result, data.deviceId, remember=data.rememberMe,
                                password_hash=account.PasswordHash, verified_email=account.Email)
    except ValidationError:
        return email_response(100102, 400, 'Invalid email login request')
    except UserNotFoundError:
        return invalid_code()
    except (EmailCodeUnavailable, SQLAlchemyError):
        return unavailable()


@verification_bp.route('/email-code/reset', methods=['POST'])
def reset_with_email():
    try:
        data = EmailResetInput.model_validate(request.get_json(silent=True))
        account = _find_account(data.email)
        if not account or not account.EmailVerifiedAt or not verify_code(account.Email, 'reset', data.code, _binding(account)):
            return invalid_code()
        modify_user_password(account.UUID, hash_psw_bcrypt(data.password), _password_version(account),
                             verified_email=account.Email)
        return clear_session_cookies(email_response(400204, 200, 'Success'))
    except ValidationError as error:
        if any(item['loc'] == ('password',) for item in error.errors()):
            return email_response(100112, 400, PASSWORD_HINT)
        return email_response(100102, 400, 'Invalid password reset request')
    except (UserNotFoundError, UserPasswordError):
        return invalid_code()
    except (EmailCodeUnavailable, SQLAlchemyError):
        return unavailable()

@verification_bp.route('/login-status/self',methods=['GET'])
def login_status():
    return login_status_handler()
