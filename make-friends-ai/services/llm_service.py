import json
import logging
import time
from typing import Optional, Tuple

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class LLMService:
    """统一大模型调用：默认本地 Ollama，可选 DeepSeek 云端备用。"""

    def __init__(self) -> None:
        provider = settings.LLM_PROVIDER
        self.provider = provider if provider in ("ollama", "deepseek") else "deepseek"

        if self.provider == "ollama":
            self._api_key = "ollama"
            self._base_url = settings.OLLAMA_BASE_URL.rstrip("/") + "/v1"
            self._model = settings.OLLAMA_MODEL
            self._timeout: Tuple[float, float] = (10, settings.OLLAMA_TIMEOUT)
            self._retry_count = settings.OLLAMA_RETRY
        else:
            if not settings.DEEPSEEK_API_KEY:
                logger.warning("DEEPSEEK_API_KEY not configured")
            self._api_key = settings.DEEPSEEK_API_KEY
            self._base_url = settings.DEEPSEEK_BASE_URL.rstrip("/")
            self._model = settings.DEEPSEEK_MODEL
            self._timeout = (10, settings.DEEPSEEK_TIMEOUT)
            self._retry_count = settings.DEEPSEEK_RETRY

        self.model = self._model
        self._session = requests.Session()
        # 本地 127.0.0.1 请求不走系统代理，避免代理干扰
        self._session.trust_env = False
        retry_policy = Retry(
            total=3,
            read=2,
            connect=3,
            status=3,
            backoff_factor=0.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET", "POST"),
            raise_on_status=False,
        )
        adapter = HTTPAdapter(pool_connections=30, pool_maxsize=60, max_retries=retry_policy)
        self._session.mount("https://", adapter)
        self._session.mount("http://", adapter)

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "User-Agent": "MakeFriends-AI-Service/1.0",
        }

    def _post(self, messages, *, temperature, max_tokens, response_json=False, stream=False):
        body = {
            "model": self._model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        # Ollama 的 OpenAI 兼容接口不支持 response_format，交给 prompt 约束即可
        if response_json and self.provider != "ollama":
            body["response_format"] = {"type": "json_object"}
        if stream:
            body["stream"] = True
        return self._session.post(
            f"{self._base_url}/chat/completions",
            headers=self._headers(),
            json=body,
            timeout=self._timeout,
            stream=stream,
        )

    def chat_messages(self, messages, *, temperature=0.7, max_tokens=2000,
                      response_json=False, retry: Optional[int] = None) -> str:
        retry_count = retry if retry is not None else self._retry_count
        total_attempts = retry_count + 1
        last_err = None
        for attempt in range(total_attempts):
            try:
                r = self._post(
                    messages, temperature=temperature, max_tokens=max_tokens,
                    response_json=response_json,
                )
                if r.status_code != 200:
                    raise RuntimeError(f"LLM HTTP {r.status_code}: {r.text[:500]}")
                data = r.json()
                content = (
                    data.get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )
                return content
            except Exception as e:
                last_err = e
                logger.warning("LLM attempt %s/%s failed [%s]: %s",
                               attempt + 1, total_attempts, type(e).__name__, e)
                if attempt < total_attempts - 1:
                    time.sleep(2 * (attempt + 1) - 1)
        raise RuntimeError(f"LLM failed after {total_attempts} attempts: {last_err}")

    def chat_completion(self, system_prompt, user_prompt, *, temperature=0.7,
                        max_tokens=2000, response_json=False, retry=None) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        return self.chat_messages(
            messages, temperature=temperature, max_tokens=max_tokens,
            response_json=response_json, retry=retry,
        )

    def stream_messages(self, messages, *, temperature=0.85, max_tokens=2000):
        resp = self._post(
            messages, temperature=temperature, max_tokens=max_tokens, stream=True
        )
        if resp.status_code != 200:
            raise RuntimeError(f"LLM HTTP {resp.status_code}: {resp.text[:500]}")
        try:
            for line in resp.iter_lines(decode_unicode=True):
                if not line:
                    continue
                payload = line[5:].strip() if line.startswith("data:") else line.strip()
                if not payload or payload == "[DONE]":
                    continue
                try:
                    obj = json.loads(payload)
                except json.JSONDecodeError:
                    continue
                choices = obj.get("choices") or [{}]
                delta = choices[0].get("delta") or {}
                text = delta.get("content") or ""
                if not text:
                    message = choices[0].get("message") or {}
                    text = message.get("content") or ""
                if text:
                    yield text
        finally:
            resp.close()

    def parse_json_safe(self, text: str):
        if not text:
            return None
        s = text.strip()
        if s.startswith("`"):
            s = s.strip("`")
            if s.lower().startswith("json"):
                s = s[4:]
            s = s.strip()
        try:
            return json.loads(s)
        except Exception as e:
            logger.warning("first json parse failed: %s", e)
            for l, r in (("{", "}"), ("[", "]")):
                p1 = s.find(l)
                p2 = s.rfind(r)
                if p1 != -1 and p2 != -1 and p2 > p1:
                    try:
                        return json.loads(s[p1:p2 + 1])
                    except Exception:
                        continue
            return None


llm = LLMService()
