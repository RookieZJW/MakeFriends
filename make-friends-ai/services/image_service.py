"""AI 通话场景生成：以人物头像为参考图，调用火山方舟（Ark）Seedream 生成整屏画面。

人物与背景一次性生成，不再做抠图与合成。同一「提示词 + 参考图 + 尺寸」命中磁盘缓存，
不重复消耗生图额度。
"""
import base64
import hashlib
import logging
import os

from config import get_settings
from utils.user_auth import get_redis

logger = logging.getLogger("mf-ai.image")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERATED_DIR = os.path.join(PROJECT_ROOT, "generated")
os.makedirs(GENERATED_DIR, exist_ok=True)

# 按屏幕方向选择输出尺寸（Seedream 5.0 支持自定义宽高像素）
ORIENTATION_SIZES = {
    "landscape": "2048x1152",
    "portrait": "1152x2048",
    "square": "1536x1536",
}

_SCENE_PREFIX = (
    "以参考图片中的同一位人物为主角，保持人物的面部特征、发型和服装一致，"
    "生成一张真实自然的视频通话画面。"
)

_ORIENTATION_HINTS = {
    "landscape": "横屏 16:9 构图，人物半身像居中，头顶留少量空间，人物占画面高度约 85%，背景自然铺满两侧。",
    "portrait": "竖屏 9:16 构图，人物半身像居中，头顶留少量空间，人物占画面高度约 85%，背景自然铺满画面。",
    "square": "接近正方形的构图，人物半身像居中，人物占画面高度约 85%，背景自然铺满。",
}

_SCENE_SUFFIX = (
    "背景适度虚化以突出人物，光线与人物融合自然，"
    "不要分割线、拼贴感、文字或水印。场景："
)

_session = None


def _get_session():
    global _session
    if _session is None:
        import requests

        _session = requests.Session()
    return _session


def _image_mime(data: bytes) -> str:
    if data[:8].startswith(b"\x89PNG"):
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return "image/jpeg"


def _data_uri(data: bytes) -> str:
    mime = _image_mime(data)
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def _sniff_ext(data: bytes) -> str:
    return ".png" if data[:8].startswith(b"\x89PNG") else ".jpg"


def _cache_base(prompt: str, orientation: str, reference: bytes) -> str:
    s = get_settings()
    ref_digest = hashlib.sha1(reference).hexdigest()
    digest = hashlib.sha1(
        f"{s.ARK_IMAGE_MODEL}|{orientation}|{prompt}|{ref_digest}".encode("utf-8")
    ).hexdigest()[:20]
    return os.path.join(GENERATED_DIR, f"scene_{digest}")


def _build_prompt(scene_prompt: str, orientation: str) -> str:
    hint = _ORIENTATION_HINTS.get(orientation, _ORIENTATION_HINTS["landscape"])
    return f"{_SCENE_PREFIX}{hint}{_SCENE_SUFFIX}{scene_prompt}"


def _request_image(prompt: str, size: str, reference: bytes | None) -> bytes:
    """调用方舟生图接口，返回图片二进制。"""
    s = get_settings()
    if not s.ARK_API_KEY:
        raise RuntimeError("未配置 ARK_API_KEY（火山方舟 API Key）")

    body = {
        "model": s.ARK_IMAGE_MODEL,
        "prompt": prompt,
        "size": size,
        "response_format": "b64_json",
        "output_format": "jpeg",
        "watermark": False,
    }
    if reference:
        body["image"] = _data_uri(reference)

    resp = _get_session().post(
        f"{s.ARK_BASE_URL}/images/generations",
        headers={
            "Authorization": f"Bearer {s.ARK_API_KEY}",
            "Content-Type": "application/json",
        },
        json=body,
        timeout=(5, 180),
    )
    if resp.status_code != 200:
        raise RuntimeError(f"方舟生图 HTTP {resp.status_code}: {resp.text[:200]}")

    payload = resp.json()
    if payload.get("error"):
        raise RuntimeError(f"方舟生图失败: {str(payload['error'])[:200]}")
    item = (payload.get("data") or [{}])[0]

    if item.get("b64_json"):
        return base64.b64decode(item["b64_json"])
    if item.get("url"):
        img = _get_session().get(item["url"], timeout=(5, 120))
        if img.status_code != 200:
            raise RuntimeError(f"场景图下载失败 HTTP {img.status_code}")
        return img.content
    raise RuntimeError(f"方舟生图返回异常: {str(payload)[:200]}")


