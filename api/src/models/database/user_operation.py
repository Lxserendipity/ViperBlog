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

    profile = relationship(
        "UserProfile",
        uselist=False,
        back_populates="auth"
    )
    following = relationship(
        "UserFollow",
        foreign_keys="UserFollow.FromUUID",
        back_populates="follower"
    )

    # 一对多：谁关注了我
    followers = relationship(
        "UserFollow",
        foreign_keys="UserFollow.ToUUID",
        back_populates="followed"
    )

class UserProfile(Base):
    __tablename__ = 'user_profile'
    UUID = Column(String(36),ForeignKey('user_auth.UUID'),nullable=False,primary_key=True)
    Bio = Column(String(100))
    AvatarLink = Column(String(100))
    BannerLink = Column(String(100))
    CreatedAt = Column(DateTime)
    Birthday = Column(Date)
    Locality = Column(String(20))

    auth = relationship(
        "UserAuth",
        back_populates="profile"
    )


class UserFollow(Base):
    __tablename__ = 'user_follow'


    FromUUID = Column(String(36), ForeignKey('user_auth.UUID'), nullable=False)
    ToUUID = Column(String(36), ForeignKey('user_auth.UUID'), nullable=False)
    FollowTime = Column(DateTime, default=datetime.datetime.now())
    __table_args__ = (
        PrimaryKeyConstraint('FromUUID', 'ToUUID'),
    )
    follower = relationship("UserAuth", foreign_keys= FromUUID, back_populates="following")#查询我关注谁的了 关注列表 我关注了谁
    followed = relationship("UserAuth", foreign_keys= ToUUID, back_populates="followers")#查询去关注我的了 粉丝列表 被谁关注了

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

def create_user(email,username,password,deviceId=None):
    Session = SessionLocal()
    register_query = Session.query(UserAuth).filter((UserAuth.Email == email) & (UserAuth.Username == username)).first()
    if register_query is not None:
        raise UserAlreadyRegister
    email_query = Session.query(UserAuth).filter(UserAuth.Email == email).first()
    if email_query is not None:
        raise EmailAlreadyUsed
    username_query = Session.query(UserAuth).filter(UserAuth.Username == username).first()
    if username_query is not None:
        raise UsernameAlreadyUsed
    try:
        UUID = str(uuid.uuid4())
        while Session.query(UserAuth).filter(UserAuth.UUID == UUID).first():
            UUID = str(uuid.uuid4())

        new_user = UserAuth(Username = username, Email=email, Password=password, UUID=UUID,LastLoginAt=datetime.datetime.now().replace(microsecond=0),Nickname=username,PermissionLevel=1)
        new_user_profile=UserProfile(UUID = UUID,Bio='该用户还没有个人签名',  CreatedAt=datetime.datetime.now().replace(microsecond=0), AvatarLink='/Resources/user/default/avatar/DefaultUserAvatar.png',BannerLink='/Resources/user/default/banner/Default.png')
        #缺少默认头像和条幅
        Session.add(new_user)
        Session.add(new_user_profile)
    except Exception as e:
        raise UnknownDatabaseError
    Session.commit()
    Session.close()
    return UUID

def user_login_check(password,email=None,username=None,deviceId = None):
    Session = SessionLocal()
    if email is not None:
        user_query = Session.query(UserAuth).filter(UserAuth.Email == email).first()
    elif username is not None:
        user_query = Session.query(UserAuth).filter(UserAuth.Username == username).first()
    else:
        raise UnknownDatabaseError
    if not user_query:
        raise UserNotFoundError
    else:
        if user_query.Password!=password:
            raise UserPasswordError
    user_query.LastLoginAt = datetime.datetime.now().replace(microsecond=0)
    UUID = user_query.UUID
    Session.commit()
    Session.close()
    return UUID

