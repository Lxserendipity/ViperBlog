import argparse
import getpass
import re
import sys
import warnings

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from models.database.feed_revision import bump_feed_revision
from models.database.base import SessionLocal
from models.database.user_operation import (
    SUPER_ADMIN_PERMISSION_LEVEL, EmailAlreadyUsed, UnknownDatabaseError, UserAlreadyRegister,
    UserAuth, UsernameAlreadyUsed, create_user,
)
from schemas.user_input_schemas import EmailInputCheck, new_password_digest
from utils.hash_schemas import hash_psw_bcrypt


def _create(username):
    if not sys.stdin.isatty():
        raise ValueError('--create requires an interactive terminal')
    if not re.fullmatch(r'[A-Za-z0-9_]{3,15}', username):
        raise ValueError('Username must contain 3–15 letters, digits or underscores')
    try:
        email = EmailInputCheck(email=input('Email: ').strip()).email
    except ValidationError:
        raise ValueError('Invalid email address') from None
    with warnings.catch_warnings():
        warnings.simplefilter('error', getpass.GetPassWarning)
        password = getpass.getpass('Password: ')
        confirmation = getpass.getpass('Confirm password: ')
    if password != confirmation:
        raise ValueError('Passwords do not match')
    digest = new_password_digest(password)
    create_user(email, username, hash_psw_bcrypt(digest), permission_level=SUPER_ADMIN_PERMISSION_LEVEL)


def main():
    parser = argparse.ArgumentParser(description='Grant super administrator access')
    parser.add_argument('username')
    parser.add_argument('--create', action='store_true', help='Interactively create a new super administrator')
    args = parser.parse_args()
    try:
        if args.create:
            _create(args.username)
            print('Super administrator created')
            return
        with SessionLocal.begin() as session:
            user = session.query(UserAuth).filter_by(Username=args.username).with_for_update().first()
            if user is None:
                raise ValueError('User not found. Use --create to create a new account.')
            if user.PermissionLevel >= SUPER_ADMIN_PERMISSION_LEVEL:
                print('User already has super administrator access')
                return
            user.PermissionLevel = SUPER_ADMIN_PERMISSION_LEVEL
            bump_feed_revision(session)
        print('Super administrator access granted')
    except (UserAlreadyRegister, UsernameAlreadyUsed, EmailAlreadyUsed):
        parser.exit(1, 'Error: username or email already exists\n')
    except (UnknownDatabaseError, SQLAlchemyError):
        parser.exit(1, 'Error: database operation failed\n')
    except (EOFError, KeyboardInterrupt, getpass.GetPassWarning):
        parser.exit(1, 'Error: interactive input cancelled or unavailable\n')
    except ValueError as error:
        parser.exit(1, f'Error: {error}\n')


if __name__ == '__main__':
    main()
