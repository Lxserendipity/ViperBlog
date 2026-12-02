from sqlalchemy.exc import SQLAlchemyError

from authorization_server.token import clear_session_cookies, revoke_request_session
from utils.response import response


def logout_handler():
    try:
        revoke_request_session()
    except SQLAlchemyError:
        return response(500102, 500, 'Failed to revoke session')
    return clear_session_cookies(response(100202, 200, 'User already logout'))
