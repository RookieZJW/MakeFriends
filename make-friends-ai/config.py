from dotenv import load_dotenv
load_dotenv()

import os
from functools import lru_cache


class Settings:
    def __init__(self):
        self.DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
        self.DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        self.DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        self.DEEPSEEK_TIMEOUT = int(os.getenv("DEEPSEEK_TIMEOUT", "90"))
        self.DEEPSEEK_RETRY = int(os.getenv("DEEPSEEK_RETRY", "3"))  # 重试次数（不含首次，共 4 次尝试）
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = int(os.getenv("PORT", "5000"))
        self.ENV = os.getenv("ENV", "dev")
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
        self.AI_SERVICE_SECRET = os.getenv("AI_SERVICE_SECRET", "makefriends-ai-secret-2026-rokbj")
        self.REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")
        self.REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
        pwd = os.getenv("REDIS_PASSWORD", "")
        self.REDIS_PASSWORD = pwd if pwd else None
        self.REDIS_DB = int(os.getenv("REDIS_DB", "1"))
        self.CACHE_TTL_MATCH = int(os.getenv("CACHE_TTL_MATCH", "3600"))
        self.MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
        self.MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
        self.MYSQL_USER = os.getenv("MYSQL_USER", "root")
        self.MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
        self.MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "make_friends")

        # ========== 语音合成 ==========
        # 空值=自动（配置了 VOLC_API_KEY 用火山引擎，否则用本地 SAPI）
        self.TTS_PROVIDER = os.getenv("TTS_PROVIDER", "").strip().lower()
        self.VOLC_API_KEY = os.getenv("VOLC_API_KEY", "").strip()
        self.VOLC_RESOURCE_ID = os.getenv("VOLC_RESOURCE_ID", "seed-tts-2.0").strip()
        # 音色 ID 可在火山引擎控制台 > 音色库 复制后填入
        self.VOLC_SPEAKER_FEMALE = os.getenv("VOLC_SPEAKER_FEMALE", "zh_female_vv_uranus_bigtts").strip()
        self.VOLC_SPEAKER_MALE = os.getenv("VOLC_SPEAKER_MALE", "").strip()

        # ========== AI 生图（火山方舟 Ark：豆包文生图） ==========
        self.ARK_API_KEY = os.getenv("ARK_API_KEY", "").strip()
        self.ARK_BASE_URL = os.getenv("ARK_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3").strip().rstrip("/")
        # 可填模型名（doubao-seedream-5-0-pro-260628）或控制台的推理接入点（ep-xxx）
        self.ARK_IMAGE_MODEL = os.getenv("ARK_IMAGE_MODEL", "doubao-seedream-5-0-pro-260628").strip()

        # ========== 数字人（LiveTalking on AutoDL） ==========
        # 例：https://u39-b3fb-39a640fd.nmb2.seetacloud.com:8443
        self.LIVA_PUBLIC_BASE = os.getenv("LIVA_PUBLIC_BASE", "").strip().rstrip("/")
        self.LIVA_SESSION_ID = os.getenv("LIVA_SESSION_ID", "0").strip()
        self.LIVA_VOICE = os.getenv("LIVA_VOICE", "zh_female_qinqienv_uranus_bigtts").strip()


@lru_cache
def get_settings() -> Settings:
    return Settings()