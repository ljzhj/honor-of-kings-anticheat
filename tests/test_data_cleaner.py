"""数据清洗模块测试"""
import pandas as pd
from src.data_cleaner import clean_data


def test_clean_data_adds_features():
    df = pd.DataFrame({
        "match_id": ["m1", "m1", "m2"],
        "player_id": ["p1", "p1", "p2"],
        "player_name": ["a", "a", "b"],
        "hero_used": ["韩信", "韩信", "李白"],
        "team": ["红方", "红方", "蓝方"],
        "result": ["胜利", "胜利", "失败"],
        "kills": [5, 5, 0],
        "deaths": [3, 3, 8],
        "assists": [4, 4, 2],
        "vision_score": [20, 20, 15],
        "damage_dealt": [30000, 30000, 25000],
        "damage_taken": [20000, 20000, 22000],
        "gold_earned": [12000, 12000, 10000],
        "kills_outside_vision": [3, 3, 0],
        "pre_juking_count": [2, 2, 0],
        "perfect_ward_placement": [5, 5, 2],
        "reaction_time_avg": [120, 120, 320],
        "label": [0, 0, 1],
    })

    cleaned = clean_data(df)
    assert len(cleaned) == 2
    for col in ["vision_kill_ratio", "pre_juking_ratio", "suspicion_score"]:
        assert col in cleaned.columns
    assert cleaned["vision_kill_ratio"].between(0, 1).all()
