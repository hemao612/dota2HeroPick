"""Data aggregation: hero meta + player heroes for LLM analysis."""

import time
from typing import Any

from opendota import (
    get_hero_matchups,
    get_hero_stats,
    get_heroes,
    get_player_heroes,
    get_player_profile,
    refresh_player,
)
from hero_names import get_hero_chinese_name, get_hero_id_from_localized, resolve_hero_input


def fetch_hero_meta() -> dict:
    """Fetch latest hero meta: win rates, pick rates, roles."""
    hero_stats = get_hero_stats()
    heroes = get_heroes()
    id_to_hero = {h["id"]: h for h in heroes}

    meta = []
    for s in hero_stats:
        hid = s.get("id") or s.get("hero_id")
        h = id_to_hero.get(hid, {})
        pub_pick = s.get("pub_pick", 0) or 0
        pub_win = s.get("pub_win", 0) or 0
        win_rate = (pub_win / pub_pick * 100) if pub_pick else 0
        meta.append({
            "id": hid,
            "name": s.get("localized_name") or h.get("localized_name", "?"),
            "roles": s.get("roles", []) or h.get("roles", []),
            "pub_pick": pub_pick,
            "pub_win": pub_win,
            "win_rate": round(win_rate, 1),
            "pro_pick": s.get("pro_pick", 0),
            "pro_win": s.get("pro_win", 0),
        })

    return {"heroes": meta, "hero_list": heroes}


def fetch_hero_matchups(hero_id: int, top_n: int = 15) -> dict:
    """Fetch counters (bad matchups) and synergies (good matchups) for a hero."""
    matchups = get_hero_matchups(hero_id)
    heroes = get_heroes()
    id_to_name = {h["id"]: h["localized_name"] for h in heroes}

    # Sort by games_played desc, then by win rate
    sorted_mu = sorted(
        matchups,
        key=lambda x: (x.get("games_played", 0), x.get("wins", 0) / max(x.get("games_played", 1), 1)),
        reverse=True,
    )[: top_n * 2]

    counters = []  # Low win rate = countered
    synergies = []  # High win rate = synergizes (when on same team, from matchup perspective it's vs)
    for m in sorted_mu:
        g = m.get("games_played", 0)
        if g < 50:
            continue
        w = m.get("wins", 0)
        wr = w / g * 100
        en_name = id_to_name.get(m["hero_id"], f"Hero_{m['hero_id']}")
        name = get_hero_chinese_name(m["hero_id"], en_name)
        entry = {"hero": name, "games": g, "wins": w, "win_rate": round(wr, 1)}
        if wr < 45:
            counters.append(entry)
        elif wr > 55:
            synergies.append(entry)

    return {
        "counters": counters[:top_n],
        "synergies": synergies[:top_n],
    }


def _get_player_display_name(account_id: int, position: int) -> str:
    """Get player nickname from OpenDota: profile -> top-level -> aliases -> refresh retry -> 玩家X(ID)."""
    def _str_name(val: Any) -> str | None:
        if val is None:
            return None
        if isinstance(val, str) and val.strip():
            return val.strip()
        return None

    def _name_from_data(data: dict | None) -> str | None:
        if not data or not isinstance(data, dict):
            return None
        # 1) 先查 profile（OpenDota 返回 data.profile.personaname）
        prof = data.get("profile")
        if isinstance(prof, dict):
            for key in ("personaname", "name"):
                name = _str_name(prof.get(key))
                if name:
                    return name
        # 2) 顶层有时也有 personaname/name
        for key in ("personaname", "name"):
            name = _str_name(data.get(key))
            if name:
                return name
        # 3) aliases（历史昵称），取最近一条优先（按 name_since 降序或取最后一条）
        aliases = data.get("aliases") or []
        if isinstance(aliases, list) and len(aliases) > 0:
            # 优先最后一条（通常更近）
            for a in (aliases[-1], aliases[0]):
                if isinstance(a, dict):
                    name = _str_name(a.get("personaname") or a.get("name"))
                    if name:
                        return name
        return None

    data = get_player_profile(account_id)
    name = _name_from_data(data)
    if name:
        return name
    # 无昵称时触发一次刷新再试（OpenDota 从 Steam 拉资料）
    refresh_player(account_id)
    time.sleep(2)
    data = get_player_profile(account_id)
    name = _name_from_data(data)
    if name:
        return name
    return f"玩家{position}(ID:{account_id})"


