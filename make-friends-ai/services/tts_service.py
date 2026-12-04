"""语音合成服务：默认优先火山引擎豆包音色，未配置或失败时回退本地 SAPI。"""
import asyncio
import base64
import json
import logging
import os
import tempfile
import uuid

logger = logging.getLogger("mf-ai.tts")

# 语气 -> 语速偏移（SAPI Rate 范围 -10 ~ 10）
RATE_BY_TONE = {
    "温柔": -1,
    "活泼": 1,
    "高冷": -2,
    "幽默": 1,
    "知性": -1,
    "酷飒": 0,
}

# 语气 -> 火山引擎语速（取值 -50 ~ 100，100 代表 2 倍速）
VOLC_SPEECH_RATE_BY_TONE = {
    "温柔": -4,
    "活泼": 8,
    "高冷": -10,
    "幽默": 5,
    "知性": -3,
    "酷飒": 0,
}

EDGE_VOICE_FEMALE = "zh-CN-XiaoxiaoNeural"
EDGE_VOICE_MALE = "zh-CN-YunxiNeural"

VOLC_TTS_URL = "https://openspeech.bytedance.com/api/v3/tts/unidirectional"

_volc_session = None


def _get_volc_session():
    """复用 HTTP 连接，避免每句合成都重新做 TLS 握手。"""
    global _volc_session
    if _volc_session is None:
        import requests

        _volc_session = requests.Session()
    return _volc_session


def _sapi_synthesize(text: str, character: dict) -> str:
    import pythoncom
    import win32com.client

    tone = (character.get("tone") or "").strip()
    path = os.path.join(tempfile.gettempdir(), f"mf_tts_{uuid.uuid4().hex}.wav")

    # Flask 工作线程需要显式初始化 COM，否则 SAPI 会写不出音频数据
    pythoncom.CoInitialize()
    try:
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        stream = win32com.client.Dispatch("SAPI.SpFileStream")
        stream.Open(path, 3)  # 3 = SSFMCreateForWrite
        try:
            speaker.AudioOutputStream = stream
            speaker.Rate = RATE_BY_TONE.get(tone, 0)
            speaker.Volume = 100
            speaker.Speak(text)
            speaker.WaitUntilDone(15000)
        finally:
            stream.Close()
    finally:
        pythoncom.CoUninitialize()

    return path


def _volc_speaker(character: dict) -> str:
    from config import get_settings

    settings = get_settings()
    gender = (character.get("gender") or "female").strip()
    if gender == "male" and settings.VOLC_SPEAKER_MALE:
        return settings.VOLC_SPEAKER_MALE
    return settings.VOLC_SPEAKER_FEMALE


def _volc_synthesize(text: str, character: dict) -> str:
    """火山引擎豆包语音合成（HTTP 单向流式，收集全部分片后落盘为 mp3）。"""
    from config import get_settings

    settings = get_settings()
    if not settings.VOLC_API_KEY:
        raise RuntimeError("未配置 VOLC_API_KEY")

    tone = (character.get("tone") or "").strip()
    path = os.path.join(tempfile.gettempdir(), f"mf_tts_{uuid.uuid4().hex}.mp3")
    headers = {
        "X-Api-Key": settings.VOLC_API_KEY,
        "X-Api-Resource-Id": settings.VOLC_RESOURCE_ID,
        "X-Api-Request-Id": uuid.uuid4().hex,
        "Content-Type": "application/json",
    }
    body = {
        "req_params": {
            "text": text,
            "speaker": _volc_speaker(character),
            "audio_params": {
                "format": "mp3",
                "sample_rate": 24000,
                "speech_rate": VOLC_SPEECH_RATE_BY_TONE.get(tone, 0),
            },
        }
    }

    chunks = []
    with _get_volc_session().post(
        VOLC_TTS_URL, headers=headers, json=body, stream=True, timeout=(5, 60)
    ) as resp:
        if resp.status_code != 200:
            raise RuntimeError(f"火山 TTS HTTP {resp.status_code}: {resp.text[:300]}")
        for raw in resp.iter_lines():
            if not raw:
                continue
            line = raw.decode("utf-8", "ignore").strip()
            if line.startswith("data:"):
                line = line[5:].strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            code = obj.get("code")
            # 0 为正常分片，20000000 为服务端结束标记
            if code not in (0, 20000000):
                raise RuntimeError(f"火山 TTS 错误 {code}: {obj.get('message')}")
            data = obj.get("data")
            if data:
                chunks.append(base64.b64decode(data))

    if not chunks:
        raise RuntimeError("火山 TTS 未返回音频数据")
    with open(path, "wb") as f:
        f.write(b"".join(chunks))
    return path


def _edge_synthesize(text: str, character: dict) -> str:
    import edge_tts

    gender = (character.get("gender") or "female").strip()
    voice = EDGE_VOICE_MALE if gender == "male" else EDGE_VOICE_FEMALE
    path = os.path.join(tempfile.gettempdir(), f"mf_tts_{uuid.uuid4().hex}.mp3")
    asyncio.run(edge_tts.Communicate(text, voice).save(path))
    return path


def synthesize(text: str, character: dict) -> str:
    """合成语音，返回临时音频文件路径（调用方负责删除）。"""
    from config import get_settings

    settings = get_settings()
    provider = settings.TTS_PROVIDER or ("volcengine" if settings.VOLC_API_KEY else "sapi")

    if provider == "volcengine":
        try:
            return _volc_synthesize(text, character)
        except Exception:
            logger.warning("火山引擎语音合成失败，回退本地 SAPI", exc_info=True)
    elif provider == "edge":
        try:
            return _edge_synthesize(text, character)
        except Exception:
            logger.warning("edge-tts 合成失败，回退到本地 SAPI", exc_info=True)

    return _sapi_synthesize(text, character)
