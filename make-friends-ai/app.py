import logging
import os
import sys
from urllib.parse import quote

from flask import Flask, request, jsonify, send_file, after_this_request, Response, stream_with_context
from flask_cors import CORS

from config import get_settings
from services.match_service import calculate_soul_match
from services.ai_chat_service import get_character, upsert_character, get_chat_messages, send_message, stream_send_message
from services.tts_service import synthesize
from services.image_service import (
    generate_scene, remember_scene, get_last_scene,
    generate_background, remember_background, get_last_background,
)
from services import liva_service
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

    @app.route("/ai/tts", methods=["POST"])
    @require_login
    def api_tts():
        """把 AI 回复合成为语音，供视频通话页面播放。"""
        tmp_path = None
        try:
            data = request.get_json(force=True) or {}
            text = (data.get("text") or "").strip()
            if not text:
                return jsonify({"code": 400, "message": "文本不能为空"}), 400
            # 单次通话回复限制长度，避免合成过慢
            text = text[:300]

            character = get_character(request.user_id) or {}
            tmp_path = synthesize(text, character)

            @after_this_request
            def _cleanup(response):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
                return response

            mimetype = "audio/wav" if tmp_path.endswith(".wav") else "audio/mpeg"
            return send_file(tmp_path, mimetype=mimetype, as_attachment=False)
        except Exception as e:
            logger.exception("/ai/tts error")
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            return jsonify({"code": 500, "message": f"语音合成失败：{e}"}), 500

    @app.route("/ai/scene/current", methods=["GET"])
    @require_login
    def api_scene_current():
        """返回当前用户上一次生成的场景；没有则 204，前端不再自动重新生成。"""
        cached = get_last_scene(request.user_id)
        if not cached:
            return "", 204
        resp = send_file(cached["path"], as_attachment=False)
        resp.headers["X-Scene-Prompt"] = quote(cached["prompt"], safe="")
        return resp

    @app.route("/ai/scene", methods=["POST"])
    @require_login
    def api_scene():
        """以人物头像为参考图，按提示词生成整屏通话场景，返回图片二进制。"""
        prompt = (request.form.get("prompt") or "").strip()
        orientation = (request.form.get("orientation") or "landscape").strip().lower()
        if not prompt:
            return jsonify({"code": 400, "message": "请先输入场景描述"}), 400
        if len(prompt) > 200:
            return jsonify({"code": 400, "message": "场景描述请控制在 200 字以内"}), 400
        if orientation not in ("landscape", "portrait", "square"):
            return jsonify({"code": 400, "message": "屏幕方向参数不合法"}), 400

        file = request.files.get("image")
        if not file:
            return jsonify({"code": 400, "message": "缺少人物参考图"}), 400
        raw = file.read()
        if not raw:
            return jsonify({"code": 400, "message": "人物参考图内容为空"}), 400
        if len(raw) > 12 * 1024 * 1024:
            return jsonify({"code": 400, "message": "人物参考图过大（上限 12MB）"}), 400

        try:
            path = generate_scene(prompt, orientation, raw)
            remember_scene(request.user_id, prompt, orientation, path)
            mimetype = "image/png" if path.endswith(".png") else "image/jpeg"
            return send_file(path, mimetype=mimetype, as_attachment=False)
        except Exception as e:
            logger.exception("/ai/scene error")
            return jsonify({"code": 500, "message": f"场景生成失败：{e}"}), 500

    # ========== 数字人模式：背景图 + 云端实时人物 ==========

    @app.route("/ai/background/current", methods=["GET"])
    @require_login
    def api_background_current():
        """返回上一次生成的「无人物」背景图；没有则 204。"""
        cached = get_last_background(request.user_id)
        if not cached:
            return "", 204
        resp = send_file(cached["path"], as_attachment=False)
        resp.headers["X-Scene-Prompt"] = quote(cached["prompt"], safe="")
        return resp

    @app.route("/ai/background", methods=["POST"])
    @require_login
    def api_background():
        """只生成背景（不含人物），人物由云端数字人实时叠加。"""
        prompt = (request.form.get("prompt") or "").strip()
        orientation = (request.form.get("orientation") or "landscape").strip().lower()
        if not prompt:
            return jsonify({"code": 400, "message": "请先输入场景描述"}), 400
        if len(prompt) > 200:
            return jsonify({"code": 400, "message": "场景描述请控制在 200 字以内"}), 400
        if orientation not in ("landscape", "portrait", "square"):
            return jsonify({"code": 400, "message": "屏幕方向参数不合法"}), 400
        try:
            path = generate_background(prompt, orientation)
            remember_background(request.user_id, prompt, orientation, path)
            mimetype = "image/png" if path.endswith(".png") else "image/jpeg"
            return send_file(path, mimetype=mimetype, as_attachment=False)
        except Exception as e:
            logger.exception("/ai/background error")
            return jsonify({"code": 500, "message": f"背景生成失败：{e}"}), 500

    @app.route("/ai/avatar/status", methods=["GET"])
    @require_login
    def api_avatar_status():
        """前端进入通话时先问这里：数字人是否可用、直播流地址是什么。"""
        enabled = liva_service.is_enabled()
        online = liva_service.health() if enabled else False
        return jsonify({
            "code": 0,
            "data": {
                "enabled": enabled,
                "online": online,
                "stream_url": liva_service.stream_url() if online else "",
            },
        })

    @app.route("/ai/avatar/say", methods=["POST"])
    @require_login
    def api_avatar_say():
        """把一句回复交给云端数字人播报（口型 + 音画同流）。"""
        data = request.get_json(force=True) or {}
        text = (data.get("text") or "").strip()
        if not text:
            return jsonify({"code": 400, "message": "文本不能为空"}), 400
        if not liva_service.is_enabled():
            return jsonify({"code": 503, "message": "数字人服务未配置"}), 503
        try:
            liva_service.say(
                text[:300],
                interrupt=bool(data.get("interrupt")),
                voice=(data.get("voice") or "").strip(),
            )
            return jsonify({"code": 0})
        except Exception as e:
            logger.exception("/ai/avatar/say error")
            return jsonify({"code": 502, "message": f"数字人播报失败：{e}"}), 502

    @app.route("/ai/avatar/speaking", methods=["GET"])
    @require_login
    def api_avatar_speaking():
        if not liva_service.is_enabled():
            return jsonify({"code": 0, "data": {"speaking": False}})
        try:
            return jsonify({"code": 0, "data": {"speaking": liva_service.is_speaking()}})
        except Exception:
            return jsonify({"code": 0, "data": {"speaking": False}})

    @app.route("/ai/avatar/interrupt", methods=["POST"])
    @require_login
    def api_avatar_interrupt():
        if not liva_service.is_enabled():
            return jsonify({"code": 503, "message": "数字人服务未配置"}), 503
        try:
            liva_service.interrupt()
            return jsonify({"code": 0})
        except Exception as e:
            logger.exception("/ai/avatar/interrupt error")
            return jsonify({"code": 502, "message": f"打断失败：{e}"}), 502

    return app


app = create_app()


if __name__ == "__main__":
    logger.info(
        "Start MF AI Service: port=%s env=%s llm=%s",
        settings.PORT, settings.ENV, settings.DEEPSEEK_MODEL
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