"""数据生成模块测试"""
from src.data_generator import generate_dataset


def test_generate_dataset_creates_rows(tmp_path):
    save_path = tmp_path / "match_data.csv"
    df = generate_dataset(n_normal=24, n_suspicious=12, save_path=str(save_path))
    assert len(df) == 36
    assert save_path.exists()
    assert set(["label", "player_id", "hero_used"]).issubset(df.columns)
