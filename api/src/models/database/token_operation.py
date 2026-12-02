from datetime import datetime, timezone
from hashlib import sha256
from hmac import compare_digest

from sqlalchemy import Column, ForeignKey, String

from .base import Base, SessionLocal
from .user_operation import UserAuth, UserNotFoundError, UserPasswordError


class Token(Base):
    __tablename__ = 'token'
    UUID = Column(String(36), ForeignKey('user_auth.UUID'), nullable=False)
    RefreshToken = Column(String(512, collation='utf8mb4_bin'), nullable=False, primary_key=True)
    SessionId = Column(String(36), unique=True)
    DeviceId = Column(String(255), nullable=False)
    IP = Column(String(255), nullable=False)


def _digest(token):
    return sha256(token.encode()).hexdigest()


def create_refresh_token(user_uuid, session_id, device_id, ip, token, password_hash, verified_email=None):
    with SessionLocal.begin() as session:
        user = session.get(UserAuth, user_uuid, with_for_update=True)
        if user is None:
            raise UserNotFoundError
        if password_hash is not None and not compare_digest(user.PasswordHash, password_hash):
            raise UserPasswordError
        if verified_email is not None:
            if user.Email != verified_email:
                raise UserPasswordError
            if user.EmailVerifiedAt is None:
                user.EmailVerifiedAt = datetime.now(timezone.utc).replace(tzinfo=None)
        session.query(Token).filter_by(UUID=user_uuid).delete()
        session.add(Token(UUID=user_uuid, SessionId=session_id, DeviceId=device_id,
                          IP=ip, RefreshToken=_digest(token)))


def session_exists(user_uuid, session_id):
    with SessionLocal() as session:
        return session.query(Token.SessionId).filter_by(UUID=user_uuid, SessionId=session_id).first() is not None


def rotate_refresh_token(user_uuid, session_id, device_id, old_token, new_token):
    with SessionLocal.begin() as session:
        entry = session.query(Token).filter_by(UUID=user_uuid, SessionId=session_id).with_for_update().first()
        if entry is None or entry.DeviceId != device_id:
            return 'invalid'
        if not compare_digest(entry.RefreshToken, _digest(old_token)):
            return 'rotated'
        entry.RefreshToken = _digest(new_token)
        return 'success'


def revoke_session(user_uuid, session_id):
    with SessionLocal.begin() as session:
        session.query(Token).filter_by(UUID=user_uuid, SessionId=session_id).delete()
