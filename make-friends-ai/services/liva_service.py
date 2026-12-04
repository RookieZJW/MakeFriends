"""数字人（LiveTalking on AutoDL）驱动代理。

本机不跑模型，只把文本转成 HTTP 请求发给云端实例；视频画面由前端直接连云端
HTTP-FLV 流播放。公网只能开一个端口，所以云端用 Nginx 把 /lt/ 与 /live/ 分开。
"""
import logging
import time

from config import get_settings

logger = logging.getLogger("mf-ai.liva")

_session = None
_status_cache = {"ts": 0.0, "ok": False}


def _get_session():
    global _session
    if _session is None:
        import requests

        _session = requests.Session()
    return _session


def public_base() -> str:
    return get_settings().LIVA_PUBLIC_BASE.rstrip("/")


def stream_url() -> str:
    base = public_base()
    return f"{base}/live/stream0.flv" if base else ""


def api_url(path: str) -> str:
    return f"{public_base()}/lt/{path.lstrip('/')}"


def is_enabled() -> bool:
    return bool(public_base())


def health(force: bool = False) -> bool:
    """探测云端网关是否在线（缓存 10 秒，避免每次进入通话都多一次往返）。"""
    if not is_enabled():
        return False
    now = time.time()
    if not force and now - _status_cache["ts"] < 10:
        return _status_cache["ok"]
    ok = False
    try:
        resp = _get_session().get(f"{public_base()}/", timeout=(3, 6))
        ok = resp.status_code == 200
    except Exception:
        ok = False
    _status_cache.update(ts=now, ok=ok)
    return ok


def _post(path: str, payload: dict) -> dict:
    resp = _get_session().post(api_url(path), json=payload, timeout=(5, 30))
    if resp.status_code != 200:
        raise RuntimeError(f"数字人服务 HTTP {resp.status_code}: {resp.text[:200]}")
    data = resp.json()
    if isinstance(data, dict) and data.get("code") not in (None, 0, 200):
        raise RuntimeError(f"数字人服务返回异常: {str(data)[:200]}")
    return data or {}


def say(text: str, interrupt: bool = False, voice: str = "") -> None:
    """把一句回复交给数字人播报（echo 模式，TTS 用云端豆包音色，音画同一条流）。"""
    s = get_settings()
    payload = {
        "sessionid": s.LIVA_SESSION_ID,
        "type": "echo",
        "text": text,
        "interrupt": interrupt,
        "tts": {"ref_file": voice or s.LIVA_VOICE},
    }
    _post("human", payload)


def interrupt() -> None:
    _post("interrupt_talk", {"sessionid": get_settings().LIVA_SESSION_ID})


def is_speaking() -> bool:
    data = _post("is_speaking", {"sessionid": get_settings().LIVA_SESSION_ID})
    return bool(data.get("data"))
