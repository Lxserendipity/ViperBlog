import datetime
import uuid
from hashlib import sha256
from hmac import compare_digest

from sqlalchemy import Boolean, CheckConstraint, Column, String, DateTime, INT, ForeignKey, PrimaryKeyConstraint, Date, Index, func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import relationship

from .base import Base, SessionLocal
from .feed_revision import bump_feed_revision

ADMIN_PERMISSION_LEVEL = 50
SUPER_ADMIN_PERMISSION_LEVEL = 100
TITLE_NORMAL = 'normal'
TITLE_OFFICIAL = 'official'

class UserAuth(Base):
    __tablename__ = 'user_auth'
    UUID = Column(String(36),nullable=False,primary_key=True)
    Email = Column(String(50), nullable=False, unique=True)
    EmailVerifiedAt = Column(DateTime)
    Username = Column(String(15), nullable=False, unique=True)
    PasswordHash = Column(String(60),nullable=False)
    PermissionLevel = Column(INT, nullable = False)
    Nickname = Column(String(20))
    LastLoginAt = Column(String(255))  # 兼容历史时间文本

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
    Homepage = Column(String(255))
    CanHostPermanent = Column(Boolean, nullable=False, server_default='0')
    AvatarLink = Column(String(100))
    BannerLink = Column(String(100))
    CreatedAt = Column(DateTime, nullable=False, server_default=func.now())
    Title = Column(String(30))
    TitleType = Column(String(8), nullable=False, server_default=TITLE_NORMAL)
    __table_args__ = (
        CheckConstraint("BINARY TitleType IN ('normal', 'official')", name='ck_user_profile_title_type'),
        Index('ix_user_profile_title_type', 'TitleType', 'UUID'),
    )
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
    FollowTime = Column(DateTime, server_default=func.now())
    __table_args__ = (
        PrimaryKeyConstraint('FromUUID', 'ToUUID'),
        Index('ix_user_follow_to', 'ToUUID'),
    )
    follower = relationship("UserAuth", foreign_keys= FromUUID, back_populates="following")#查询我关注谁的了 关注列表 我关注了谁
    followed = relationship("UserAuth", foreign_keys= ToUUID, back_populates="followers")#查询去关注我的了 粉丝列表 被谁关注了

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

def _check_account_conflict(session, email, username):
    query = session.query(UserAuth.UUID)
    same_email = query.filter_by(Email=email).scalar()
    same_name = query.filter_by(Username=username).scalar()
    if same_email and same_email == same_name:
        raise UserAlreadyRegister
    if same_email:
        raise EmailAlreadyUsed
    if same_name:
        raise UsernameAlreadyUsed


def create_user(email, username, password, deviceId=None, *, email_verified=False, permission_level=1):
    user_uuid = str(uuid.uuid4())
    try:
        with SessionLocal.begin() as session:
            _check_account_conflict(session, email, username)
            session.add(UserAuth(
                Username=username, Email=email, PasswordHash=password, UUID=user_uuid,
                EmailVerifiedAt=datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) if email_verified else None,
                LastLoginAt=datetime.datetime.now().isoformat(sep=' ', timespec='seconds'),
                Nickname=username, PermissionLevel=permission_level,
            ))
            session.add(UserProfile(
                UUID=user_uuid, Bio='该用户还没有个人签名',
                AvatarLink='/Resources/user/default/avatar/DefaultUserAvatar.png',
                BannerLink='/Resources/user/default/banner/Default.png',
            ))
    except IntegrityError as error:
        with SessionLocal() as session:
            _check_account_conflict(session, email, username)
        raise UnknownDatabaseError from error
    except SQLAlchemyError as error:
        raise UnknownDatabaseError from error
    return user_uuid


def login_user(password, email=None, username=None, deviceId=None):
    with SessionLocal() as session:
        if email is not None:
            user = session.query(UserAuth).filter_by(Email=email).first()
        elif username is not None:
            user = session.query(UserAuth).filter_by(Username=username).first()
        else:
            raise UnknownDatabaseError
        if user is None:
            raise UserNotFoundError
        return {'UUID': user.UUID, 'password': user.PasswordHash}


def record_login(UUID):
    with SessionLocal.begin() as session:
        user = session.get(UserAuth, UUID)
        if user is None:
            raise UserNotFoundError
        user.LastLoginAt = datetime.datetime.now().isoformat(sep=' ', timespec='seconds')


def get_UUID(username=None, email=None):
    with SessionLocal() as session:
        query = session.query(UserAuth.UUID)
        if email is not None:
            UUID = query.filter_by(Email=email).scalar()
        elif username is not None:
            UUID = query.filter_by(Username=username).scalar()
        else:
            UUID = None
        if UUID is None:
            raise UserNotFoundError
        return UUID


def get_permission_level(UUID):
    with SessionLocal() as session:
        user = session.get(UserAuth, UUID)
        if user is None:
            raise UserNotFoundError
        return user.PermissionLevel


def get_user_status(UUID):
    with SessionLocal() as session:
        return session.get(UserAuth, UUID) is not None


def get_user_info(UUID):
    with SessionLocal() as session:
        user = session.get(UserAuth, UUID)
        if user is None:
            raise UserNotFoundError
        return {
            'username': user.Username,
            'nickname': user.Nickname,
            'avatarLink': user.profile.AvatarLink if user.profile else None,
            'permissionLevel': user.PermissionLevel,
        }


