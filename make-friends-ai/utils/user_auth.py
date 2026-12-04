import logging

import redis
from flask import request, jsonify
from functools import wraps

from config import get_settings

logger = logging.getLogger('mf-ai')
settings = get_settings()

_redis_client = None


def get_redis():
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD,
            db=0,
            decode_responses=True,
        )
    return _redis_client


def get_current_user_id() -> int | None:
    token = request.headers.get('satoken') or request.headers.get('Satoken')
    if not token:
        return None
    try:
        r = get_redis()
        data = r.get(f'satoken:login:token:{token}')
        if data:
            return int(data)
        return None
    except Exception as e:
        logger.warning('Redis auth check failed: %s', e)
        return None


def require_login(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = get_current_user_id()
        if user_id is None:
            return jsonify({'code': 401, 'message': '请先登录'}), 401
        request.user_id = user_id
        return f(*args, **kwargs)
    return decorated_function
