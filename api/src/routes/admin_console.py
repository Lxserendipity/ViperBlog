from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from hashlib import sha256
from io import BytesIO
from math import ceil
from struct import error as StructError
from typing import Literal

from flask import g, request
from PIL import Image
from pydantic import BaseModel, ConfigDict, EmailStr, Field, ValidationError

from models.database.feed_revision import bump_feed_revision
from models.database.base import SessionLocal
from models.database.site import SiteSettings
from models.database.user_operation import ADMIN_PERMISSION_LEVEL, SUPER_ADMIN_PERMISSION_LEVEL, UserAuth
from services.admin_services import site_settings as settings_service
from services.user_services.account_removal import remove_account
from utils.response import response
from .admin import admin_bp, requires_super_admin

_ICON_LIMIT = 1024 * 1024
_ICON_DIMENSION = 256
_TEST_COOLDOWN = timedelta(seconds=60)


def _success(settings):
    return response(400203, 200, 'Success', settings_service.console_settings(settings))


@admin_bp.get('/console')
@requires_super_admin
def get_console():
    with SessionLocal() as session:
        return _success(session.get(SiteSettings, 1))


@admin_bp.patch('/console/site')
@requires_super_admin
def save_site():
    data = request.get_json(silent=True)
    fields = {'filing': 'Filing', 'homeTitle': 'HomeTitle', 'browserTitle': 'BrowserTitle'}
    if not isinstance(data, dict) or not data or data.keys() - fields.keys():
        return response(100102, 400, 'Invalid site settings')
    for value in data.values():
        if not isinstance(value, str) or len(value.strip()) > 80 or any(ord(c) < 32 for c in value):
            return response(100102, 400, 'Invalid site setting value')
    with SessionLocal.begin() as session:
        settings = settings_service.lock_settings(session)
        for key, value in data.items():
            setattr(settings, fields[key], value.strip())
        return _success(settings)


@admin_bp.patch('/console/users/<string:username>/role')
@requires_super_admin
def save_role(username):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != {'permissionLevel'}:
        return response(100102, 400, 'Invalid role')
    level = data['permissionLevel']
    if type(level) is not int or level not in (1, ADMIN_PERMISSION_LEVEL, SUPER_ADMIN_PERMISSION_LEVEL):
        return response(100102, 400, 'Invalid role')
    with SessionLocal.begin() as session:
        target_id = session.query(UserAuth.UUID).filter_by(Username=username).scalar()
        if target_id is None:
            return response(100106, 404, 'User not found')
        if target_id == g.admin_uuid:
            return response(100102, 409, 'Cannot change your own role')
        # Acquire both primary-key locks in the same order for reciprocal role changes.
        locked = {uid: session.get(UserAuth, uid, with_for_update=True)
                  for uid in sorted((g.admin_uuid, target_id))}
        actor, target = locked[g.admin_uuid], locked[target_id]
        if actor is None or actor.PermissionLevel < SUPER_ADMIN_PERMISSION_LEVEL:
            raise PermissionError
        if target is None:
            return response(100106, 404, 'User not found')
        if target.PermissionLevel != level:
            target.PermissionLevel = level
            bump_feed_revision(session)
        return response(400203, 200, 'Success', {'username': target.Username, 'permissionLevel': level})


@admin_bp.put('/console/favicon')
@requires_super_admin
def put_favicon():
    uploaded = request.files.getlist('icon')
    if len(uploaded) != 1:
        return response(100102, 400, 'Upload one favicon')
    source = uploaded[0].stream.read(_ICON_LIMIT + 1)
    if not source or len(source) > _ICON_LIMIT:
        return response(100102, 400, 'Favicon must be no larger than 1 MB')
    try:
        with Image.open(BytesIO(source), formats=['PNG', 'ICO']) as image:
            if not all(1 <= size <= _ICON_DIMENSION for size in image.size) or getattr(image, 'is_animated', False):
                raise ValueError
            pixels = image.convert('RGBA')
            normalized = Image.frombytes('RGBA', pixels.size, pixels.tobytes())
            encoded = BytesIO()
            normalized.save(encoded, 'PNG')
            png = encoded.getvalue()
    except (OSError, EOFError, ValueError, SyntaxError, IndexError, Image.DecompressionBombError, StructError):
        return response(100102, 400, 'Invalid favicon. Use PNG or ICO up to 256×256 pixels')
    with SessionLocal.begin() as session:
        settings = settings_service.lock_settings(session)
        settings.Favicon = png
        settings.FaviconHash = sha256(png).hexdigest()
        return _success(settings)


