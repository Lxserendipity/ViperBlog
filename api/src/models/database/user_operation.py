import datetime
import uuid

import pymysql
from dbutils.pooled_db import PooledDB
from sqlalchemy import Column, String, create_engine, DateTime, INT, ForeignKey, PrimaryKeyConstraint, Date
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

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

Base = declarative_base()

class UserAuth(Base):
    __tablename__ = 'user_auth'
    UUID = Column(String(36),nullable=False,primary_key=True)
    Email = Column(String(25),nullable=False)
    Username = Column(String(15),nullable=False)
    Password = Column(String(25),nullable=False)
    PermissionLevel = Column(INT, nullable = False)
    Nickname = Column(String(100))
    LastLoginAt = Column(DateTime)

class UserProfile(Base):
    __tablename__ = 'user_profile'
    UUID = Column(String(36),nullable=False,primary_key=True)
    Bio = Column(String(100))
    AvatarLink = Column(String(100))
    BannerLink = Column(String(100))
    CreatedAt = Column(DateTime)
    Birthday = Column(Date)
    Locality = Column(String(20))
class UserFollow(Base):
    __tablename__ = 'user_follow'


    FromUUID = Column(String(36), ForeignKey('user_auth.UUID'), nullable=False)
    ToUUID = Column(String(36), ForeignKey('user_auth.UUID'), nullable=False)
    FollowTime = Column(DateTime, default=datetime.datetime.now())
    __table_args__ = (
        PrimaryKeyConstraint('FromUUID', 'ToUUID'),
    )
    follower = relationship("UserAuth", foreign_keys=[FromUUID], backref="following")#查询我关注谁的了 关注列表 我关注了谁
    followed = relationship("UserAuth", foreign_keys=[ToUUID], backref="followers")#查询去关注我的了 粉丝列表 被谁关注了

engine = create_engine('mysql+pymysql://root:15935724685@127.0.0.1/Blog')
SessionLocal = sessionmaker(bind=engine)


Base.metadata.create_all(engine)

class UserNotFoundError(Exception):
    pass
class UserAlreadyRegister(Exception):
    pass
class UserPasswordError(Exception):
    pass
class UnknownDatabaseError(Exception):
    pass
class EmailAlreadyUsed(Exception):
    pass
class UsernameAlreadyUsed(Exception):
    pass
class OperationAlreadyExist(Exception):
    pass
class InvalidOperation(Exception):
    pass

def create_user(email,username,password):
    Session = SessionLocal()
    RegisterQuery = Session.query(UserAuth).filter((UserAuth.Email == email) & (UserAuth.Username == username)).first()
    if RegisterQuery is not None:
        raise UserAlreadyRegister
    EmailQuery = Session.query(UserAuth).filter(UserAuth.Email == email).first()
    if EmailQuery is not None:
        raise EmailAlreadyUsed
    UsernameQuery = Session.query(UserAuth).filter(UserAuth.Username == username).first()
    if UsernameQuery is not None:
        raise UsernameAlreadyUsed
    try:
        UUID = str(uuid.uuid4())
        while Session.query(UserAuth).filter(UserAuth.UUID == UUID).first():
            UUID = str(uuid.uuid4())

        new_user = UserAuth(Username = username, Email=email, Password=password, UUID=UUID,LastLoginAt=datetime.datetime.now().replace(microsecond=0),Nickname=username,PermissionLevel=1)
        new_user_profile=UserProfile(UUID = UUID,Bio='该用户还没有个人签名',  CreatedAt=datetime.datetime.now().replace(microsecond=0))
        #缺少默认头像和条幅
        Session.add(new_user)
        Session.add(new_user_profile)
    except Exception as e:
        print(e)
        raise UnknownDatabaseError
    Session.commit()
    Session.close()
    return UUID

def user_login_check(password,email=None,username=None):
    Session = SessionLocal()
    if email is not None:
        userQuery = Session.query(UserAuth).filter(UserAuth.Email == email).first()
    elif username is not None:
        userQuery = Session.query(UserAuth).filter(UserAuth.Username == username).first()
    else:
        raise UnknownDatabaseError
    print("DataBase")
    if not userQuery:
        raise UserNotFoundError
    else:
        if userQuery.Password!=password:
            raise UserPasswordError
    userQuery.LastLoginAt = datetime.datetime.now().replace(microsecond=0)
    UUID = userQuery.UUID
    Session.commit()
    Session.close()
    return UUID

#只有邮箱验证码验证过后才能用
def get_UUID(username = None,email = None):
    UUID = None
    Session = SessionLocal()
    UsernameQuery = Session.query(UserAuth).filter(UserAuth.Username == username).first()
    if UsernameQuery is not None:
        UUID = UsernameQuery.UUID
    EmailQuery = Session.query(UserAuth).filter(UserAuth.Email == email).first()
    if EmailQuery is not None:
        UUID = EmailQuery.UUID
    Session.close()
    if UUID is not None:
        return UUID
    else:
        raise UserNotFoundError

def get_permission_level(UUID):
    Session = SessionLocal()
    userQuery = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    permission_level = userQuery.PermissionLevel
    Session.close()
    return permission_level

