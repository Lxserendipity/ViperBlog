import pymysql
from dbutils.pooled_db import PooledDB
import secrets

from sqlalchemy import Column, String, ForeignKey, create_engine, Integer
from .user_operation import Base, UserAuth, UserNotFoundError
from sqlalchemy.orm import declarative_base, sessionmaker

pool = PooledDB (
    blocking=True,
    mincached = 5,
    maxcached = 10,
    maxconnections = 15,
    host = "127.0.0.1",
    port = 3306,
    user = "root",
    password = "15935724685",
    database = "forum",
    ping = 1,
    charset = 'utf8mb4',
    creator=pymysql
)


engine = create_engine('mysql+pymysql://root:15935724685@127.0.0.1/forum')
SessionLocal = sessionmaker(bind=engine)


Base.metadata.create_all(engine)

class Token(Base):
    __tablename__ = 'token'
    UUID = Column(String(36), ForeignKey('user_auth.UUID'), nullable=False)
    RefreshToken = Column(String(255), nullable=False, primary_key=True)
    DeviceId = Column(String(255), nullable=False)
    IP = Column(String(255), nullable=False)


def create_refresh_token(user_uuid, device_id, ip,refresh_token):
    session = SessionLocal()
    try:
        session.query(Token).filter_by(UUID=user_uuid).delete()
        refresh_token = refresh_token
        token = Token(UUID=user_uuid, RefreshToken=refresh_token, DeviceId=device_id, IP=ip)
        session.add(token)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        raise RuntimeError(f"Failed to create refresh token: {e}")
    finally:
        session.close()


def query_refresh_token(UUID,refresh_token, device_id, ip):
    session = SessionLocal()
    try:
        token = session.query(Token).filter_by(
            UUID = UUID, RefreshToken=refresh_token, DeviceId=device_id, IP=ip
        ).first()
        return token
    except Exception as e:
        raise RuntimeError(f"Failed to query refresh token: {e}")
    finally:
        session.close()


def delete_refresh_token(refresh_token):
    session = SessionLocal()
    try:
        # 先找到这个 refresh_token 对应的用户
        token = session.query(Token).filter_by(RefreshToken=refresh_token).first()
        if token:
            user_uuid = token.UUID
            # 删除该用户所有 refresh_token
            session.query(Token).filter_by(UUID=user_uuid).delete()
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        raise RuntimeError(f"Failed to delete refresh token(s): {e}")
    finally:
        session.close()