@admin_bp.delete('/console/favicon')
@requires_super_admin
def delete_favicon():
    with SessionLocal.begin() as session:
        settings = settings_service.lock_settings(session)
        settings.Favicon = None
        settings.FaviconHash = None
        return _success(settings)


class SMTPInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    username: EmailStr = Field(max_length=254)
    host: str = Field(default=settings_service.SMTP_HOST, min_length=1, max_length=253)
    port: int = Field(default=settings_service.SMTP_PORT, strict=True, ge=1, le=65535)
    security: Literal['ssl', 'starttls'] = 'ssl'
    password: str | None = Field(default=None, min_length=1, max_length=256, pattern=r'^[ -~]+$')


@admin_bp.patch('/console/smtp')
@requires_super_admin
def save_smtp():
    try:
        data = SMTPInput.model_validate(request.get_json(silent=True))
    except ValidationError:
        return response(100102, 400, 'Invalid SMTP settings')
    username = data.username
    host = data.host.strip().lower()
    if not settings_service.valid_host(host):
        return response(100102, 400, 'Invalid SMTP hostname')
    if data.password is None and 'password' in data.model_fields_set:
        return response(100102, 400, 'Invalid SMTP password')
    with SessionLocal.begin() as session:
        settings = settings_service.lock_settings(session)
        password = data.password
        if password is None:
            current = settings_service.effective_smtp(settings)
            if (current is None or current.username != username or
                    (current.host.lower(), current.port, current.security) != (host, data.port, data.security)):
                return response(100102, 400, 'Enter the SMTP password for the new connection')
            return _success(settings)
        settings.SMTPHost = host
        settings.SMTPPort = data.port
        settings.SMTPSecurity = data.security
        settings.SMTPUsername = username
        settings.SMTPSecret = settings_service.encrypt_password(password)
        return _success(settings)


@admin_bp.post('/console/smtp/test')
@requires_super_admin
def test_smtp():
    if request.args or request.get_data(cache=False):
        return response(100102, 400, 'Test SMTP does not accept parameters')
    with SessionLocal.begin() as session:
        settings = settings_service.lock_settings(session)
        smtp = settings_service.effective_smtp(settings)
        if smtp is None:
            return response(600103, 503, 'Configure SMTP before testing')
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        if settings.SMTPTestAt:
            remaining = settings.SMTPTestAt + _TEST_COOLDOWN - now
            if remaining > timedelta(0):
                result = response(600105, 429, 'Please wait before testing SMTP again')
                result.headers['Retry-After'] = str(ceil(remaining.total_seconds()))
                return result
        settings.SMTPTestAt = now
        data = settings_service.console_settings(settings)
    message = EmailMessage()
    message['From'] = smtp.sender
    message['To'] = smtp.sender
    message['Subject'] = 'LxsBBS SMTP 测试'
    message.set_content('这封邮件用于确认 LxsBBS 的 SMTP 发信设置。')
    try:
        settings_service.send_message(smtp, message)
    except (OSError, ValueError):
        return response(600103, 502, 'SMTP test delivery failed')
    return response(400203, 200, 'Success', data)


@admin_bp.delete('/console/users/<string:username>')
@requires_super_admin
def delete_console_user(username):
    return remove_account(g.admin_uuid, username=username)
