"""LLM-based hero pick recommendation analyzer."""

import json

from langchain_core.language_models.chat_models import BaseChatModel

from config import (
    ANTHROPIC_API_KEY,
    ANTHROPIC_BASE_URL,
    ANTHROPIC_MAX_TOKENS,
    ANTHROPIC_MODEL,
    ANTHROPIC_TEMPERATURE,
    ANTHROPIC_TIMEOUT,
    LLM_API_KEY,
    LLM_BASE_URL,
    LLM_MAX_TOKENS,
    LLM_MODEL,
    LLM_PROVIDER,
    LLM_TEMPERATURE,
    LLM_TIMEOUT,
)


def create_llm() -> BaseChatModel:
    """Create LLM instance (OpenAI 兼容 或 Anthropic/Claude)，由 config.LLM_PROVIDER 控制。"""
    if LLM_PROVIDER == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            base_url=ANTHROPIC_BASE_URL,
            api_key=ANTHROPIC_API_KEY,
            model=ANTHROPIC_MODEL,
            timeout=ANTHROPIC_TIMEOUT,
            max_tokens=ANTHROPIC_MAX_TOKENS,
            max_retries=3,
            temperature=ANTHROPIC_TEMPERATURE,
        )
    # 默认：OpenAI 兼容接口
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        base_url=LLM_BASE_URL,
        api_key=LLM_API_KEY,
        model=LLM_MODEL,
        timeout=LLM_TIMEOUT,
        max_tokens=LLM_MAX_TOKENS,
        max_retries=3,
        temperature=LLM_TEMPERATURE,
    )


POS_NAMES = {
    1: "1号位",
    2: "2号位中单",
    3: "3号位劣势路",
    4: "4号位软辅",
    5: "5号位硬辅",
}


SYSTEM_PROMPT = """你是一名 Dota 2 选人分析专家。任务是根据以下数据，为「待推荐位置」推荐英雄：
- 已选英雄：部分位置已锁定英雄
- 当前版本英雄胜率、选取率、克制与配合
- 五名玩家的英雄池（每人常用英雄及胜率）

要求：
- 位置对应：1=大哥(Carry)，2=中单(Mid)，3=劣势路(Offlane)，4=软辅(Soft support)，5=硬辅(Hard support)
- **英雄必须适配该位置**：1号位只推荐适合打大哥的英雄（如 Carry 型），不要推荐痛苦女王、帕克等中单打1；3号位只推荐适合劣势路的英雄（肉/开团/抗压），不要推荐拉比克、小精灵等辅助打3；2号位推荐中单型；4/5号位推荐辅助型。参考下文英雄数据中的 roles 字段判断是否适配。
- **只对「待推荐位置」给出推荐**，已选位置不要重复推荐
- 推荐时考虑与已选英雄的配合、避免被克制、尽量选该玩家熟练英雄
- **必须用中文回复**
- **推荐英雄时一律使用中文英雄名**（与下文数据中的英雄名一致）
- 每个待推荐位置都要明确标出：**位置X - 玩家X（此处必须直接写「玩家与位置对应」里该玩家的昵称，不要写「昵称」二字；ID: xxxxx）**，再写该位置 2～3 个英雄选项及简短理由
- **每个推荐英雄的格式**：先写英雄名，接着写「历史胜率」和「最近胜率」（必须两项都写：在该玩家英雄池中则写历史胜率X%、最近N场胜率Y%，无近期则写历史胜率X%、最近胜率无数据；不在英雄池则写历史胜率无数据、最近胜率无数据），最后写推荐理由。输出时适当换行、缩进，使每个位置和每个英雄选项清晰易读。示例格式：
  - 英雄名。历史胜率：X%。最近胜率：Y%（或「无数据」）。理由：……
- 昵称和 ID 必须与下文「玩家与位置对应」完全一致，不要编造
"""