#只有邮箱验证码验证过后才能用
def get_UUID(username = None,email = None):
    UUID = None
    Session = SessionLocal()
    username_query = Session.query(UserAuth).filter(UserAuth.Username == username).first()
    if username_query is not None:
        UUID = username_query.UUID
    email_query = Session.query(UserAuth).filter(UserAuth.Email == email).first()
    if email_query is not None:
        UUID = email_query.UUID
    Session.close()
    if UUID is not None:
        return UUID
    else:
        raise UserNotFoundError

def get_permission_level(UUID):
    Session = SessionLocal()
    user_query = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    permission_level = user_query.PermissionLevel
    Session.close()
    return permission_level

def get_user_status(UUID):
    Session = SessionLocal()
    user_query = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    exist = bool(user_query)
    Session.close()
    return exist

def get_user_info(UUID):
    Session = SessionLocal()
    user_query = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    user_profile_query = Session.query(UserProfile).filter(UserProfile.UUID == UUID).first()
    if user_query is None:
        raise UserNotFoundError
    data = {
        'username' : user_query.Username,
        'nickname': user_query.Nickname,
        'avatarLink':user_profile_query.AvatarLink,
        'permissionLevel':user_query.PermissionLevel
    }
    Session.close()
    return data

def get_user_details(UUID,target_username):
    Session = SessionLocal()
    requester_query = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    isAdmin = requester_query.PermissionLevel >= 50
    if requester_query is None:
        raise UserNotFoundError
    #目标用户
    user_query_base = Session.query(UserAuth).filter(UserAuth.Username == target_username).first()
    if user_query_base is None:
        raise UserNotFoundError
    target_UUID = user_query_base.UUID
    user_query_details = Session.query(UserProfile).filter(UserProfile.UUID == target_UUID).first()

    #直接传前端，按前端格式来
    data = {
        'username': user_query_base.Username,
        'nickname': user_query_base.Nickname,
        'bio' :user_query_details.Bio,
        'lastLoginAt': user_query_base.LastLoginAt,
        'avatarLink': user_query_details.AvatarLink,
        'bannerLink': user_query_details.BannerLink,
        'birthday':user_query_details.Birthday.strftime('%Y-%m-%d') if user_query_details.Birthday is not None else None,
        'locality':user_query_details.Locality
    }
    if isAdmin:
        data.update({
            'email': user_query_base.Email,
            'createdAt': user_query_details.CreatedAt
        })
    #分开是为了怕后面管理员有更多操作
    #用户自己
    elif UUID == target_UUID:
        data.update({
            'email': user_query_base.Email,
            'createdAt': user_query_details.CreatedAt
        })
    Session.close()
    return data

def modify_user_details(UUID, data):
    Session = SessionLocal()
    banner_link = data.get("bannerLink")
    nickname = data.get('nickname')
    avatar_link = data.get("avatarLink")
    bio = data.get("bio")
    locality = data.get("locality")
    birthday = data.get("birthday")
    user_query = Session.query(UserProfile).filter(UserProfile.UUID == UUID).first()
    user_auth_query = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
    if nickname:
        user_auth_query.Nickname=nickname
    if avatar_link:
        user_query.AvatarLink=avatar_link
    if bio:
        user_query.Bio = bio
    if banner_link:
        user_query.BannerLink = banner_link
    if birthday:
        user_query.Birthday = birthday
    if locality:
        user_query.Locality = locality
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
    return data

def is_following(from_username: str, to_username: str) -> bool:
    Session = SessionLocal()
    try:
        from_user = Session.query(UserAuth).filter(UserAuth.Username == from_username).first()
        to_user = Session.query(UserAuth).filter(UserAuth.Username == to_username).first()

        if from_user is None or to_user is None:
            raise UserNotFoundError

        relation = Session.query(UserFollow).filter(
            (UserFollow.FromUUID == from_user.UUID) &
            (UserFollow.ToUUID == to_user.UUID)
        ).first()

        return relation is not None
    finally:
        Session.close()
