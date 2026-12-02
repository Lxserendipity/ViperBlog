import re
from pathlib import Path
from tempfile import TemporaryDirectory

import jwt
from flask import current_app, request, url_for
from PIL import Image, UnidentifiedImageError
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.utils import secure_filename

from authorization_server.token import check_token
from models.database.article_operation import Article
from models.database.base import SessionLocal
from models.database.user_operation import UserAuth, require_owner_or_admin
from utils.response import response

RESOURCE_TYPES = {"article": {"cover", "markdown", "resources"}, "user": {"avatar", "banner"}}
IMAGE_EXTENSIONS = {"PNG": ".png", "JPEG": ".jpg", "GIF": ".gif", "WEBP": ".webp"}


def _filename(file, sub_type):
    name = Path(secure_filename(file.filename or ""))
    extension = name.suffix.lower()
    if sub_type == "markdown":
        if extension != ".md":
            raise ValueError("Expected a Markdown document")
        content = file.stream.read()
        if b"\0" in content:
            raise ValueError("Expected UTF-8 Markdown")
        content.decode("utf-8-sig")
    else:
        if extension not in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
            raise ValueError("Unsupported image type")
        with Image.open(file.stream) as image:
            if image.format not in IMAGE_EXTENSIONS or image.width * image.height > 20_000_000:
                raise ValueError("Unsupported image")
            # The editor historically names JPEG bytes .png. Return a URL with the actual image type.
            if not (image.format == "JPEG" and extension == ".jpeg"):
                name = name.with_suffix(IMAGE_EXTENSIONS[image.format])
            image.verify()
    file.stream.seek(0)
    return name.name


def _store_files(root, directory, files, names, clear):
    directory.mkdir(parents=True, exist_ok=True)
    # Stage the complete batch on the same filesystem before replacing any current file.
    with TemporaryDirectory(dir=root, prefix=".upload-") as temp:
        for file, name in zip(files, names):
            file.save(Path(temp) / name)
        for name in names:
            (Path(temp) / name).replace(directory / name)
    if clear:
        for entry in directory.iterdir():
            if entry.name not in names and entry.is_file():
                entry.unlink()


def upload_file():
    token = request.cookies.get("Token")
    if not token:
        return response(100104, 401, "User is not logged in")
    try:
        requester = check_token(token)["UUID"]
    except (jwt.PyJWTError, KeyError):
        return response(100105, 401, "Invalid login")

    resource = request.form.get("resource", "")
    object_id = request.form.get("objectId", "")
    sub_type = request.form.get("subType", "")
    files = request.files.getlist("files")
    if sub_type not in RESOURCE_TYPES.get(resource, set()) or not files:
        return response(700100, 400, "Invalid upload parameters")
    if object_id.casefold() == "default":
        return response(400101, 403, "System resources are read-only")
    if resource == "article":
        if not re.fullmatch(r"[1-9][0-9]{0,9}", object_id):
            return response(700100, 400, "Invalid article ID")
    elif not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", object_id):
        return response(700100, 400, "Invalid username")

    try:
        with SessionLocal.begin() as session:
            viewer_level = session.query(UserAuth.PermissionLevel).filter_by(UUID=requester).scalar()
            if viewer_level is None:
                return response(100104, 401, "User is not logged in")
            # Serialize replacements for this resource across workers and retain its canonical directory name.
            if resource == "article":
                owner = session.query(Article.AuthorUUID).filter_by(ArticleId=int(object_id)).with_for_update().scalar()
                if owner is None:
                    return response(200100, 404, "Article not found")
            else:
                target = session.query(UserAuth).filter_by(Username=object_id).with_for_update().first()
                if target is None:
                    return response(100106, 404, "User not found")
                owner, object_id = target.UUID, target.Username
            target = session.get(UserAuth, owner, with_for_update=True)
            if target is None:
                return response(100106, 404, "User not found")
            require_owner_or_admin(session, requester, target)
            if object_id.casefold() == "default":
                return response(400101, 403, "System resources are read-only")
            root = Path(current_app.config["UPLOAD_FOLDER"]).resolve()
            directory = root / resource / object_id / sub_type
            if directory.resolve() != directory:
                return response(700100, 400, "Invalid resource directory")
            try:
                names = [_filename(file, sub_type) for file in files]
            except (ValueError, UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError):
                return response(700100, 400, "Invalid file content or type")
            if len(set(name.casefold() for name in names)) != len(names):
                return response(700100, 400, "Duplicate filenames")
            _store_files(root, directory, files, names, request.form.get("clearFolder", "true").lower() == "true")
        urls = [url_for("static", filename=f"{resource}/{object_id}/{sub_type}/{name}") for name in names]
        return response(700200, 200, "Success", {"urls": urls})
    except PermissionError:
        return response(400101, 403, "Forbidden")
    except (OSError, SQLAlchemyError):
        current_app.logger.exception("Could not store resource")
        return response(700101, 500, "Upload failed")
