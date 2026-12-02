from functools import wraps
from typing import Literal
from urllib.parse import urlsplit

import jwt
from flask import Blueprint, g, request
from pydantic import BaseModel, ConfigDict, Field, StrictBool, ValidationError, field_validator
from sqlalchemy.exc import SQLAlchemyError

from authorization_server.token import check_token
from models.database.user_operation import (
    ADMIN_PERMISSION_LEVEL, SUPER_ADMIN_PERMISSION_LEVEL, UserAuth, UserNotFoundError,
    get_permission_level, require_owner_or_admin,
)
from services.admin_services.user_titles import list_users, set_title, update_public_profile
from models.database.base import SessionLocal
from models.database.article_operation import Article
from models.database.feed_revision import bump_feed_revision
from utils.response import response as res

admin_bp = Blueprint('Admin', __name__)



def requires_admin(handler, *, minimum=ADMIN_PERMISSION_LEVEL):
    @wraps(handler)
    def authorized(*args, **kwargs):
        token = request.cookies.get('Token')
        if not token:
            return res(100104, 401, 'User is not logged in')
        try:
            user_uuid = check_token(token)['UUID']
            if get_permission_level(user_uuid) < minimum:
                return res(400101, 403, 'Insufficient permissions')
            g.admin_uuid = user_uuid
            return handler(*args, **kwargs)
        except PermissionError:
            return res(400101, 403, 'Insufficient permissions')
        except (jwt.PyJWTError, UserNotFoundError):
            return res(100105, 401, 'The token is invalid or has expired')
        except SQLAlchemyError:
            return res(500103, 500, 'Unknown database error')
    return authorized


def requires_super_admin(handler):
    return requires_admin(handler, minimum=SUPER_ADMIN_PERMISSION_LEVEL)


class TitleInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    titleType: Literal['normal', 'official']
    title: str | None = Field(None, max_length=30)

    @field_validator('title', mode='before')
    @classmethod
    def trim_title(cls, value):
        return value.strip() or None if isinstance(value, str) else value


@admin_bp.get('/users')
@requires_admin
def users():
    query = request.args.get('q', '').strip()
    page = request.args.get('page', '1')
    limit = request.args.get('limit', '20')
    if (len(query) > 80 or not page.isascii() or not page.isdigit() or len(page) > 6
            or not limit.isascii() or not limit.isdigit() or len(limit) > 2
            or not 1 <= int(page) or not 1 <= int(limit) <= 50):
        return res(100102, 400, 'Invalid search or pagination')
    return res(400203, 200, 'Success', list_users(query, int(page), int(limit)))


@admin_bp.patch('/users/<string:username>/title')
@requires_admin
def update_title(username):
    try:
        checked = TitleInput.model_validate(request.get_json(silent=True))
    except ValidationError as error:
        return res(100102, 400, 'Input Format Error', [item['msg'] for item in error.errors()])
    return _save_title(username, checked.titleType, checked.title)


@admin_bp.delete('/users/<string:username>/title')
@requires_admin
def remove_title(username):
    return _save_title(username, 'normal', None)


class PublicProfileInput(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    nickname: str | None = Field(None, min_length=1, max_length=20)
    bio: str | None = Field(None, max_length=100)
    homepage: str | None = Field(None, max_length=255)
    canHostPermanent: StrictBool | None = None

    @field_validator('homepage')
    @classmethod
    def validate_homepage(cls, value):
        if not value:
            return None
        if any(c.isspace() or ord(c) < 32 for c in value) or '\\' in value:
            raise ValueError('Invalid homepage URL')
        url = urlsplit(value)
        if url.scheme not in ('http', 'https') or not url.hostname or url.username is not None:
            raise ValueError('Homepage URL must use HTTP or HTTPS')
        return value


@admin_bp.patch('/users/<string:username>/profile')
@requires_admin
def update_profile(username):
    try:
        changes = PublicProfileInput.model_validate(request.get_json(silent=True)).model_dump(exclude_unset=True)
    except ValidationError:
        return res(100102, 400, 'Invalid profile settings')
    if not changes or any(field in changes and changes[field] is None for field in ('nickname', 'canHostPermanent')):
        return res(100102, 400, 'Invalid profile settings')
    try:
        data = update_public_profile(username, changes, actor_uuid=g.admin_uuid)
    except UserNotFoundError:
        return res(100106, 404, 'User not found')
    return res(400203, 200, 'Success', data)


def _save_title(username, title_type, title):
    try:
        data = set_title(username, title_type, title, actor_uuid=g.admin_uuid)
    except UserNotFoundError:
        return res(100106, 404, 'User not found')
    return res(400203, 200, 'Success', data)

class CategoryInput(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    category: str = Field(..., min_length=1, max_length=255)

@admin_bp.patch('/articles/<int:article_id>/category')
@requires_admin
def update_category(article_id):
    try:
        category = CategoryInput.model_validate(request.get_json(silent=True)).category
    except ValidationError:
        return res(100102, 400, 'Invalid category')
    with SessionLocal() as session:
        article = session.get(Article, article_id, with_for_update=True)
        if article is None:
            return res(100106, 404, 'Article not found')
        owner = session.get(UserAuth, article.AuthorUUID, with_for_update=True)
        if owner is None:
            return res(100106, 404, 'User not found')
        require_owner_or_admin(session, g.admin_uuid, owner, admin_only=True)
        article.Category = category
        bump_feed_revision(session)
        session.commit()
    return res(400203, 200, 'Success', {'articleId': article_id, 'category': category})
