import logging
import re

logger = logging.getLogger(__name__)

BAD_PATTERNS = [
    (r"\b(加微|加V|vx|wx|微信号|weixin|q群|扣扣|扣扣群)\b", "引导站外联系方式"),
    (r"(博彩|真人娱乐|彩票|外围|上门|空姐|兼职女|包夜)", "疑似涉黄/涉赌"),
    (r"(投资回报率|稳赚不赔|内幕消息|虚拟货币老师|跟单)", "疑似杀猪盘话术"),
    (r"(裸聊|上门服务|援交|学生妹)", "严重违规色情/诈骗"),
]


def keyword_check(text: str) -> dict:
    if not text:
        return {"pass": True, "label": "OK", "score": 0, "details": []}
    hits = []
    t = text.lower()
    for pat, label in BAD_PATTERNS:
        if re.search(pat, t, flags=re.IGNORECASE):
            hits.append(label)
    score = min(100, len(hits) * 50)
    if not hits:
        return {"pass": True, "label": "OK", "score": 0, "details": []}
    return {"pass": False, "label": hits[0], "score": score, "details": hits}


async def ai_moderate(text: str, *, level: str = "loose") -> dict:
    return keyword_check(text)