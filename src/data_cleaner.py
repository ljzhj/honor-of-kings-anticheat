"""数据清洗模块：加载、清洗、特征工程"""

import pandas as pd
import numpy as np
from src.utils import ensure_dir


def load_data(filepath):
    """加载CSV数据文件"""
    df = pd.read_csv(filepath, encoding="utf-8-sig")
    print(f"[数据加载] 从 {filepath} 加载了 {len(df)} 条记录")
    return df


def clean_data(df):
    """清洗数据：去重、处理缺失值、类型转换、特征工程"""
    df = df.copy()

    # 1. 去除重复行
    before = len(df)
    df = df.drop_duplicates()
    after = len(df)
    if before > after:
        print(f"[数据清洗] 去除了 {before - after} 条重复记录")

    # 2. 处理缺失值
    numeric_cols = ["kills", "deaths", "assists", "vision_score",
                    "damage_dealt", "damage_taken", "gold_earned",
                    "kills_outside_vision", "pre_juking_count",
                    "perfect_ward_placement", "reaction_time_avg"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    string_cols = ["match_id", "player_id", "player_name", "hero_used",
                   "team", "result"]
    for col in string_cols:
        if col in df.columns:
            df[col] = df[col].fillna("未知")

    # 3. 特征工程：计算衍生指标
    # 视野外击杀比例
    df["vision_kill_ratio"] = np.where(
        df["kills"] > 0,
        df["kills_outside_vision"] / df["kills"],
        0.0
    )

    # 预判躲避比例
    df["pre_juking_ratio"] = np.where(
        df["deaths"] > 0,
        df["pre_juking_count"] / df["deaths"],
        0.0
    )

    # 综合可疑分数（加权组合）
    df["suspicion_score"] = (
        df["vision_kill_ratio"] * 0.4 +
        df["pre_juking_ratio"] * 0.3 +
        np.where(df["reaction_time_avg"] < 150, 0.3, 0.0)  # 反应时间极快加分
    ).clip(0, 1)

    print(f"[数据清洗] 完成特征工程，当前字段数: {len(df.columns)}")
    return df


def save_cleaned_data(df, filepath="data/processed/cleaned_data.csv"):
    """保存清洗后的数据"""
    ensure_dir("data/processed")
    df.to_csv(filepath, index=False, encoding="utf-8-sig")
    print(f"[数据保存] 清洗后数据已保存至: {filepath}")