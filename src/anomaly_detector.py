"""异常检测模块：基于统计方法检测透视外挂嫌疑"""

import pandas as pd
import numpy as np


def detect_anomalies(df, config):
    """检测异常玩家，标记可疑记录"""
    df = df.copy()
    thresholds = config["detection"]

    vk_thresh = thresholds["vision_kill_ratio"]
    pj_thresh = thresholds["pre_juking_ratio"]
    ss_thresh = thresholds["suspicion_score"]

    # 标记各项是否超标
    df["flag_vision_kill"] = df["vision_kill_ratio"] >= vk_thresh
    df["flag_pre_juking"] = df["pre_juking_ratio"] >= pj_thresh
    df["flag_suspicion"] = df["suspicion_score"] >= ss_thresh

    # 计算触发的异常标志数量
    df["flag_count"] = (
        df["flag_vision_kill"].astype(int) +
        df["flag_pre_juking"].astype(int) +
        df["flag_suspicion"].astype(int)
    )

    # 2项及以上触发 → 高度可疑
    df["is_suspicious"] = df["flag_count"] >= 2

    # 置信度
    df["confidence"] = "正常"
    df.loc[df["flag_count"] == 1, "confidence"] = "低可疑"
    df.loc[df["flag_count"] == 2, "confidence"] = "中可疑"
    df.loc[df["flag_count"] >= 3, "confidence"] = "高度可疑"

    suspicious_count = df["is_suspicious"].sum()
    print(f"[异常检测] 共检测 {len(df)} 条记录，发现 {suspicious_count} 条可疑记录")
    return df


def get_suspicious_players(df):
    """筛选可疑玩家，按玩家聚合统计"""
    suspicious_df = df[df["is_suspicious"]].copy()
    if suspicious_df.empty:
        print("[异常检测] 未发现可疑玩家")
        return pd.DataFrame()

    # 按玩家聚合
    player_stats = suspicious_df.groupby(["player_id", "player_name"]).agg(
        match_count=("match_id", "count"),
        avg_vision_kill_ratio=("vision_kill_ratio", "mean"),
        avg_pre_juking_ratio=("pre_juking_ratio", "mean"),
        avg_suspicion_score=("suspicion_score", "mean"),
        avg_reaction_time=("reaction_time_avg", "mean"),
        total_kills=("kills", "sum"),
        total_kills_outside_vision=("kills_outside_vision", "sum"),
    ).reset_index()

    player_stats = player_stats.sort_values("avg_suspicion_score", ascending=False)
    print(f"[异常检测] 共发现 {len(player_stats)} 名可疑玩家")
    return player_stats


def generate_detection_report(df):
    """生成检测报告"""
    total_records = len(df)
    total_players = df["player_id"].nunique()
    suspicious_records = df["is_suspicious"].sum()
    suspicious_players = df[df["is_suspicious"]]["player_id"].nunique()

    # 各置信度统计
    confidence_dist = df["confidence"].value_counts().to_dict()

    # 按英雄统计可疑记录
    hero_suspicious = df[df["is_suspicious"]].groupby("hero_used").size()
    hero_suspicious = hero_suspicious.sort_values(ascending=False).head(5).to_dict()

    # Top可疑玩家
    top_players = get_suspicious_players(df).head(5)

    report = {
        "总记录数": total_records,
        "总玩家数": total_players,
        "可疑记录数": int(suspicious_records),
        "可疑玩家数": int(suspicious_players),
        "可疑比例": f"{suspicious_records / total_records * 100:.1f}%",
        "置信度分布": confidence_dist,
        "可疑英雄TOP5": hero_suspicious,
        "TOP可疑玩家": top_players.to_dict("records") if not top_players.empty else [],
    }

    print("\n" + "=" * 50)
    print("         检 测 报 告")
    print("=" * 50)
    print(f"  总记录数:     {report['总记录数']}")
    print(f"  总玩家数:     {report['总玩家数']}")
    print(f"  可疑记录数:   {report['可疑记录数']}")
    print(f"  可疑玩家数:   {report['可疑玩家数']}")
    print(f"  可疑比例:     {report['可疑比例']}")
    print(f"  置信度分布:   {report['置信度分布']}")
    print("=" * 50)

    return report