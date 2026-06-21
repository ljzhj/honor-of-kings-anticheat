"""模拟数据生成模块：生成王者荣耀对战数据（正常玩家 & 可疑玩家）"""

import random
import uuid
import pandas as pd
import numpy as np
from src.utils import ensure_dir

# 英雄池
HEROES = [
    "韩信", "貂蝉", "李白", "孙尚香", "鲁班七号",
    "花木兰", "赵云", "妲己", "甄姬", "后羿",
    "孙悟空", "吕布", "诸葛亮", "露娜", "马可波罗",
    "关羽", "张良", "王昭君", "黄忠", "百里守约"
]

# 玩家名池
NORMAL_NAMES = [
    "王者小明", "荣耀战士", "峡谷猎手", "团战先锋", "逆风翻盘",
    "稳扎稳打", "默默上分", "佛系玩家", "快乐游戏", "每日首胜",
    "青铜逆袭", "辅助之光", "射手信仰", "打野节奏", "中路法王",
    "上单霸主", "赛季冲分", "排位日常", "五排快乐", "单排勇士"
]

SUSPICIOUS_NAMES = [
    "全图透视", "预判大师", "视野之神", "完美躲避", "精准打击",
    "无所不知", "千里眼", "未卜先知", "走位鬼才", "反应之王"
]


def _random_match_id():
    """生成随机对战ID"""
    return f"match_{uuid.uuid4().hex[:12]}"


def _generate_single_match(player_id, player_name, hero, match_idx, is_suspicious):
    """生成单场对战数据"""
    team = random.choice(["红方", "蓝方"])
    result = random.choice(["胜利", "失败"])

    if is_suspicious:
        # 可疑玩家：击杀高，视野外击杀比例高，预判躲避多，反应时间极短
        kills = random.randint(8, 20)
        deaths = random.randint(0, 4)
        assists = random.randint(2, 8)
        vision_score = random.randint(15, 40)
        kills_outside_vision = int(kills * random.uniform(0.7, 0.95))
        pre_juking_count = random.randint(5, 15)
        perfect_ward_placement = random.randint(8, 20)
        reaction_time_avg = round(random.uniform(80, 150), 1)  # 毫秒，极快
    else:
        # 正常玩家：各项指标在合理范围
        kills = random.randint(2, 12)
        deaths = random.randint(2, 10)
        assists = random.randint(1, 12)
        vision_score = random.randint(10, 50)
        kills_outside_vision = int(kills * random.uniform(0.1, 0.4))
        pre_juking_count = random.randint(0, 3)
        perfect_ward_placement = random.randint(2, 10)
        reaction_time_avg = round(random.uniform(200, 400), 1)  # 毫秒，正常

    damage_dealt = random.randint(15000, 80000)
    damage_taken = random.randint(10000, 50000)
    gold_earned = random.randint(8000, 20000)

    return {
        "match_id": _random_match_id(),
        "player_id": player_id,
        "player_name": player_name,
        "hero_used": hero,
        "team": team,
        "result": result,
        "kills": kills,
        "deaths": deaths,
        "assists": assists,
        "vision_score": vision_score,
        "damage_dealt": damage_dealt,
        "damage_taken": damage_taken,
        "gold_earned": gold_earned,
        "kills_outside_vision": kills_outside_vision,
        "pre_juking_count": pre_juking_count,
        "perfect_ward_placement": perfect_ward_placement,
        "reaction_time_avg": reaction_time_avg,
    }


def generate_normal_player_data(n_matches=50, player_count=5):
    """生成正常玩家的对战数据"""
    records = []
    for i in range(player_count):
        player_id = f"normal_{i:03d}"
        player_name = random.choice(NORMAL_NAMES)
        for j in range(n_matches // player_count):
            hero = random.choice(HEROES)
            records.append(_generate_single_match(
                player_id, player_name, hero, j, is_suspicious=False
            ))
    return pd.DataFrame(records)


def generate_suspicious_player_data(n_matches=50, player_count=3):
    """生成可疑玩家的对战数据"""
    records = []
    for i in range(player_count):
        player_id = f"suspicious_{i:03d}"
        player_name = random.choice(SUSPICIOUS_NAMES)
        for j in range(n_matches // player_count):
            hero = random.choice(HEROES)
            records.append(_generate_single_match(
                player_id, player_name, hero, j, is_suspicious=True
            ))
    return pd.DataFrame(records)


def generate_dataset(n_normal=100, n_suspicious=20, save_path="data/raw/match_data.csv"):
    """生成完整数据集并保存"""
    normal_df = generate_normal_player_data(n_matches=n_normal, player_count=8)
    normal_df["label"] = 0  # 0 = 正常

    suspicious_df = generate_suspicious_player_data(n_matches=n_suspicious, player_count=4)
    suspicious_df["label"] = 1  # 1 = 可疑

    df = pd.concat([normal_df, suspicious_df], ignore_index=True)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)  # 打乱顺序

    ensure_dir("data/raw")
    df.to_csv(save_path, index=False, encoding="utf-8-sig")
    print(f"[数据生成] 共生成 {len(df)} 条对战记录")
    print(f"  - 正常玩家记录: {len(normal_df)} 条")
    print(f"  - 可疑玩家记录: {len(suspicious_df)} 条")
    print(f"  - 已保存至: {save_path}")
    return df


if __name__ == "__main__":
    generate_dataset()