def generate_scene(scene_prompt: str, orientation: str, reference: bytes) -> str:
    """生成整屏通话场景，返回本地图片路径。按提示词、参考图和尺寸缓存。"""
    s = get_settings()
    if not s.ARK_API_KEY:
        raise RuntimeError("未配置 ARK_API_KEY（火山方舟 API Key）")

    orientation = orientation if orientation in ORIENTATION_SIZES else "landscape"
    base = _cache_base(scene_prompt, orientation, reference)
    for ext in (".jpg", ".png"):
        path = base + ext
        if os.path.exists(path) and os.path.getsize(path) > 0:
            return path

    data = _request_image(
        _build_prompt(scene_prompt, orientation),
        ORIENTATION_SIZES[orientation],
        reference,
    )

    path = base + _sniff_ext(data)
    with open(path, "wb") as f:
        f.write(data)
    logger.info("场景生成完成 %s (%d bytes)", os.path.basename(path), len(data))
    return path


_SCENE_KEY = "mf:ai:scene:{user_id}"


def remember_scene(user_id: int, prompt: str, orientation: str, path: str) -> None:
    """记住每个用户最后一次生成的场景，进入通话时直接复用，不重复生图。"""
    try:
        get_redis().hset(
            _SCENE_KEY.format(user_id=user_id),
            mapping={"prompt": prompt, "orientation": orientation, "path": path},
        )
    except Exception:
        logger.warning("保存用户场景缓存失败", exc_info=True)


def get_last_scene(user_id: int) -> dict | None:
    try:
        data = get_redis().hgetall(_SCENE_KEY.format(user_id=user_id))
    except Exception:
        logger.warning("读取用户场景缓存失败", exc_info=True)
        return None
    path = (data or {}).get("path") or ""
    if not path or not os.path.exists(path):
        return None
    return {
        "prompt": data.get("prompt", ""),
        "orientation": data.get("orientation", ""),
        "path": path,
    }


# ========== 数字人模式：只生成背景，人物由云端实时合成 ==========

_BG_PREFIX = (
    "生成一张视频通话用的空场景背景图。画面中不要出现任何人物、人脸、人形轮廓、"
    "身体、手部，也不要出现镜子或照片里的人物。只要真实自然的环境与陈设，光线柔和，"
    "中间区域留出空间给人物，背景适度虚化。不要文字、水印或拼贴感。场景："
)

_BG_HINTS = {
    "landscape": "横屏 16:9 构图，环境自然铺满整个画面。",
    "portrait": "竖屏 9:16 构图，环境自然铺满整个画面。",
    "square": "正方形构图，环境自然铺满整个画面。",
}

_BACKGROUND_KEY = "mf:ai:background:{user_id}"


def _bg_cache_base(prompt: str, orientation: str) -> str:
    s = get_settings()
    digest = hashlib.sha1(
        f"{s.ARK_IMAGE_MODEL}|bg|{orientation}|{prompt}".encode("utf-8")
    ).hexdigest()[:20]
    return os.path.join(GENERATED_DIR, f"bg_{digest}")


def generate_background(scene_prompt: str, orientation: str) -> str:
    """生成不含人物的背景图，供云端数字人叠加。按提示词与尺寸缓存。"""
    orientation = orientation if orientation in ORIENTATION_SIZES else "landscape"
    base = _bg_cache_base(scene_prompt, orientation)
    for ext in (".jpg", ".png"):
        path = base + ext
        if os.path.exists(path) and os.path.getsize(path) > 0:
            return path

    prompt = f"{_BG_PREFIX}{_BG_HINTS[orientation]}{scene_prompt}"
    data = _request_image(prompt, ORIENTATION_SIZES[orientation], None)
    path = base + _sniff_ext(data)
    with open(path, "wb") as f:
        f.write(data)
    logger.info("背景生成完成 %s (%d bytes)", os.path.basename(path), len(data))
    return path


def remember_background(user_id: int, prompt: str, orientation: str, path: str) -> None:
    try:
        get_redis().hset(
            _BACKGROUND_KEY.format(user_id=user_id),
            mapping={"prompt": prompt, "orientation": orientation, "path": path},
        )
    except Exception:
        logger.warning("保存用户背景缓存失败", exc_info=True)


def get_last_background(user_id: int) -> dict | None:
    try:
        data = get_redis().hgetall(_BACKGROUND_KEY.format(user_id=user_id))
    except Exception:
        logger.warning("读取用户背景缓存失败", exc_info=True)
        return None
    path = (data or {}).get("path") or ""
    if not path or not os.path.exists(path):
        return None
    return {
        "prompt": data.get("prompt", ""),
        "orientation": data.get("orientation", ""),
        "path": path,
    }