def get_user_status(UUID):
    Session = SessionLocal()
    userQuery = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    exist = bool(userQuery)
    print('用户是否存在：', exist)
    Session.close()
    return exist

def get_user_info(UUID):
    Session = SessionLocal()
    userQuery = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    userProfileQuery = Session.query(UserProfile).filter(UserProfile.UUID == UUID).first()
    if userQuery is None:
        raise UserNotFoundError
    print("get_user_info")
    data = {
        'username' : userQuery.Username,
        'email':userQuery.Email,
        'nickname': userQuery.Nickname,
        'avatarLink':userProfileQuery.AvatarLink,
        'permissionLevel':userQuery.PermissionLevel
    }
    Session.close()
    return data

def get_user_details(UUID,target_username):
    Session = SessionLocal()
    requesterQuery = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    isAdmin = requesterQuery.PermissionLevel >= 50
    if requesterQuery is None:
        raise UserNotFoundError
    #目标用户
    userQueryBase = Session.query(UserAuth).filter(UserAuth.Username == target_username).first()
    if userQueryBase is None:
        raise UserNotFoundError
    target_UUID = userQueryBase.UUID
    userQueryDetails = Session.query(UserProfile).filter(UserProfile.UUID == target_UUID).first()

    #直接传前端，按前端格式来
    data = {
        'username': userQueryBase.Username,
        'nickname': userQueryBase.Nickname,
        'bio' :userQueryDetails.Bio,
        'lastLoginAt': userQueryBase.LastLoginAt,
        'avatarLink': userQueryDetails.AvatarLink,
        'bannerLink': userQueryDetails.BannerLink,
        'birthday':userQueryDetails.Birthday.strftime('%Y-%m-%d') if userQueryDetails.Birthday is not None else None,
        'locality':userQueryDetails.Locality
    }
    if isAdmin:
        data.update({
            'email': userQueryBase.Email,
            'createdAt': userQueryDetails.CreatedAt
        })
    #分开是为了怕后面管理员有更多操作
    #用户自己
    elif UUID == target_UUID:
        data.update({
            'email': userQueryBase.Email,
            'createdAt': userQueryDetails.CreatedAt
        })
    Session.close()
    return data

def modify_user_details(UUID, data):
    Session = SessionLocal()
    banner_link = data.get("banner_link")
    nickname = data.get('nickname')
    avatar_link = data.get("avatar_link")
    bio = data.get("bio")
    locality = data.get("locality")
    birthday = data.get("birthday")
    userQuery = Session.query(UserProfile).filter(UserProfile.UUID == UUID).first()
    userAuthQuery = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    if nickname:
        userAuthQuery.Nickname=nickname
    if avatar_link:
        userQuery.AvatarLink=avatar_link
    if bio:
        userQuery.Bio = bio
    if banner_link:
        userQuery.BannerLink = banner_link
    if birthday:
        userQuery.Birthday = birthday
    if locality:
        userQuery.Locality = locality
    Session.commit()
    Session.close()
    return

def modify_user_password(UUID, password):
    Session = SessionLocal()
    query = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    query.Password = password
    Session.commit()
    Session.close()

def verify_password(UUID,input_password):
    Session = SessionLocal()
    query = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    result = (query.Password == input_password)
    Session.commit()
    Session.close()
    if result:
        return None
    else :
        raise UserPasswordError

def create_follow(from_UUID,to_username):
    Session = SessionLocal()
    from_info = Session.query(UserAuth).filter(UserAuth.UUID == from_UUID).first()
    to_info = Session.query(UserAuth).filter(UserAuth.Username ==  to_username).first()
    if from_info is None or to_info is None:
        raise UserNotFoundError
    from_UUID =from_info.UUID
    to_UUID = to_info.UUID
    if from_UUID == to_UUID:
        raise InvalidOperation

    Exist = Session.query(UserFollow).filter((UserFollow.FromUUID == from_UUID) & (UserFollow.ToUUID == to_UUID)).first()
    if Exist:
        raise OperationAlreadyExist
    else:
        try:
            new_follow = UserFollow(FromUUID=from_UUID,ToUUID=to_UUID)
            Session.add(new_follow)
        except Exception as e:
            print(e)
            raise UnknownDatabaseError
        Session.commit()
        Session.close()


def get_follow_list(username):
    def serialize_user(user: UserAuth):
        return {
            "username": user.Username,
            "nickname": user.Nickname,
        }
    Session = SessionLocal()
    user_info = Session.query(UserAuth).filter(UserAuth.Username == username).first()
    if user_info is None:
        raise UserNotFoundError
    followers_UUID_list = [follow.FromUUID for follow in user_info.followers]
    following_UUID_list = [follow.ToUUID for follow in user_info.following]
    followers_username_list_data = Session.query(UserAuth).filter(UserAuth.UUID.in_(followers_UUID_list)).all()
    following_username_list_data = Session.query(UserAuth).filter(UserAuth.UUID.in_(following_UUID_list)).all()
    followers_info_list = [serialize_user(user) for user in followers_username_list_data]
    following_info_list = [serialize_user(user) for user in following_username_list_data]
    data = {
        'followers': followers_info_list,
        'following': following_info_list
    }
    Session.commit()
    Session.close()
    print(data)
    return data


