from dotenv import load_dotenv
load_dotenv()

import os
from functools import lru_cache


class Settings:
    def __init__(self):
        # ========== 大模型供应商：ollama（本地） / deepseek（云端备用） ==========
        self.LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").strip().lower()

        # 本地 Ollama（OpenAI 兼容接口）
        self.OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").strip().rstrip("/")
        self.OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3.8:27b").strip()
        self.OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "300"))
        self.OLLAMA_RETRY = int(os.getenv("OLLAMA_RETRY", "1"))

        # DeepSeek 备用配置（LLM_PROVIDER=deepseek 时生效）
        self.DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
        self.DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        self.DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        self.DEEPSEEK_TIMEOUT = int(os.getenv("DEEPSEEK_TIMEOUT", "90"))
        self.DEEPSEEK_RETRY = int(os.getenv("DEEPSEEK_RETRY", "3"))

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


@lru_cache
def get_settings() -> Settings:
    return Settings()
