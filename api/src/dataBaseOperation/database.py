import uuid
from xmlrpc.client import Boolean

import pymysql
from dbutils.pooled_db import PooledDB
from flask import g
from pydantic import UUID4
from requests import session
from sqlalchemy import Column, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from Response import response

pool = PooledDB (
    blocking=True,
    mincached = 5,
    maxcached = 10,
    maxconnections = 15,
    host = "127.0.0.1",
    port = 3306,
    user = "root",
    password = "15935724685",
    database = "Blog",
    ping = 1,
    charset = 'utf8mb4',
    creator=pymysql
)
UserTable = {
    "tableName" : "user_info",
    "username" : "username",
    "password" : "password",
    "token" : "token"
}
Base = declarative_base()

class User(Base):
    __tablename__ = 'user_info'
    UUID = Column(String(36),nullable=False)
    Email = Column(String(25),primary_key=True,nullable=False)
    Username = Column(String(15),nullable=False)
    Password = Column(String(25),nullable=False)
    Character = Column(String(10),nullable=False)
    # LastLoginTime = Column(DataTime)

engine = create_engine('mysql+pymysql://root:15935724685@127.0.0.1/Blog')
Session = sessionmaker(bind=engine)()


Base.metadata.create_all(engine)

class UserNotFoundError(Exception):
    pass
class UserAlreadyRegister(Exception):
    pass
class UserPasswordError(Exception):
    pass
class UnknownDatabaseError(Exception):
    pass

def create_user(email,username,password):
    Exist = Session.query(User).filter(User.Email==email).first()
    print (email,username,password,Exist)
    if Exist:
        raise UserAlreadyRegister
    try:
        new_user = User(Username = username, Email=email, Password=password, UUID=str(uuid.uuid4()),Character='User')
        Session.add(new_user)
        Session.commit()
    except Exception as e:
        print(e)
        Session.rollback()
        raise UnknownDatabaseError
    Session.commit()
    Session.close()


def user_login_check(email,password):
    userQuery = Session.query(User).filter(User.Email==email).first()
    print("DataBase")
    if not userQuery:
        raise UserNotFoundError
    else:
        if userQuery.Password!=password:
            raise UserPasswordError
    g.userInfo = {
        'username' : userQuery.Username,
        'password' : userQuery.Password,
        'email':userQuery.Email,
        'character':userQuery.Character,
        'UUID':userQuery.UUID
    }

def get_user_info(uuid):
    userQuery = Session.query(User).filter(User.UUID==uuid).first()
    print("get_user_info")
    g.userInfo = {
        'username' : userQuery.Username,
        'email':userQuery.Email,
        'character':userQuery.Character,
        'UUID':userQuery.UUID
    }