"""Hero ID to name mapping, including common Chinese names."""

# Hero ID -> 中文名（推荐结果中显示用）
HERO_ID_TO_CHINESE: dict[int, str] = {
    1: "敌法师",
    2: "斧王",
    3: "祸乱之源",
    4: "血魔",
    5: "水晶室女",
    6: "卓尔游侠",
    7: "撼地者",
    8: "主宰",
    9: "米拉娜",
    10: "变体精灵",
    11: "影魔",
    12: "幻影长矛手",
    13: "帕克",
    14: "帕吉",
    15: "剃刀",
    16: "沙王",
    17: "风暴之灵",
    18: "斯温",
    19: "小小",
    20: "复仇之魂",
    21: "风行者",
    22: "宙斯",
    23: "昆卡",
    25: "莉娜",
    26: "莱恩",
    27: "暗影萨满",
    28: "斯拉达",
    29: "潮汐猎人",
    30: "巫医",
    31: "巫妖",
    32: "力丸",
    33: "谜团",
    34: "修补匠",
    35: "狙击手",
    36: "瘟疫法师",
    37: "术士",
    38: "兽王",
    39: "痛苦女王",
    40: "剧毒术士",
    41: "虚空假面",
    42: "冥魂大帝",
    43: "死亡先知",
    44: "幻影刺客",
    45: "帕格纳",
    46: "圣堂刺客",
    47: "冥界亚龙",
    48: "露娜",
    49: "龙骑士",
    50: "戴泽",
    51: "发条技师",
    52: "拉席克",
    53: "先知",
    54: "噬魂鬼",
    55: "黑暗贤者",
    56: "克林克兹",
    57: "全能骑士",
    58: "魅惑魔女",
    59: "哈斯卡",
    60: "暗夜魔王",
    61: "育母蜘蛛",
    62: "赏金猎人",
    63: "编织者",
    64: "杰奇洛",
    65: "蝙蝠骑士",
    66: "陈",
    67: "幽鬼",
    68: "远古冰魄",
    69: "末日使者",
    70: "熊战士",
    71: "裂魂人",
    72: "矮人直升机",
    73: "炼金术士",
    74: "祈求者",
    75: "沉默术士",
    76: "殁境神蚀者",
    77: "狼人",
    78: "酒仙",
    79: "暗影恶魔",
    80: "德鲁伊",
    81: "混沌骑士",
    82: "米波",
    83: "树精卫士",
    84: "食人魔魔法师",
    85: "不朽尸王",
    86: "拉比克",
    87: "干扰者",
    88: "司夜刺客",
    89: "娜迦海妖",
    90: "光之守卫",
    91: "艾欧",
    92: "维萨吉",
    93: "斯拉克",
    94: "美杜莎",
    95: "巨魔战将",
    96: "半人马战行者",
    97: "马格纳斯",
    98: "伐木机",
    99: "钢背兽",
    100: "巨牙海民",
    101: "天怒法师",
    102: "亚巴顿",
    103: "上古巨神",
    104: "军团指挥官",
    105: "工程师",
    106: "灰烬之灵",
    107: "大地之灵",
    108: "孽主",
    109: "恐怖利刃",
    110: "凤凰",
    111: "神谕者",
    112: "寒冬飞龙",
    113: "天穹守望者",
    114: "齐天大圣",
    119: "邪影芳灵",
    120: "石鳞剑士",
    121: "天涯墨客",
    123: "森海飞霞",
    126: "虚无之灵",
    128: "电炎绝手",
    129: "玛尔斯",
    131: "马戏大师",
    135: "破晓辰星",
    136: "玛西",
    137: "兽",
    138: "穆尔塔",
    145: "凯兹",
    155: "拉尔戈",
}

