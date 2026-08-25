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


@lru_cache
def get_settings() -> Settings:
    return Settings()