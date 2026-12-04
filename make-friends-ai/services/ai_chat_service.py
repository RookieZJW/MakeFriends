import json
import logging
from typing import Optional

from services.db_service import query_one, query_all, execute
from services.llm_service import llm

logger = logging.getLogger("mf-ai")

GENDER_TO_INT = {"female": 0, "male": 1, "neutral": 2}
INT_TO_GENDER = {0: "female", 1: "male", 2: "neutral"}
GENDER_LABEL = {0: "女", 1: "男", 2: "中性"}


def _normalize_gender(gender) -> int:
    if isinstance(gender, int):
        return gender
    if isinstance(gender, str):
        return GENDER_TO_INT.get(gender, 2)
    return 2


def _gender_label(gender_int: int) -> str:
    return GENDER_LABEL.get(gender_int, "中性")


def _build_system_prompt(character: dict) -> str:
    parts = [f"你是一个名叫 {character['name']} 的 AI 角色。"]
    g = _normalize_gender(character.get("gender", 2))
    parts.append(f"性别设定为{_gender_label(g)}。")
    parts.append(f"说话语气{character.get('tone', '温柔')}。")
    parts.append(f"性格{character.get('personality', '温柔善良')}。")
    if character.get("description"):
        parts.append(f"角色背景：{character['description']}")
    parts.append("请始终以该角色的身份与用户对话，保持人设一致性。回复要自然、简洁、有情感。")
    return "\n".join(parts)


def get_character(user_id: int) -> Optional[dict]:
    row = query_one(
        "SELECT id, user_id, name, gender, tone, personality, avatar, description, system_prompt, created_at, updated_at FROM ai_characters WHERE user_id = %s",
        (user_id,)
    )
    if row:
        row["gender"] = INT_TO_GENDER.get(row["gender"], "neutral")
        return row
    return None