def title_info(profile):
    return {
        'title': profile.Title if profile else None,
        'titleType': profile.TitleType if profile else TITLE_NORMAL,
    }


def get_user_details(UUID, target_username):
    with SessionLocal() as session:
        requester = session.get(UserAuth, UUID)
        target = session.query(UserAuth).filter_by(Username=target_username).first()
        if requester is None or target is None or target.profile is None:
            raise UserNotFoundError
        profile = target.profile
        data = {
            'username': target.Username, 'nickname': target.Nickname, 'bio': profile.Bio,
            'lastLoginAt': target.LastLoginAt, 'avatarLink': profile.AvatarLink,
            'bannerLink': profile.BannerLink,
            'birthday': profile.Birthday.isoformat() if profile.Birthday else None,
            'locality': profile.Locality, 'homepage': profile.Homepage,
            'canManage': can_manage_target(UUID, requester.PermissionLevel, target), **title_info(profile),
        }
        if requester.PermissionLevel >= ADMIN_PERMISSION_LEVEL or UUID == target.UUID:
            data.update({'email': target.Email, 'createdAt': profile.CreatedAt})
        return data


def modify_user_details(UUID, data, *, actor_uuid):
    with SessionLocal.begin() as session:
        user = session.get(UserAuth, UUID, with_for_update=True)
        if user is None or user.profile is None:
            raise UserNotFoundError
        require_owner_or_admin(session, actor_uuid, user)
        author_changed = (
            bool(data.get('nickname')) and data['nickname'] != user.Nickname
            or bool(data.get('avatarLink')) and data['avatarLink'] != user.profile.AvatarLink
        )
        if data.get('nickname'):
            user.Nickname = data['nickname']
        for key, attribute in (
            ('avatarLink', 'AvatarLink'), ('bio', 'Bio'), ('bannerLink', 'BannerLink'),
            ('birthday', 'Birthday'), ('locality', 'Locality'),
        ):
            if data.get(key):
                setattr(user.profile, attribute, data[key])
        if author_changed:
            bump_feed_revision(session)


def can_manage_target(actor_uuid, actor_level, target, *, admin_only=False):
    if target is None:
        return actor_level is not None and actor_level >= ADMIN_PERMISSION_LEVEL
    if not admin_only and actor_uuid == target.UUID:
        return True
    minimum = SUPER_ADMIN_PERMISSION_LEVEL if target.PermissionLevel >= SUPER_ADMIN_PERMISSION_LEVEL else ADMIN_PERMISSION_LEVEL
    return actor_level is not None and actor_level >= minimum


def require_owner_or_admin(session, actor_uuid, target, *, admin_only=False):
    level = session.query(UserAuth.PermissionLevel).filter_by(UUID=actor_uuid).scalar()
    if not can_manage_target(actor_uuid, level, target, admin_only=admin_only):
        raise PermissionError


def modify_user_password(UUID, password, password_version, *, verified_email=None):
    from .token_operation import Token

    with SessionLocal.begin() as session:
        user = session.get(UserAuth, UUID, with_for_update=True)
        if user is None:
            raise UserNotFoundError
        if not compare_digest(sha256(user.PasswordHash.encode()).hexdigest(), password_version):
            raise UserPasswordError
        if verified_email is not None and (user.Email != verified_email or user.EmailVerifiedAt is None):
            raise UserPasswordError
        user.PasswordHash = password
        session.query(Token).filter_by(UUID=UUID).delete()


def get_password_hash(UUID):
    """取出该用户存库的 bcrypt 摘要，交给 utils.hash_schemas.verify_password 校验。

    数据库层不做密码比较：库里存的是 bcrypt 摘要，
    直接用 `==` 和前端传来的 SHA-256 比是永远不会相等的。
    """
    Session = SessionLocal()
    try:
        query = Session.query(UserAuth).filter(UserAuth.UUID == UUID).first()
        if query is None:
            raise UserNotFoundError
        return query.PasswordHash
    finally:
        Session.close()

def create_follow(from_UUID, to_username):
    try:
        with SessionLocal.begin() as session:
            from_user = session.get(UserAuth, from_UUID)
            to_user = session.query(UserAuth).filter_by(Username=to_username).first()
            if from_user is None or to_user is None:
                raise UserNotFoundError
            if from_user.UUID == to_user.UUID:
                raise InvalidOperation
            session.add(UserFollow(FromUUID=from_user.UUID, ToUUID=to_user.UUID))
            session.flush()
            bump_feed_revision(session)
    except IntegrityError as error:
        if error.orig.args[0] == 1062:
            raise OperationAlreadyExist from error
        raise UnknownDatabaseError from error
    except SQLAlchemyError as error:
        raise UnknownDatabaseError from error


def get_follow_list(username):
    def serialize(users):
        return [{'username': user.Username, 'nickname': user.Nickname} for user in users]

    with SessionLocal() as session:
        user = session.query(UserAuth).filter_by(Username=username).first()
        if user is None:
            raise UserNotFoundError
        followers = session.query(UserAuth).join(UserFollow, UserFollow.FromUUID == UserAuth.UUID)
        following = session.query(UserAuth).join(UserFollow, UserFollow.ToUUID == UserAuth.UUID)
        return {
            'followers': serialize(followers.filter(UserFollow.ToUUID == user.UUID).all()),
            'following': serialize(following.filter(UserFollow.FromUUID == user.UUID).all()),
        }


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
