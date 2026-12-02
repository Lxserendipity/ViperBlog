import hashlib
import hmac
import logging
import secrets
from email.message import EmailMessage

import redis
from flask import current_app
from sqlalchemy.exc import SQLAlchemyError

import config
from services.admin_services.site_settings import load_smtp, send_message
from utils.response import response

CODE_TTL = 3 * 60
COOLDOWN = 60
_log = logging.getLogger('gunicorn.error')
_redis = redis.Redis.from_url(config.REDIS_URL, socket_timeout=2, socket_connect_timeout=2) if config.REDIS_URL else None
_subjects = {'login': '邮箱登录', 'register': '注册验证', 'reset': '重置密码'}

# Reserve the cooldown and update all limits together, including for unknown accounts.
_reserve = """
if redis.call('EXISTS', KEYS[1]) == 1 then return math.max(1, redis.call('TTL', KEYS[1])) end
for i = 2, #KEYS do
    if tonumber(redis.call('GET', KEYS[i]) or '0') >= tonumber(ARGV[i]) then
        return math.max(1, redis.call('TTL', KEYS[i]))
    end
end
redis.call('SET', KEYS[1], '1', 'EX', ARGV[1])
for i = 2, #KEYS do
    if redis.call('INCR', KEYS[i]) == 1 then redis.call('EXPIRE', KEYS[i], 3600) end
end
return 0
"""

_check = """
local current = redis.call('HMGET', KEYS[1], 'digest', 'attempts')
if not current[1] then return 0 end
if current[1] == ARGV[1] and ARGV[2] == 'use' then
    redis.call('DEL', KEYS[1])
    return 1
end
if redis.call('HINCRBY', KEYS[1], 'attempts', -1) <= 0 then redis.call('DEL', KEYS[1]) end
if current[1] == ARGV[1] then return 1 end
return 0
"""


class EmailCodeUnavailable(Exception):
    pass


def email_response(code, status, message, data=None):
    result = response(code, status, message, data)
    result.headers['Cache-Control'] = 'no-store'
    return result


def unavailable():
    return email_response(600103, 503, 'Email verification is unavailable')


def invalid_code():
    return email_response(600104, 400, 'Invalid or expired verification code')


def email_key(email):
    return email.lower()


def _hmac(*parts):
    message = '\0'.join(('lxsbbs-email-v1', *parts)).encode()
    return hmac.new(config.SECRET_KEY.encode(), message, hashlib.sha256).hexdigest()


def _code_key(email, purpose):
    return f'lxsbbs:email:code:{purpose}:{_hmac(email_key(email))}'


def _deliver(email, purpose, code, smtp):
    message = EmailMessage()
    message['From'] = smtp.sender
    message['To'] = email
    message['Subject'] = f'LxsBBS {_subjects[purpose]}验证码'
    message.set_content(f'你的 LxsBBS{_subjects[purpose]}验证码为 {code}，{CODE_TTL // 60} 分钟内有效。请勿将验证码告诉他人。')
    send_message(smtp, message)


def send_code(email, purpose, ip, binding):
    if not _redis:
        raise EmailCodeUnavailable
    try:
        smtp = load_smtp()
    except SQLAlchemyError:
        raise EmailCodeUnavailable from None
    if smtp is None:
        raise EmailCodeUnavailable
    address = _hmac(email_key(email))
    try:
        retry = _redis.eval(_reserve, 4, f'lxsbbs:email:cooldown:{address}', f'lxsbbs:email:quota:{address}',
                            f'lxsbbs:email:ip:{_hmac(ip)}', 'lxsbbs:email:global', COOLDOWN, 5, 20, 120)
        if retry:
            _log.info('Email code purpose=%s outcome=rate_limited retry_after=%s', purpose, retry)
            result = email_response(600105, 429, 'Please wait before requesting another code')
            result.headers['Retry-After'] = str(max(1, retry))
            return result
        if purpose == 'register' and binding is None:
            return email_response(100110, 409, 'Email already registered')
        if binding is not None:
            code = f'{secrets.randbelow(1_000_000):06d}'
            key = _code_key(email, purpose)
            with _redis.pipeline() as pipe:
                pipe.hset(key, mapping={'digest': _hmac(purpose, email_key(email), binding, code), 'attempts': 5})
                pipe.expire(key, CODE_TTL)
                pipe.execute()
            try:
                _deliver(email, purpose, code, smtp)
                _log.info('Email code purpose=%s domain=%s outcome=smtp_accepted', purpose, email.rsplit('@', 1)[-1])
            except (OSError, ValueError) as error:
                current_app.logger.warning('Email code purpose=%s outcome=smtp_error type=%s', purpose, type(error).__name__)
                _redis.delete(key)
                raise EmailCodeUnavailable from None
        else:
            _log.info('Email code purpose=%s outcome=ineligible', purpose)
    except redis.RedisError:
        raise EmailCodeUnavailable from None
    return email_response(600200, 200, 'If the address is eligible, a verification code will be sent',
                          {'expiresIn': CODE_TTL, 'resendAfter': COOLDOWN})


def verify_code(email, purpose, code, binding='', *, consume=True):
    if _redis is None:
        raise EmailCodeUnavailable
    try:
        return bool(_redis.eval(_check, 1, _code_key(email, purpose),
                                _hmac(purpose, email_key(email), binding, code), 'use' if consume else 'check'))
    except redis.RedisError:
        raise EmailCodeUnavailable from None
