"""
Dota 2 Hero Pick Recommendation System

Usage:

  1) JSON 文件（可任意指定已选位置，如只定 1 号位和 3 号位）:
     python main.py input.json
     python main.py --input draft.json

  2) 命令行（按位置 1→2→3→4→5 顺序写已选英雄）:
     python main.py 飞机 126326662 23456789 34567890 45678901 56789012
     python main.py 飞机 帕克 126326662 23456789 34567890 45678901 56789012

  JSON 格式见 input.example.json
"""

import argparse
import json
import sys
from pathlib import Path

from analyzer import analyze_and_recommend
from data_service import build_analysis_payload
from hero_names import get_hero_id_from_localized, resolve_hero_input
from opendota import get_heroes


def load_input_json(path: str) -> tuple[dict[int, str], list[int]]:
    """
    Load locked_picks and player_ids from JSON file.
    Returns (locked_picks, player_ids).
    JSON format: { "locked_picks": {"1": "飞机", "3": "玛尔斯"}, "player_ids": [id1, id2, id3, id4, id5] }
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    locked_raw = data.get("locked_picks") or {}
    if not isinstance(locked_raw, dict):
        raise ValueError("JSON 中 locked_picks 必须是对象，如 {\"1\": \"飞机\", \"3\": \"玛尔斯\"}")
    locked_picks = {}
    for k, v in locked_raw.items():
        try:
            pos = int(k)
        except (TypeError, ValueError):
            raise ValueError(f"locked_picks 的键必须是位置数字 1～5，当前: {k!r}")
        if pos < 1 or pos > 5:
            raise ValueError(f"位置必须在 1～5，当前: {pos}")
        locked_picks[pos] = str(v).strip()
    if not locked_picks:
        raise ValueError("JSON 中 locked_picks 至少需要 1 个位置")
    player_ids = data.get("player_ids")
    if not player_ids or len(player_ids) != 5:
        raise ValueError("JSON 中 player_ids 必须是长度为 5 的数组")
    try:
        player_ids = [int(x) for x in player_ids]
    except (TypeError, ValueError):
        raise ValueError("player_ids 中每个元素必须是数字（Dota 2 ID）")
    return locked_picks, player_ids


def parse_locked_heroes(hero_args: list[str]) -> dict[int, str]:
    """Parse hero args into locked_picks {position: hero_name_or_id} (positions 1,2,3,... in order)."""
    heroes_list = get_heroes()
    locked = {}
    for i, arg in enumerate(hero_args, 1):
        hid = resolve_hero_input(arg)
        if hid is None:
            hid = get_hero_id_from_localized(heroes_list, arg)
        if hid is None:
            raise ValueError(f"未知英雄: {arg}")
        locked[i] = arg
    return locked


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Dota 2 英雄选人推荐（支持 JSON 或命令行）",
        epilog="JSON 示例: python main.py input.json",
    )
    parser.add_argument(
        "args",
        nargs="*",
        metavar="文件或参数",
        help="JSON 文件路径，或 已选英雄1 已选英雄2 ... 玩家1ID 玩家2ID 玩家3ID 玩家4ID 玩家5ID",
    )
    parser.add_argument(
        "--input",
        "-i",
        dest="input_file",
        metavar="FILE",
        help="从 JSON 文件读取（内容同直接传文件路径）",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="显示获取的数据摘要",
    )
    args = parser.parse_args()

    input_file = args.input_file
    raw = list(args.args) if args.args else []

    # 1) 使用 --input 指定 JSON
    if input_file:
        if raw:
            print("警告: 使用 --input 时忽略其余位置参数", file=sys.stderr)
        try:
            locked_picks, player_ids = load_input_json(input_file)
        except (FileNotFoundError, json.JSONDecodeError, ValueError) as e:
            print(f"错误: {e}", file=sys.stderr)
            sys.exit(1)
    # 2) 唯一参数且为 .json 文件
    elif len(raw) == 1 and str(raw[0]).endswith(".json"):
        path = Path(raw[0])
        if not path.is_file():
            print(f"错误: 文件不存在: {path}", file=sys.stderr)
            sys.exit(1)
        try:
            locked_picks, player_ids = load_input_json(str(path))
        except (json.JSONDecodeError, ValueError) as e:
            print(f"错误: {e}", file=sys.stderr)
            sys.exit(1)
    # 3) 命令行：前若干英雄 + 后 5 个玩家 ID
    elif len(raw) >= 6:
        try:
            player_ids = [int(raw[-5]), int(raw[-4]), int(raw[-3]), int(raw[-2]), int(raw[-1])]
        except ValueError:
            print("错误: 最后 5 个参数必须是 5 个玩家的 Dota 2 ID（数字）", file=sys.stderr)
            sys.exit(1)
        hero_args = raw[:-5]
        if len(hero_args) > 5:
            print("错误: 最多只能先确定 5 个位置的英雄", file=sys.stderr)
            sys.exit(1)
        try:
            locked_picks = parse_locked_heroes(hero_args)
        except ValueError as e:
            print(f"错误: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        print("用法:", file=sys.stderr)
        print("  python main.py input.json          # 从 JSON 读（可只定 1 号位和 3 号位等）", file=sys.stderr)
        print("  python main.py 飞机 帕克 126326662 ...  # 命令行：前若干英雄 + 5 个玩家 ID", file=sys.stderr)
        print("  python main.py -h                  # 查看帮助", file=sys.stderr)
        sys.exit(1)

    print("正在从 OpenDota 获取数据...")
    try:
        payload = build_analysis_payload(locked_picks, player_ids)
    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

    if args.verbose:
        for lp in payload.get("locked_picks", []):
            print(f"  已选 位置{lp.get('position')}: {lp.get('name')} (英雄ID={lp.get('hero_id')})")
        print("  玩家:", [f"{p.get('name')} (ID:{p.get('account_id')})" for p in payload.get("players", [])])
        print("  待推荐位置:", payload.get("positions_to_fill", []))
        print()

    print("正在用 LLM 分析...")
    try:
        result = analyze_and_recommend(payload)
    except Exception as e:
        print(f"LLM 错误: {e}", file=sys.stderr)
        sys.exit(1)

    print("\n" + "=" * 60)
    print("英雄选人推荐")
    print("=" * 60)
    print(result)
    print("=" * 60)


if __name__ == "__main__":
    main()