def upsert_character(user_id: int, data: dict) -> dict:
    gender_int = _normalize_gender(data.get("gender", 2))
    
    system_prompt = data.get("system_prompt")
    if not system_prompt:
        temp_char = {
            "name": data.get("name", "AI伙伴"),
            "gender": gender_int,
            "tone": data.get("tone", "温柔"),
            "personality": data.get("personality", "温柔善良"),
            "description": data.get("description", ""),
        }
        system_prompt = _build_system_prompt(temp_char)
    data["system_prompt"] = system_prompt

    existing = query_one("SELECT id FROM ai_characters WHERE user_id = %s", (user_id,))
    
    if existing:
        execute(
            """UPDATE ai_characters SET name=%s, gender=%s, tone=%s, personality=%s, avatar=%s, description=%s, system_prompt=%s WHERE user_id=%s""",
            (data["name"], gender_int, data.get("tone", "温柔"),
             data.get("personality", "温柔善良"), data.get("avatar"),
             data.get("description"), system_prompt, user_id)
        )
    else:
        execute(
            """INSERT INTO ai_characters (user_id, name, gender, tone, personality, avatar, description, system_prompt)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (user_id, data["name"], gender_int, data.get("tone", "温柔"),
             data.get("personality", "温柔善良"), data.get("avatar"),
             data.get("description"), system_prompt)
        )
    
    return get_character(user_id)


def get_chat_messages(user_id: int, character_id: int, cursor: int = 0, limit: int = 20) -> dict:
    total = query_one(
        "SELECT COUNT(*) as cnt FROM ai_chat_messages WHERE user_id=%s AND character_id=%s",
        (user_id, character_id)
    )["cnt"]
    
    if cursor == 0:
        offset = max(0, total - limit)
    else:
        offset = max(0, cursor - limit)
    
    messages = query_all(
        """SELECT id, role, content, created_at FROM ai_chat_messages
           WHERE user_id=%s AND character_id=%s
           ORDER BY id ASC LIMIT %s OFFSET %s""",
        (user_id, character_id, limit, offset)
    )
    
    for m in messages:
        if hasattr(m["created_at"], "strftime"):
            m["created_at"] = m["created_at"].strftime("%Y-%m-%d %H:%M:%S")
    
    return {
        "messages": messages,
        "total": total,
        "has_more": offset > 0,
        "next_cursor": offset,
    }


def send_message(user_id: int, content: str) -> dict:
    character = get_character(user_id)
    if not character:
        character = upsert_character(user_id, {
            "name": "AI 小助手",
            "gender": "female",
            "tone": "温柔",
            "personality": "活泼开朗",
            "avatar": "🌸",
            "description": "你好呀，我是一个活泼开朗的 AI 小伙伴，喜欢和你聊天～"
        })
    
    character_id = character["id"]
    
    user_msg_id = execute(
        "INSERT INTO ai_chat_messages (user_id, character_id, role, content) VALUES (%s, %s, 'user', %s)",
        (user_id, character_id, content)
    )
    
    history = query_all(
        """SELECT role, content FROM ai_chat_messages
           WHERE user_id=%s AND character_id=%s AND id <= %s
           ORDER BY id DESC LIMIT 30""",
        (user_id, character_id, user_msg_id)
    )
    history.reverse()
    
    system_prompt = character.get("system_prompt") or _build_system_prompt(character)
    
    messages = [{"role": "system", "content": system_prompt}]
    for h in history:
        messages.append({"role": h["role"], "content": h["content"]})
    
    try:
        reply_text = _call_llm_multi_turn(messages)
    except Exception as e:
        logger.exception("AI chat LLM call failed")
        reply_text = "抱歉，我现在有点忙，请稍后再试～"
    
    ai_msg_id = execute(
        "INSERT INTO ai_chat_messages (user_id, character_id, role, content) VALUES (%s, %s, 'assistant', %s)",
        (user_id, character_id, reply_text)
    )
    
    return {
        "user_message": {"id": user_msg_id, "role": "user", "content": content},
        "ai_message": {"id": ai_msg_id, "role": "assistant", "content": reply_text},
    }


def _call_llm_multi_turn(messages: list) -> str:
    resp = llm._session.post(
        f"{llm._base_url}/chat/completions",
        headers={
            "Authorization": f"Bearer {llm._api_key}",
            "Content-Type": "application/json",
            "User-Agent": "MakeFriends-AI-Chat/1.0",
        },
        json={
            "model": llm._model,
            "messages": messages,
            "temperature": 0.85,
            "max_tokens": 2000,
        },
        timeout=llm._timeout,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"LLM HTTP {resp.status_code}: {resp.text[:500]}")
    data = resp.json()
    return data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()


def _stream_llm(messages: list):
    """流式调用 DeepSeek，逐段产出文本增量。"""
    resp = llm._session.post(
        f"{llm._base_url}/chat/completions",
        headers={
            "Authorization": f"Bearer {llm._api_key}",
            "Content-Type": "application/json",
            "User-Agent": "MakeFriends-AI-Chat/1.0",
        },
        json={
            "model": llm._model,
            "messages": messages,
            "temperature": 0.85,
            "max_tokens": 2000,
            "stream": True,
        },
        timeout=llm._timeout,
        stream=True,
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
            text = (choices[0].get("delta") or {}).get("content")
            if text:
                yield text
    finally:
        resp.close()


def _sse(obj: dict) -> str:
    return f"data: {json.dumps(obj, ensure_ascii=False)}\n\n"


def stream_send_message(user_id: int, content: str):
    """流式对话：先落用户消息，再逐字推送回复，最后落库并返回消息 id。"""
    character = get_character(user_id)
    if not character:
        character = upsert_character(user_id, {
            "name": "AI 小助手",
            "gender": "female",
            "tone": "温柔",
            "personality": "活泼开朗",
            "avatar": "🌸",
            "description": "你好呀，我是一个活泼开朗的 AI 小伙伴，喜欢和你聊天～"
        })

    character_id = character["id"]
    user_msg_id = execute(
        "INSERT INTO ai_chat_messages (user_id, character_id, role, content) VALUES (%s, %s, 'user', %s)",
        (user_id, character_id, content)
    )
    history = query_all(
        """SELECT role, content FROM ai_chat_messages
           WHERE user_id=%s AND character_id=%s AND id <= %s
           ORDER BY id DESC LIMIT 30""",
        (user_id, character_id, user_msg_id)
    )
    history.reverse()

    system_prompt = character.get("system_prompt") or _build_system_prompt(character)
    messages = [{"role": "system", "content": system_prompt}]
    for h in history:
        messages.append({"role": h["role"], "content": h["content"]})

    yield _sse({
        "type": "user",
        "message": {"id": user_msg_id, "role": "user", "content": content},
    })

    parts = []
    try:
        for delta in _stream_llm(messages):
            parts.append(delta)
            yield _sse({"type": "delta", "content": delta})
        reply_text = "".join(parts).strip()
    except Exception:
        logger.exception("AI chat stream failed")
        reply_text = "".join(parts).strip()

    if not reply_text:
        reply_text = "抱歉，我现在有点忙，请稍后再试～"
        yield _sse({"type": "delta", "content": reply_text})

    ai_msg_id = execute(
        "INSERT INTO ai_chat_messages (user_id, character_id, role, content) VALUES (%s, %s, 'assistant', %s)",
        (user_id, character_id, reply_text)
    )

    yield _sse({
        "type": "done",
        "ai_message": {"id": ai_msg_id, "role": "assistant", "content": reply_text},
    })
