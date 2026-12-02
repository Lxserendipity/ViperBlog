from sqlalchemy import delete, or_, update
from models.database.article_operation import Article
from models.database.base import SessionLocal
from models.database.feed_revision import bump_feed_revision
from models.database.site import HostedImage
from models.database.token_operation import Token
from models.database.user_operation import UserAuth, UserFollow, UserProfile, SUPER_ADMIN_PERMISSION_LEVEL
from utils.hash_schemas import verify_password
from utils.response import response


def remove_account(actor_uuid, *, username=None, password=None):
    with SessionLocal.begin() as session:
        # Serialize changes to the existing super-admin set, including reciprocal removals.
        admins = session.query(UserAuth.UUID).filter(UserAuth.PermissionLevel >= SUPER_ADMIN_PERMISSION_LEVEL).order_by(UserAuth.UUID).with_for_update().all()
        protected = {row.UUID for row in admins}
        if username is not None:
            if actor_uuid not in protected:
                return response(400101, 403, 'Insufficient permissions')
            user = session.query(UserAuth).filter_by(Username=username).with_for_update().one_or_none()
        else:
            user = session.get(UserAuth, actor_uuid, with_for_update=True)
        if not user:
            return response(100106, 404, 'Account not found')
        uid = user.UUID
        if username is not None and uid == actor_uuid:
            return response(100102, 409, 'Use your own account settings')
        if username is None and not verify_password(user.PasswordHash, password):
            return response(100107, 400, 'Incorrect current password')
        if uid in protected and len(protected) == 1:
            return response(100102, 409, 'Another super administrator is required')
        session.execute(update(Article).where(Article.AuthorUUID == uid).values(AuthorUUID=None))
        session.execute(update(HostedImage).where(HostedImage.OwnerUUID == uid).values(OwnerUUID=None))
        session.execute(delete(Token).where(Token.UUID == uid))
        session.execute(delete(UserFollow).where(or_(UserFollow.FromUUID == uid, UserFollow.ToUUID == uid)))
        session.execute(delete(UserProfile).where(UserProfile.UUID == uid))
        session.execute(delete(UserAuth).where(UserAuth.UUID == uid))
        bump_feed_revision(session)
    return response(400203, 200, 'Account deleted')