def format_payload_for_llm(payload: dict) -> str:
    """Format the data payload as readable text for the LLM."""
    parts = []
    id_to_name = {h["id"]: h["name"] for h in payload.get("hero_meta", [])}

    locked = payload.get("locked_picks", [])
    positions_to_fill = payload.get("positions_to_fill", [])

    parts.append("## 已选英雄")
    for lp in locked:
        pos = lp.get("position")
        name = lp.get("name", "?")
        pos_name = POS_NAMES.get(pos, f"{pos}号位")
        parts.append(f"  位置{pos} ({pos_name}): {name}")
        if lp.get("matchups"):
            parts.append(f"    克制关系(对面选这些较难打): {json.dumps([c['hero'] for c in lp['matchups'].get('counters', [])[:10]], ensure_ascii=False)}")
            parts.append(f"    配合较好(己方可选): {json.dumps([s['hero'] for s in lp['matchups'].get('synergies', [])[:10]], ensure_ascii=False)}")
    parts.append("")

    parts.append("## 当前版本英雄数据(按选取率前30, 胜率%)")
    meta = payload.get("hero_meta", [])
    top_meta = sorted(meta, key=lambda x: x.get("pub_pick", 0), reverse=True)[:30]
    for h in top_meta:
        parts.append(f"  {h['name']}: {h['win_rate']}% 胜率, {h['pub_pick']} 选取, roles={h.get('roles', [])}")
    parts.append("")

    parts.append("## 玩家与位置对应（推荐时请直接使用下文的「昵称」值，不要写「昵称」二字）")
    for i, p in enumerate(payload.get("players", []), 1):
        pos_name = POS_NAMES.get(i, f"{i}号位")
        nickname = p.get("name") or f"玩家{i}(ID:{p.get('account_id', '?')})"
        account_id = p.get("account_id", "?")
        parts.append(f"  位置{i} ({pos_name}): 玩家{i} - 昵称: {nickname} , Dota2 ID: {account_id}")
        for h in (p.get("heroes") or [])[:8]:
            hero_name = id_to_name.get(h.get("hero_id"), f"Hero_{h.get('hero_id')}")
            hist = f"历史 {h.get('games')}场 胜率{h.get('win_rate', 0)}%"
            rec_wr = h.get("recent_win_rate")
            rec_g = h.get("recent_games", 0)
            if rec_g and rec_wr is not None:
                recent = f"，最近{rec_g}场 胜率{rec_wr}%"
            else:
                recent = ""
            parts.append(f"    英雄池: {hero_name} {hist}{recent}")
    parts.append("")

    fill_str = "、".join(str(p) for p in positions_to_fill)
    fill_pos_names = "、".join(POS_NAMES.get(p, f"{p}号位") for p in positions_to_fill)
    parts.append(f"## 待推荐位置: {fill_str}（{fill_pos_names}）")
    return "\n".join(parts)


def analyze_and_recommend(payload: dict) -> str:
    """Call LLM to analyze data and return pick recommendations."""
    llm = create_llm()
    formatted = format_payload_for_llm(payload)
    positions_to_fill = payload.get("positions_to_fill", [])
    fill_str = "、".join(str(p) for p in positions_to_fill)

    user_msg = f"""请根据以下数据，**仅对位置 {fill_str}** 推荐英雄（已选位置无需推荐）。

{formatted}

请用中文回复，输出稍作格式化（每个位置单独一段，每个英雄选项可换行或缩进）。每个待推荐位置格式：**位置X - 玩家X（直接写上文该玩家的昵称，ID: xxxxx）**，再给出 2～3 个英雄选项。每个英雄的写法：英雄名，然后写「历史胜率」和「最近胜率」（从「玩家与位置对应」里该玩家英雄池查找：有则写历史胜率X%、最近N场胜率Y%，无近期则写历史胜率X%、最近胜率无数据，不在英雄池则写历史胜率无数据、最近胜率无数据），最后写推荐理由。推荐英雄时必须符合该位置（如1号位用大哥型、3号位用劣势路型、4/5号位用辅助型），不要推荐不适配的英雄（如痛苦女王打1、拉比克打3）。"""

    messages = [
        ("system", SYSTEM_PROMPT),
        ("human", user_msg),
    ]
    response = llm.invoke(messages)
    return response.content if hasattr(response, "content") else str(response)
