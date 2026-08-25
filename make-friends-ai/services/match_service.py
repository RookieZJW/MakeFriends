import hashlib
import json
import logging
from typing import Any, List, Optional, Dict

from config import get_settings
from services.llm_service import llm

logger = logging.getLogger(__name__)
settings = get_settings()


MATCH_SYSTEM_PROMPT = """你是搭伴 App 的资深恋爱&社交匹配咨询师，擅长通过两个人的基础资料、兴趣爱好、个性签名、城市和职业等信息，给出一份真正有用的灵魂契合度匹配分析。

你的输出必须是合法 JSON，且只能输出 JSON，不能有任何额外文字说明、不能有 Markdown 代码块。JSON 结构严格遵守：
{
  "total_score": 0-100 整数,
  "level": "灵魂伴侣/天作之合/一拍即合/友好相识/有缘无分",
  "summary": "2-3 句温暖真诚的总结",
  "dimensions": [
    {"name": "兴趣爱好", "score": 0-100, "reason": "一句话原因"},
    {"name": "价值观与生活方式", "score": 0-100, "reason": ""},
    {"name": "性格与沟通风格", "score": 0-100, "reason": ""},
    {"name": "现实条件契合度(城市/年龄/职业)", "score": 0-100, "reason": ""}
  ],
  "reasons_why": ["3 条为什么合得来"],
  "risks": ["2 条需要磨合的点，没有就空数组"],
  "icebreakers": ["3 条结合两人具体特点写的破冰开场白，不要通用话"],
  "suggest_first_topic": "最建议聊的第一个话题一句话"
}

打分规则：
- 95+ 灵魂伴侣（极少出现，两人真的很像）
- 85-94 天作之合
- 72-84 一拍即合（最常见高分）
- 60-71 友好相识
- <60 有缘无分

打分注意：
1. 不能因为信息少就打极低，最低也要给 45-55 的基准分。
2. 明显互补也要给高分（例如一个内向一个外向、都喜欢旅游）。
3. 维度分数总和/4 约等于 total_score，不要总分离谱。
4. 破冰话术必须具体：结合昵称、城市、职业、爱好、签名等任意已知信息，不要说"你好呀很高兴认识你"这种废话。"""


def _build_user_text(user: dict) -> str:
    gender_cn = {1: "男生", 2: "女生"}.get(int(user.get("gender") or 0), "未填写性别")
    nickname = user.get("nickname") or "匿名用户"
    age = user.get("age") or "年龄未知"
    city = user.get("city") or "未填写城市"
    occupation = user.get("occupation") or "未填写职业"
    signature = user.get("signature") or "（没有填写个性签名）"
    hobbies = user.get("hobbies") or "（没有填写爱好）"
    height = user.get("height") or "未填写"
    weight = user.get("weight") or "未填写"
    return (
        f"【昵称】{nickname}\n"
        f"【基本情况】{age}岁 / {gender_cn} / 身高{height}cm / 体重{weight}kg\n"
        f"【所在城市】{city}\n"
        f"【职业】{occupation}\n"
        f"【个性签名】{signature}\n"
        f"【兴趣爱好】{hobbies}"
    )


def _fallback_match(user_a, user_b, reason: str) -> dict:
    a_hobbies = set((user_a.get("hobbies") or "").replace("，", ",").split(","))
    b_hobbies = set((user_b.get("hobbies") or "").replace("，", ",").split(","))
    same_hobbies = len([h for h in a_hobbies & b_hobbies if h.strip()])
    same_city = 1 if (user_a.get("city") and user_b.get("city") and user_a["city"] == user_b["city"]) else 0
    try:
        age_diff = abs(int(user_a.get("age") or 0) - int(user_b.get("age") or 0))
    except Exception:
        age_diff = 999
    age_ok = 1 if 0 <= age_diff <= 10 else 0
    base = 55 + same_hobbies * 4 + same_city * 8 + age_ok * 5
    score = max(45, min(85, base))
    if score >= 85:
        level = "天作之合"
    elif score >= 72:
        level = "一拍即合"
    elif score >= 60:
        level = "友好相识"
    else:
        level = "有缘无分"
    dims = [
        {"name": "兴趣爱好", "score": min(100, 50 + same_hobbies * 10), "reason": f"共同爱好 {same_hobbies} 个"},
        {"name": "价值观与生活方式", "score": min(100, base - 5), "reason": "资料有限，默认中性偏积极（LLM 未返回时保底）"},
        {"name": "性格与沟通风格", "score": min(100, base), "reason": "资料有限，暂未深度分析"},
        {"name": "现实条件契合度", "score": min(100, 50 + same_city * 15 + age_ok * 10),
         "reason": ("同城，" if same_city else "异地，") + ("年龄接近" if age_ok else "年龄相差较大")},
    ]
    nick_a = user_a.get("nickname") or "TA"
    nick_b = user_b.get("nickname") or "你好"
    ice = [
        f"嗨{nick_b}！看你在{user_b.get('city', '')}，我是{nick_a}，有机会周末一起出去玩吗？",
        f"你的爱好里有 {(list(b_hobbies)[:1] or ['生活'])[0]}，我也挺感兴趣的，能聊聊你一般怎么玩吗？",
        f"看了你的签名，好像你是{'学生党' if '学生' in str(user_b.get('occupation', '')) else '上班族'}，我也是！考试周一般怎么解压？",
    ]
    return {
        "user_a_id": user_a.get("id") or 0,
        "user_b_id": user_b.get("id") or 0,
        "total_score": score,
        "level": level,
        "summary": f"这是一份【规则保底版】匹配分析（LLM 调用失败：{reason}）。根据你们目前填写的资料，属于 {level} 档，建议先聊聊兴趣爱好和周末安排，破冰成功率会更高。",
        "dimensions": dims,
        "reasons_why": [f"共同兴趣点有 {same_hobbies} 个，至少有话题", "城市和年龄没有硬伤"],
        "risks": ["资料还不够完整，建议都完善签名和爱好后再测一次", "性格维度还没深度分析，多聊两句再判断"],
        "icebreakers": ice,
        "suggest_first_topic": "聊聊周末一般怎么安排（吃饭/电影/探店/运动）",
        "used_cache": False,
    }


