"""异常检测模块测试"""
import pandas as pd
from src.anomaly_detector import detect_anomalies, get_suspicious_players, generate_detection_report


def _sample_df():
    return pd.DataFrame({
        "match_id": [f"m{i}" for i in range(6)],
        "player_id": ["normal_1"] * 3 + ["sus_1"] * 3,
        "player_name": ["小明"] * 3 + ["透视王"] * 3,
        "hero_used": ["韩信", "李白", "赵云", "貂蝉", "露娜", "妲己"],
        "kills": [5, 6, 4, 15, 18, 12],
        "deaths": [4, 5, 6, 1, 0, 2],
        "kills_outside_vision": [1, 2, 1, 13, 17, 10],
        "vision_kill_ratio": [0.2, 0.3, 0.15, 0.85, 0.92, 0.78],
        "pre_juking_ratio": [0.1, 0.0, 0.2, 0.7, 0.9, 0.6],
        "suspicion_score": [0.15, 0.2, 0.1, 0.82, 0.91, 0.75],
        "reaction_time_avg": [300, 280, 350, 100, 90, 120],
    })


def _config():
    return {
        "detection": {
            "vision_kill_ratio": 0.5,
            "pre_juking_ratio": 0.4,
            "suspicion_score": 0.6,
        }
    }


def test_detect_anomalies_marks_suspicious():
    df = detect_anomalies(_sample_df(), _config())
    assert bool(df.loc[0, "is_suspicious"]) is False
    assert bool(df.loc[3, "is_suspicious"]) is True


def test_get_suspicious_players_returns_players():
    df = detect_anomalies(_sample_df(), _config())
    players = get_suspicious_players(df)
    assert len(players) >= 1
    assert "avg_suspicion_score" in players.columns


def test_generate_detection_report_structure():
    df = detect_anomalies(_sample_df(), _config())
    report = generate_detection_report(df)
    assert report["总记录数"] == 6
    assert report["可疑记录数"] >= 1
    assert "置信度分布" in report
