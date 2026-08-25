import json
import logging
import time
from typing import Any, Optional, Tuple

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class LLMService:
    """DeepSeek LLM 调用封装（鲁棒版：连接池 + 超时拆分 + 指数退避重试）"""

    def __init__(self) -> None:
        if not settings.DEEPSEEK_API_KEY:
            logger.warning("DEEPSEEK_API_KEY not configured")
        self._api_key = settings.DEEPSEEK_API_KEY
        self._base_url = settings.DEEPSEEK_BASE_URL.rstrip("/")
        self._model = settings.DEEPSEEK_MODEL
        # 超时元组：(connect_timeout, read_timeout)
        # - connect 阶段 10s 足够（超过=网络抖动，赶紧 fail-fast 进入下一次重试）
        # - read 阶段给足 settings 配置时间（默认 90s），避免大模型慢输出被掐断
        self._timeout: Tuple[float, float] = (10, settings.DEEPSEEK_TIMEOUT)
        self._retry_count = settings.DEEPSEEK_RETRY

        # ======== 关键：requests Session + 连接池 + urllib3 Retry 策略 ========
        # 使用 Session 保持 Keep-Alive，避免每次重新 TLS 握手
        self._session = requests.Session()
        # 🔴 trust_env=False：禁用 requests 读取 Windows 系统级代理（注册表/IE 设置），
        #    否则某些机器上会自动走未配置通的代理，直接导致 HTTPSConnectionPool 错误
        self._session.trust_env = False

        # 连接池扩大：默认 pool_connections=10, pool_maxsize=10，扩大避免并发下排队
        # 增加 Retry：urllib3 层自动对 5xx / 429 / 连接错误做幂等重试（仅 GET/HEAD/OPTIONS），
        # 再加业务层自定义退避重试，双层保险
        retry_policy = Retry(
            total=3,
            read=2,
            connect=3,
            status=3,
            backoff_factor=0.5,  # urllib3 层退避 0.5/1/2s
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET", "POST"),  # POST 也允许 status-forcelist 重试（本项目 POST idempotent）
            raise_on_status=False,
        )
        adapter = HTTPAdapter(
            pool_connections=30,
            pool_maxsize=60,
            max_retries=retry_policy,
        )
        self._session.mount("https://", adapter)
        self._session.mount("http://", adapter)

    def chat_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        response_json: bool = False,
        retry: Optional[int] = None,
    ) -> str:
        # 入参 retry 兼容：如果调用方传了就用调用方的，否则用 settings 里配置的 DEEPSEEK_RETRY
        retry_count = retry if retry is not None else self._retry_count
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        body: dict = {
            "model": self._model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if response_json:
            body["response_format"] = {"type": "json_object"}

        last_err = None
        total_attempts = retry_count + 1  # retry_count 次重试 + 1 次首次 = 总共尝试次数
        for attempt in range(total_attempts):
            try:
                r = self._session.post(
                    f"{self._base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type": "application/json",
                        "User-Agent": "MakeFriends-AI-Service/1.0",
                    },
                    json=body,
                    timeout=self._timeout,
                )
                if r.status_code != 200:
                    # 429 限流 / 5xx 服务端错误 → 进入重试
                    raise RuntimeError(f"LLM HTTP {r.status_code}: {r.text[:500]}")
                data = r.json()
                content = (
                    data.get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )
                if attempt > 0:
                    logger.info("LLM success on attempt %s/%s", attempt + 1, total_attempts)
                return content
            except Exception as e:
                last_err = e
                err_cls = type(e).__name__
                logger.warning(
                    "LLM attempt %s/%s failed [%s]: %s",
                    attempt + 1, total_attempts, err_cls, e,
                )
                # 如果是最后一次尝试，不再 sleep
                if attempt < total_attempts - 1:
                    # 指数退避：1s → 3s → 5s（避免连续几毫秒内狂打同一个坏 CDN 节点）
                    backoff = 2 * (attempt + 1) - 1  # 1, 3, 5 ...
                    logger.info("sleep %ss before next retry", backoff)
                    time.sleep(backoff)

        # 全部尝试失败
        err_msg = (
            f"LLM failed finally after {total_attempts} attempts: "
            f"{type(last_err).__name__}: {last_err}"
        )
        logger.error(err_msg)
        raise RuntimeError(err_msg)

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
                        return json.loads(s[p1 : p2 + 1])
                    except Exception:
                        continue
            return None


llm = LLMService()
