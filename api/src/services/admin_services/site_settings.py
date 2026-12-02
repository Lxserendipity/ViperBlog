import base64
import hashlib
import hmac
import re
import smtplib
import ssl
from dataclasses import dataclass, field
from email.utils import formatdate, make_msgid

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy.dialects.mysql import insert

import config
from models.database.base import SessionLocal
from models.database.site import SiteSettings

SMTP_HOST = 'smtp.163.com'
SMTP_PORT = 465


@dataclass(frozen=True)
class SMTPSettings:
    host: str
    port: int
    security: str
    username: str
    password: str = field(repr=False)
    sender: str
    source: str


def valid_host(value):
    return len(value) <= 253 and all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', label)
                                     for label in value.split('.'))


def _fernet():
    key = hmac.digest(config.SECRET_KEY.encode(), b'lxsbbs:managed-smtp:fernet:v1', hashlib.sha256)
    return Fernet(base64.urlsafe_b64encode(key))


def encrypt_password(password):
    return _fernet().encrypt(password.encode())


def effective_smtp(settings):
    if settings and settings.SMTPUsername:
        try:
            password = _fernet().decrypt(settings.SMTPSecret).decode()
        except (InvalidToken, TypeError, UnicodeError):
            return None
        return SMTPSettings(settings.SMTPHost or SMTP_HOST, settings.SMTPPort or SMTP_PORT,
                            settings.SMTPSecurity or 'ssl', settings.SMTPUsername,
                            password, settings.SMTPUsername, 'managed')
    if (not all((config.SMTP_HOST, config.SMTP_USERNAME, config.SMTP_PASSWORD, config.SMTP_FROM))
            or config.SMTP_SECURITY not in ('ssl', 'starttls')):
        return None
    try:
        port = int(config.SMTP_PORT)
    except ValueError:
        return None
    if not 1 <= port <= 65535:
        return None
    return SMTPSettings(config.SMTP_HOST, port, config.SMTP_SECURITY, config.SMTP_USERNAME,
                        config.SMTP_PASSWORD, config.SMTP_FROM, 'environment')


def load_smtp():
    with SessionLocal() as session:
        return effective_smtp(session.get(SiteSettings, 1))


def send_message(settings, message):
    message['Date'] = formatdate(localtime=False, usegmt=True)
    message['Message-ID'] = make_msgid(domain=settings.sender.rsplit('@', 1)[-1])
    context = ssl.create_default_context()
    if settings.security == 'ssl':
        client = smtplib.SMTP_SSL(settings.host, settings.port, timeout=5, context=context)
    else:
        client = smtplib.SMTP(settings.host, settings.port, timeout=5)
    try:
        if settings.security == 'starttls':
            client.starttls(context=context)
        client.login(settings.username, settings.password)
        client.send_message(message)
    finally:
        client.close()


def lock_settings(session):
    statement = insert(SiteSettings).values(Id=1, Filing='')
    session.execute(statement.on_duplicate_key_update(Id=statement.inserted.Id))
    return session.get(SiteSettings, 1, with_for_update=True)


def public_settings(settings):
    version = settings.FaviconHash if settings else None
    return {'filing': settings.Filing if settings else '',
            'homeTitle': (settings.HomeTitle if settings else None) or '记录每一次思考，遇见更多可能',
            'browserTitle': (settings.BrowserTitle if settings else None) or 'LxsBBS · 内容社区',
            'faviconUrl': f'/api/site/favicon?v={version}' if version else ''}


def console_settings(settings):
    smtp = effective_smtp(settings)
    if settings and settings.SMTPUsername:
        username, source = settings.SMTPUsername, 'managed'
    elif smtp:
        username, source = smtp.username, smtp.source
    else:
        username, source = '', 'none'
    return {**public_settings(settings), 'smtp': {
        'username': username, 'configured': smtp is not None, 'source': source,
        'host': smtp.host if smtp else (settings.SMTPHost if settings else None) or SMTP_HOST,
        'port': smtp.port if smtp else (settings.SMTPPort if settings else None) or SMTP_PORT,
        'security': smtp.security if smtp else (settings.SMTPSecurity if settings else None) or 'ssl',
        'sender': smtp.sender if smtp else username,
    }}
