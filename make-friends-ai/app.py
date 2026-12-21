import logging
import sys

from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS

from config import get_settings
from services.match_service import calculate_soul_match
from services.ai_chat_service import get_character, upsert_character, get_chat_messages, send_message, stream_send_message
from services.llm_service import llm
from utils.user_auth import require_login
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
    CORS(app, supports_credentials=True, allow_headers=["Content-Type", "satoken", "X-AI-API-Key"])

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "UP",
            "env": settings.ENV,
            "llm_provider": llm.provider,
            "llm_model": llm.model if hasattr(llm, "model") else llm._model,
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

    @app.route("/ai/character", methods=["GET"])
    @require_login
    def api_get_character():
        try:
            character = get_character(request.user_id)
            if character:
                character["created_at"] = str(character["created_at"]) if character.get("created_at") else None
                character["updated_at"] = str(character["updated_at"]) if character.get("updated_at") else None
                return jsonify({"code": 0, "data": character})
            return jsonify({"code": 0, "data": None})
        except Exception as e:
            logger.exception("/ai/character GET error")
            return jsonify({"code": 500, "message": f"服务器异常：{e}"}), 500

    @app.route("/ai/character", methods=["POST"])
    @require_login
    def api_upsert_character():
        try:
            data = request.get_json(force=True)
            character = upsert_character(request.user_id, data)
            character["created_at"] = str(character["created_at"]) if character.get("created_at") else None
            character["updated_at"] = str(character["updated_at"]) if character.get("updated_at") else None
            return jsonify({"code": 0, "data": character})
        except Exception as e:
            logger.exception("/ai/character POST error")
            return jsonify({"code": 500, "message": f"服务器异常：{e}"}), 500

    @app.route("/ai/chat/messages", methods=["GET"])
    @require_login
    def api_get_messages():
        try:
            cursor = int(request.args.get("cursor", 0))
            limit = int(request.args.get("limit", 20))
            character = get_character(request.user_id)
            if not character:
                return jsonify({"code": 0, "data": {"messages": [], "total": 0, "has_more": False, "next_cursor": 0}})
            result = get_chat_messages(request.user_id, character["id"], cursor, limit)
            return jsonify({"code": 0, "data": result})
        except Exception as e:
            logger.exception("/ai/chat/messages error")
            return jsonify({"code": 500, "message": f"服务器异常：{e}"}), 500

    @app.route("/ai/chat/send", methods=["POST"])
    @require_login
    def api_send_message():
        try:
            data = request.get_json(force=True)
            content = data.get("content", "").strip()
            if not content:
                return jsonify({"code": 400, "message": "消息内容不能为空"}), 400
            result = send_message(request.user_id, content)
            return jsonify({"code": 0, "data": result})
        except ValueError as e:
            return jsonify({"code": 400, "message": str(e)}), 400
        except Exception as e:
            logger.exception("/ai/chat/send error")
            return jsonify({"code": 500, "message": f"服务器异常：{e}"}), 500

    @app.route("/ai/chat/stream", methods=["POST"])
    @require_login
    def api_chat_stream():
        """流式对话：SSE 逐字返回，便于前端边收边合成语音。"""
        data = request.get_json(force=True) or {}
        content = (data.get("content") or "").strip()
        if not content:
            return jsonify({"code": 400, "message": "消息内容不能为空"}), 400
        user_id = request.user_id
        return Response(
            stream_with_context(stream_send_message(user_id, content)),
            mimetype="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    return app


app = create_app()


if __name__ == "__main__":
    logger.info(
        "Start MF AI Service: port=%s env=%s llm=%s/%s",
        settings.PORT, settings.ENV, llm.provider, llm.model
    )
    print(f"Health Check: http://localhost:{settings.PORT}/health")
    print(f"Soul Match  : POST http://localhost:{settings.PORT}/ai/soul-match")
    print(f"AI Chat     : GET/POST http://localhost:{settings.PORT}/ai/character")
    print(f"AI Messages : GET http://localhost:{settings.PORT}/ai/chat/messages")
    print(f"AI Send     : POST http://localhost:{settings.PORT}/ai/chat/send")
    app.run(
        host=settings.HOST,
        port=settings.PORT,
        debug=settings.ENV.lower() == "dev",
    )