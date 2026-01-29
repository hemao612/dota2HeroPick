# Dota 2 Hero Pick Recommendation System

基于 OpenDota API 和 LLM 的 Dota 2 英雄选人推荐系统。

## 功能

1. **查询最新版本英雄数据**：从 OpenDota 获取各英雄胜率、选取率、配合与克制关系
2. **查询玩家英雄历史**：输入 5 个玩家的 Dota 2 账号 ID（如 126326662），获取他们的英雄池数据
3. **数据整合分析**：将版本数据和玩家数据合并，交给 LLM 分析
4. **推荐选人**：可先确定 1～5 个位置的英雄，再推荐其余位置（如只确定 1 号位则推荐 2～5 号位；确定 1、2 号位则推荐 3～5 号位）

## 安装

```bash
# 激活 venv
.\venv\Scripts\Activate.ps1

# 安装依赖
pip install -r requirements.txt
```

## 使用

### 方式一：JSON 文件（推荐，可任意指定已选位置）

只定 1 号位和 3 号位、推荐 2/4/5 号位等任意组合都支持。

```bash
python main.py input.json
# 或
python main.py --input draft.json
```

**JSON 格式**（见 `input.example.json`）：

```json
{
  "locked_picks": {
    "1": "飞机",
    "3": "玛尔斯"
  },
  "player_ids": [126326662, 23456789, 34567890, 45678901, 56789012]
}
```

- `locked_picks`：已选位置 → 英雄名（键为字符串 "1"～"5"），可只写部分位置，如只写 `"1"` 和 `"3"` 表示只定 1 号位和 3 号位，推荐 2、4、5 号位。
- `player_ids`：5 个玩家的 Dota 2 ID，顺序对应位置 1～5。

### 方式二：命令行（按位置 1→2→3→4→5 顺序写已选）

```bash
python main.py [已选英雄1] [已选英雄2] ... [已选英雄5] <玩家1ID> <玩家2ID> <玩家3ID> <玩家4ID> <玩家5ID>
```

- **前 1～5 个参数**：已选英雄，按位置 1→2→3→4→5 顺序（写几个就锁定几个位置）
- **后 5 个参数**：5 个玩家的 Dota 2 ID（固定 5 个数字）

### 示例

```bash
# JSON：只定 1 号位和 3 号位，推荐 2、4、5 号位
python main.py input.example.json

# 命令行：只确定 1 号位，推荐 2～5 号位
python main.py 飞机 126326662 23456789 34567890 45678901 56789012

# 命令行：确定 1、2 号位，推荐 3～5 号位
python main.py 飞机 帕克 126326662 23456789 34567890 45678901 56789012

# verbose 模式
python main.py input.json -v
```

### 英雄名支持

- 中文：飞机、剑圣、敌法、火女、冰女、屠夫、卡尔 等
- 英文：Gyrocopter、Juggernaut、Anti-Mage 等
- 英雄 ID：72（飞机）

### Dota 2 账号 ID

使用游戏内或资料页显示的 **Dota 2 ID**（数字，如 `126326662`），不是 Steam 64 位 ID。可在 [OpenDota](https://www.opendota.com/) 搜索玩家名，进入个人页后 URL 中的数字即为 Dota 2 ID。

## 配置

通过环境变量覆盖 LLM 配置（可选）：

- `LLM_BASE_URL` - API 地址
- `LLM_API_KEY` - API Key
- `LLM_MODEL` - 模型名称
- `LLM_TEMPERATURE` - 温度

## 项目结构

```
Dota2HeroPick/
├── main.py          # 入口
├── opendota.py      # OpenDota API 客户端
├── data_service.py  # 数据获取与整合
├── analyzer.py      # LLM 分析
├── hero_names.py    # 英雄名映射（含中文）
├── config.py        # 配置
└── requirements.txt
```