# Common Chinese hero names (玩家常用称呼，输入时解析用)
HERO_ALIASES: dict[str, int] = {
    "飞机": 72,      # Gyrocopter
    "剑圣": 8,       # Juggernaut
    "敌法": 1,       # Anti-Mage
    "火女": 25,      # Lina
    "火枪": 35,      # Sniper
    "冰女": 5,       # Crystal Maiden
    "蓝胖": 84,      # Ogre Magi
    "斧王": 2,       # Axe
    "屠夫": 14,      # Pudge
    "卡尔": 74,      # Invoker
    "小鱼": 93,      # Slark
    "幽鬼": 67,      # Spectre
    "幻刺": 44,      # Phantom Assassin
    "虚空": 41,      # Faceless Void
    "猴子": 114,     # Monkey King
    "美杜莎": 94,    # Medusa
    "小黑": 6,       # Drow Ranger
    "白虎": 9,       # Mirana
    "风行": 21,      # Windranger
    "宙斯": 22,      # Zeus
    "帕克": 13,      # Puck
    "女王": 39,      # Queen of Pain
    "影魔": 11,      # Shadow Fiend
    "骷髅王": 42,    # Wraith King
    "潮汐": 29,      # Tidehunter
    "人马": 96,      # Centaur Warrunner
    "猛犸": 97,      # Magnus
    "大鱼": 28,      # Slardar
    "拍拍": 70,      # Ursa
    "小狗": 54,      # Lifestealer
    "大圣": 114,     # Monkey King
    "电魂": 15,      # Razor
    "毒龙": 47,      # Viper
    "火猫": 106,     # Ember Spirit
    "蓝猫": 17,      # Storm Spirit
    "紫猫": 126,     # Void Spirit
    "土猫": 107,     # Earth Spirit
    "lion": 26,      # Lion
    "莱恩": 26,      # Lion
    "巫医": 30,      # Witch Doctor
    "巫妖": 31,      # Lich
    "萨尔": 87,      # Disruptor
    "拉比克": 86,    # Rubick
    "凤凰": 110,     # Phoenix
    "天怒": 101,     # Skywrath Mage
    "陈": 66,        # Chen
    "小鹿": 58,      # Enchantress
    "谜团": 33,      # Enigma
    "术士": 37,      # Warlock
    "戴泽": 50,      # Dazzle
    "暗牧": 50,      # Dazzle
    "全能": 57,      # Omniknight
    "尸王": 85,      # Undying
    "大树": 83,      # Treant Protector
    "小y": 27,       # Shadow Shaman
    "小歪": 27,      # Shadow Shaman
    "vs": 20,        # Vengeful Spirit
    "复仇": 20,      # Vengeful Spirit
    "玛尔斯": 129,   # Mars
}


def get_hero_chinese_name(hero_id: int, fallback_english: str = "") -> str:
    """Get Chinese name for hero_id; fallback to fallback_english if not in map."""
    return HERO_ID_TO_CHINESE.get(hero_id, fallback_english or f"英雄{hero_id}")


def resolve_hero_input(name_or_id: str | int) -> int | None:
    """Resolve hero name (English/Chinese) or ID to hero_id.
    Lookup order: HERO_ALIASES -> HERO_ID_TO_CHINESE -> integer ID."""
    if isinstance(name_or_id, int):
        return name_or_id
    s = str(name_or_id).strip()
    s_lower = s.lower()
    # 1) HERO_ALIASES（玩家常用称呼）
    for alias, hid in HERO_ALIASES.items():
        if alias.lower() == s_lower or alias == name_or_id:
            return hid
    # 2) HERO_ID_TO_CHINESE（中文正式名）
    for hid, chinese_name in HERO_ID_TO_CHINESE.items():
        if chinese_name.lower() == s_lower or chinese_name == name_or_id:
            return hid
    # 3) Try as integer ID
    try:
        return int(s_lower)
    except ValueError:
        pass
    return None


def get_hero_id_from_localized(heroes_list: list[dict], name: str) -> int | None:
    """Find hero_id by localized_name from heroes list."""
    name_lower = name.strip().lower()
    for h in heroes_list:
        if h.get("localized_name", "").lower() == name_lower:
            return h.get("id")
    return None