# 近期统计的天数（最近胜率）
RECENT_DAYS = 90


def fetch_player_data(account_ids: list[int]) -> list[dict]:
    """Fetch hero history for each player (overall + recent win rates)."""
    players = []
    for i, aid in enumerate(account_ids, 1):
        heroes_all = get_player_heroes(aid)
        heroes_recent = get_player_heroes(aid, date=RECENT_DAYS)
        name = _get_player_display_name(aid, i)
        # 近期按 hero_id 索引
        recent_by_id = {
            h["hero_id"]: h for h in (heroes_recent or []) if h.get("hero_id") is not None
        }
        # Top heroes by total games, with historical + recent win rate
        top = sorted(heroes_all, key=lambda x: x.get("games", 0), reverse=True)[:20]
        player_heroes = []
        for h in top:
            g = h.get("games", 0)
            w = h.get("win", 0)
            hid = h["hero_id"]
            hist_wr = round(w / g * 100, 1) if g else 0
            rec = recent_by_id.get(hid)
            recent_games = rec.get("games", 0) if rec else 0
            recent_wins = rec.get("win", 0) if rec else 0
            recent_wr = (
                round(recent_wins / recent_games * 100, 1) if recent_games else None
            )
            player_heroes.append({
                "hero_id": hid,
                "games": g,
                "wins": w,
                "win_rate": hist_wr,
                "recent_games": recent_games,
                "recent_wins": recent_wins,
                "recent_win_rate": recent_wr,
            })
        players.append({
            "account_id": aid,
            "name": name,
            "heroes": player_heroes,
        })
    return players


def build_analysis_payload(
    locked_picks: dict[int, str | int],
    player_ids: list[int],
) -> dict:
    """
    Build complete data payload for LLM analysis.

    locked_picks: {position: hero_name_or_id}, e.g. {1: "飞机", 2: "帕克"}
    player_ids: 5 Dota 2 account IDs for the 5 players (position 1-5).
    """
    heroes_list = get_heroes()
    if not locked_picks:
        raise ValueError("至少需要确定 1 个位置的英雄")

    # Resolve each locked pick to hero_id
    locked_list = []  # [(position, hero_id), ...]
    for pos in sorted(locked_picks.keys()):
        hero_arg = locked_picks[pos]
        hid = resolve_hero_input(hero_arg)
        if hid is None:
            hid = get_hero_id_from_localized(heroes_list, str(hero_arg))
        if hid is None:
            raise ValueError(f"未知英雄: {hero_arg}")
        locked_list.append((pos, hid))

    meta = fetch_hero_meta()
    players = fetch_player_data(player_ids)

    # 全部英雄名改为中文
    for h in meta["heroes"]:
        h["name"] = get_hero_chinese_name(h["id"], h["name"])

    # 已选英雄列表（中文名），第一个用于获取克制/配合数据
    locked_picks_info = []
    primary_hero_id = None
    primary_matchups = None
    for pos, hid in locked_list:
        chinese_name = get_hero_chinese_name(hid, next((x["name"] for x in meta["heroes"] if x["id"] == hid), f"英雄{hid}"))
        locked_picks_info.append({
            "position": pos,
            "hero_id": hid,
            "name": chinese_name,
        })
        if primary_hero_id is None:
            primary_hero_id = hid
            primary_matchups = fetch_hero_matchups(hid)

    # 第一个已选英雄附带克制/配合（供 LLM 参考）
    if locked_picks_info and primary_matchups is not None:
        locked_picks_info[0]["matchups"] = primary_matchups

    positions_to_fill = [p for p in [1, 2, 3, 4, 5] if p not in locked_picks]

    return {
        "locked_picks": locked_picks_info,
        "hero_meta": meta["heroes"],
        "players": players,
        "positions_to_fill": positions_to_fill,
    }
