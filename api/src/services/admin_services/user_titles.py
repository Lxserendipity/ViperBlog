from sqlalchemy import or_

from models.database.base import SessionLocal
from models.database.feed_revision import bump_feed_revision
from models.database.user_operation import UserAuth, UserProfile, UserNotFoundError, require_owner_or_admin, title_info


def _serialize_user(user, profile):
    return {
        'username': user.Username, 'nickname': user.Nickname, 'bio': profile.Bio,
        'homepage': profile.Homepage, 'canHostPermanent': profile.CanHostPermanent,
        'permissionLevel': user.PermissionLevel,
        **title_info(profile),
    }


def list_users(query, page, limit):
    with SessionLocal() as session:
        users = session.query(UserAuth, UserProfile).join(UserProfile)
        if query:
            users = users.filter(or_(
                UserAuth.Username.contains(query, autoescape=True),
                UserAuth.Nickname.contains(query, autoescape=True),
            ))
        rows = users.order_by(UserAuth.Username, UserAuth.UUID).offset((page - 1) * limit).limit(limit + 1).all()
        return {'items': [_serialize_user(*row) for row in rows[:limit]], 'hasMore': len(rows) > limit}


def update_public_profile(username, changes, *, actor_uuid):
    with SessionLocal.begin() as session:
        entry = session.query(UserAuth, UserProfile).join(UserProfile).filter(
            UserAuth.Username == username
        ).with_for_update().first()
        if entry is None:
            raise UserNotFoundError
        user, profile = entry
        require_owner_or_admin(session, actor_uuid, user, admin_only=True)
        nickname_changed = 'nickname' in changes and user.Nickname != changes['nickname']
        if nickname_changed:
            user.Nickname = changes['nickname']
        for field, attr in (('bio', 'Bio'), ('homepage', 'Homepage'), ('canHostPermanent', 'CanHostPermanent')):
            if field in changes:
                setattr(profile, attr, changes[field])
        if nickname_changed:
            session.flush()
            bump_feed_revision(session)
        return _serialize_user(user, profile)


def set_title(username, title_type, title, *, actor_uuid):
    with SessionLocal.begin() as session:
        entry = session.query(UserAuth, UserProfile).join(UserProfile).filter(
            UserAuth.Username == username
        ).with_for_update().first()
        if entry is None:
            raise UserNotFoundError
        user, profile = entry
        require_owner_or_admin(session, actor_uuid, user, admin_only=True)
        if (profile.Title, profile.TitleType) != (title, title_type):
            profile.Title = title
            profile.TitleType = title_type
            session.flush()
            bump_feed_revision(session)
        return _serialize_user(user, profile)
