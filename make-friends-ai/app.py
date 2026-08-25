import logging
import sys

from flask import Flask, request, jsonify

from config import get_settings
from services.match_service import calculate_soul_match
from utils.auth_middleware import verify_ai_secret

settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger("mf-ai")


def create_app():
    app = Flask(__name__)

    @app.route("/health", methods=["GET"])
    def health():
        key = settings.DEEPSEEK_API_KEY or ""
        prefix = (key[:7] + "..." + key[-4:]) if len(key) >= 11 else ("已配置" if key else "未配置")
        return jsonify({
            "status": "UP",
            "env": settings.ENV,
            "llm_model": settings.DEEPSEEK_MODEL,
            "llm_key_prefix": prefix
        })

    @app.route("/ai/soul-match", methods=["POST"])
    @verify_ai_secret
    def api_soul_match():
        try:
            data = request.get_json(force=True)
            user_a = data.get("user_a") or {}
            user_b = data.get("user_b") or {}
            result = calculate_soul_match(user_a, user_b)
            return jsonify(result)
        except Exception as e:
            logger.exception("/ai/soul-match error")
            return jsonify({"detail": f"AI 匹配服务异常：{e}"}), 500

    return app


app = create_app()


if __name__ == "__main__":
    logger.info(
        "Start MF AI Service: port=%s env=%s llm=%s",
        settings.PORT, settings.ENV, settings.DEEPSEEK_MODEL
    )
    print(f"Health Check: http://localhost:{settings.PORT}/health")
    print(f"Soul Match  : POST http://localhost:{settings.PORT}/ai/soul-match")
    app.run(
        host=settings.HOST,
        port=settings.PORT,
        debug=settings.ENV.lower() == "dev",
    )