def _cache_key(user_a, user_b) -> str:
    keys = ["id","nickname","age","gender","city","occupation","signature","hobbies","height","weight"]
    a = {k: user_a.get(k) for k in keys if user_a.get(k) is not None}
    b = {k: user_b.get(k) for k in keys if user_b.get(k) is not None}
    raw = json.dumps([sorted(a.items()), sorted(b.items())], ensure_ascii=False, sort_keys=True)
    digest = hashlib.md5(raw.encode("utf-8")).hexdigest()
    return f"mf:ai:soulmatch:{digest}"


_redis_client = None
def _get_redis():
    global _redis_client
    if _redis_client is not None:
        return _redis_client
    try:
        import redis
        kwargs = dict(host=settings.REDIS_HOST, port=settings.REDIS_PORT, db=settings.REDIS_DB, decode_responses=True, socket_connect_timeout=2)
        if settings.REDIS_PASSWORD:
            kwargs["password"] = settings.REDIS_PASSWORD
        c = redis.Redis(**kwargs)
        c.ping()
        _redis_client = c
        return _redis_client
    except Exception as e:
        logger.info("Redis disabled, no cache: %s", e)
        return None


def _clamp_score(x):
    try:
        x = int(x)
        return max(0, min(100, x))
    except Exception:
        return 60


def calculate_soul_match(user_a: dict, user_b: dict) -> dict:
    cache_key = _cache_key(user_a, user_b)
    r = _get_redis()
    if r:
        try:
            cached = r.get(cache_key)
            if cached:
                data = json.loads(cached)
                data["used_cache"] = True
                return data
        except Exception as e:
            logger.warning("read cache failed: %s", e)

    a_text = _build_user_text(user_a)
    b_text = _build_user_text(user_b)
    user_prompt = f"【用户A（发起匹配的人）】\n{a_text}\n\n【用户B（被匹配的人）】\n{b_text}\n\n请严格按 JSON 格式输出灵魂匹配分析。"

    try:
        raw = llm.chat_completion(
            MATCH_SYSTEM_PROMPT,
            user_prompt,
            temperature=0.75,
            max_tokens=2200,
            response_json=True,
            retry=2,
        )
        parsed = llm.parse_json_safe(raw)
        if not parsed or not isinstance(parsed, dict):
            raise RuntimeError(f"LLM output is not an object: {raw[:300]}")
        # 规范字段
        result = {
            "user_a_id": user_a.get("id") or 0,
            "user_b_id": user_b.get("id") or 0,
            "total_score": _clamp_score(parsed.get("total_score", 60)),
            "level": parsed.get("level") or "友好相识",
            "summary": parsed.get("summary") or "暂无总结",
            "dimensions": parsed.get("dimensions") or [],
            "reasons_why": parsed.get("reasons_why") or [],
            "risks": parsed.get("risks") or [],
            "icebreakers": parsed.get("icebreakers") or [],
            "suggest_first_topic": parsed.get("suggest_first_topic") or "",
            "used_cache": False,
        }
        # 规范维度score范围
        for d in result["dimensions"]:
            if isinstance(d, dict):
                d["score"] = _clamp_score(d.get("score", 60))
    except Exception as e:
        logger.exception("AI match failed, fallback to rule engine: %s", e)
        result = _fallback_match(user_a, user_b, str(e))

    if r:
        try:
            cache_data = dict(result)
            cache_data["used_cache"] = False
            r.setex(cache_key, settings.CACHE_TTL_MATCH, json.dumps(cache_data, ensure_ascii=False))
        except Exception as e:
            logger.warning("write cache failed: %s", e)
    return result