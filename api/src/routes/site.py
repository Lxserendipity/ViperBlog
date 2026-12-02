from datetime import datetime, timedelta, timezone
from io import BytesIO
from uuid import UUID, uuid4

import jwt
from PIL import Image, UnidentifiedImageError
from flask import Blueprint, Response, request
from sqlalchemy import or_
from sqlalchemy.orm import load_only

import config
from authorization_server.token import check_token
from models.database.base import SessionLocal
from models.database.site import HostedImage, SiteSettings
from models.database.user_operation import UserProfile, UserAuth
from services.admin_services.site_settings import public_settings
from utils.response import response

site_bp = Blueprint('Site', __name__)
_IMAGE_LIMIT = 5 * 1024 * 1024
_IMAGE_TYPES = {'PNG': 'image/png', 'JPEG': 'image/jpeg', 'GIF': 'image/gif', 'WEBP': 'image/webp'}


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def cleanup_images():
    with SessionLocal.begin() as session:
        session.query(HostedImage).filter(HostedImage.ExpiresAt <= utc_now()).delete()


@site_bp.get('/settings')
def get_settings():
    with SessionLocal() as session:
        return response(400203, 200, 'Success', public_settings(session.get(SiteSettings, 1)))


@site_bp.get('/favicon')
def get_favicon():
    with SessionLocal() as session:
        row = session.query(SiteSettings.Favicon, SiteSettings.FaviconHash).filter_by(Id=1).first()
        version = request.args.get('v')
        if row is None or not row.Favicon or (version is not None and version != row.FaviconHash):
            return Response(status=404, headers={'Cache-Control': 'no-store'})
        return Response(row.Favicon, mimetype='image/png', headers={
            'Cache-Control': 'public, max-age=31536000, immutable' if version else 'no-cache',
            'X-Content-Type-Options': 'nosniff',
        })


def _viewer(session, lock=False):
    user_uuid = check_token(request.cookies.get('Token', ''))['UUID']
    query = session.query(UserProfile).join(UserAuth).filter(UserAuth.UUID == user_uuid)
    if lock:
        query = query.with_for_update()
    return query.first()


def _image_metadata(image):
    def timestamp(value):
        return value.isoformat(timespec='seconds') + 'Z' if value else None
    return {
        'url': f'/api/site/images/{UUID(hex=image.Id)}',
        'uploadedAt': timestamp(image.UploadedAt),
        'expiresAt': timestamp(image.ExpiresAt),
    }


@site_bp.get('/images/self')
def image_history():
    page = request.args.get('page', 1, type=int)
    if not 1 <= page <= 10000:
        return response(100102, 400, 'Invalid page')
    try:
        with SessionLocal() as session:
            viewer = _viewer(session)
            if viewer is None:
                return response(100104, 401, 'User is not logged in')
            rows = session.query(HostedImage).options(
                load_only(HostedImage.Id, HostedImage.UploadedAt, HostedImage.ExpiresAt)
            ).filter(
                HostedImage.OwnerUUID == viewer.UUID,
                or_(HostedImage.ExpiresAt.is_(None), HostedImage.ExpiresAt > utc_now()),
            ).order_by(HostedImage.UploadedAt.desc(), HostedImage.Id.desc()).offset((page - 1) * 20).limit(21).all()
            result = response(400203, 200, 'Success', {
                'items': [_image_metadata(row) for row in rows[:20]],
                'hasMore': len(rows) > 20,
                'canHostPermanent': viewer.CanHostPermanent,
            })
            result.headers['Cache-Control'] = 'private, no-store'
            return result
    except (jwt.PyJWTError, KeyError):
        return response(100104, 401, 'User is not logged in')


@site_bp.post('/images')
def upload_image():
    try:
        check_token(request.cookies.get('Token', ''))
    except (jwt.PyJWTError, KeyError):
        return response(100104, 401, 'User is not logged in')
    permanent = request.form.get('permanent') == 'true'
    file = request.files.get('image')
    content = file.stream.read(_IMAGE_LIMIT + 1) if file else b''
    if not content or len(content) > _IMAGE_LIMIT:
        return response(100102, 400, 'Image must be no larger than 5 MB')
    try:
        with Image.open(BytesIO(content)) as image:
            mime = _IMAGE_TYPES.get(image.format)
            if not mime or image.width * image.height > 20_000_000:
                return response(100102, 400, 'Unsupported image')
            image.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        return response(100102, 400, 'Invalid image')
    image_id = uuid4().hex
    now = utc_now()
    expires = None if permanent else now + timedelta(seconds=config.IMAGE_TTL_SECONDS)
    with SessionLocal.begin() as session:
        viewer = _viewer(session, lock=permanent)
        if viewer is None:
            return response(100104, 401, 'User is not logged in')
        if permanent and not viewer.CanHostPermanent:
            return response(400101, 403, 'Permanent image permission required')
        image = HostedImage(Id=image_id, Mime=mime, Content=content, ExpiresAt=expires,
                            OwnerUUID=viewer.UUID, UploadedAt=now)
        session.add(image)
        metadata = _image_metadata(image)
    return response(700200, 201, 'Success', metadata)


@site_bp.get('/images/<uuid:image_id>')
def get_image(image_id):
    with SessionLocal() as session:
        image = session.get(HostedImage, image_id.hex)
        if not image or (image.ExpiresAt is not None and image.ExpiresAt <= utc_now()):
            return Response(status=404, headers={'Cache-Control': 'no-store'})
        return Response(image.Content, mimetype=image.Mime, headers={
            'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff',
        })
