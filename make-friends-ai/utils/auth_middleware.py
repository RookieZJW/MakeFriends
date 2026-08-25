from flask import request, jsonify
from functools import wraps
from config import get_settings

settings = get_settings()


def verify_ai_secret(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        x_ai_api_key = request.headers.get("X-AI-API-Key")
        if settings.ENV.lower() == "dev":
            client = request.remote_addr or ""
            if not x_ai_api_key and client in ("127.0.0.1", "::1", "localhost"):
                return f(*args, **kwargs)
        if not x_ai_api_key or x_ai_api_key != settings.AI_SERVICE_SECRET:
            return jsonify({"detail": "缺少或非法 X-AI-API-Key Header"}), 401
        return f(*args, **kwargs)
    return decorated_function