"""主入口模块：命令行接口，串联数据生成、清洗、检测、可视化"""

import argparse
import sys
import os

# 确保项目根目录在路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__ + "/..")))

from src.utils import load_config, setup_logger, ensure_dir
from src.data_generator import generate_dataset
from src.data_cleaner import load_data, clean_data, save_cleaned_data
from src.anomaly_detector import detect_anomalies, get_suspicious_players, generate_detection_report
from src.visualizer import (
    plot_suspicion_distribution,
    plot_feature_comparison,
    plot_detection_report,
    plot_player_radar,
)


def run_generate(config, logger):
    """生成模拟数据"""
    logger.info("=== 开始生成模拟数据 ===")
    df = generate_dataset(n_normal=100, n_suspicious=20)
    logger.info(f"数据生成完成，共 {len(df)} 条记录")
    return df


def run_analyze(config, logger, df=None):
    """数据分析与异常检测"""
    logger.info("=== 开始数据分析 ===")

    # 加载数据
    if df is None:
        raw_path = os.path.join(config["data"]["raw_data_dir"], "match_data.csv")
        if not os.path.exists(raw_path):
            logger.warning("未找到原始数据，先生成模拟数据...")
            df = generate_dataset(n_normal=100, n_suspicious=20)
        else:
            df = load_data(raw_path)

    # 清洗
    cleaned_df = clean_data(df)
    save_cleaned_data(cleaned_df)

    # 检测
    detected_df = detect_anomalies(cleaned_df, config)
    report = generate_detection_report(detected_df)

    # 可疑玩家
    suspicious_players = get_suspicious_players(detected_df)
    if not suspicious_players.empty:
        print("\n可疑玩家详情:")
        print(suspicious_players.to_string(index=False))

    return detected_df, report, suspicious_players


def run_visualize(detected_df, report, suspicious_players, config, logger):
    """生成可视化图表"""
    logger.info("=== 开始生成可视化 ===")
    output_dir = config["data"]["processed_data_dir"]
    ensure_dir(output_dir)

    # 1. 可疑分数分布
    plot_suspicion_distribution(
        detected_df,
        save_path=os.path.join(output_dir, "suspicion_distribution.png")
    )

    # 2. 特征对比
    plot_feature_comparison(
        detected_df,
        save_path=os.path.join(output_dir, "feature_comparison.png")
    )

    # 3. 检测报告图
    plot_detection_report(
        report,
        save_path=os.path.join(output_dir, "detection_report.png")
    )

    # 4. Top可疑玩家雷达图
    if not suspicious_players.empty:
        top_player = suspicious_players.iloc[0].to_dict()
        plot_player_radar(
            top_player,
            save_path=os.path.join(output_dir, "top_suspicious_radar.png")
        )

    logger.info(f"所有图表已保存至: {output_dir}")


def main():
    parser = argparse.ArgumentParser(description="王者荣耀透视外挂检测工具")
    parser.add_argument("--generate", action="store_true", help="生成模拟数据")
    parser.add_argument("--analyze", action="store_true", help="执行数据分析与异常检测")
    parser.add_argument("--visualize", action="store_true", help="生成可视化图表")
    parser.add_argument("--all", action="store_true", help="执行全部流程")
    parser.add_argument("--config", default="config/settings.yaml", help="配置文件路径")
    args = parser.parse_args()

    # 加载配置
    config = load_config(args.config)
    logger = setup_logger(
        log_file=config["logging"]["log_file"],
        level=config["logging"]["level"]
    )

    logger.info("王者荣耀透视外挂检测工具 启动")
    logger.info("=" * 50)

    detected_df, report, suspicious_players = None, None, None

    if args.all or (not args.generate and not args.analyze and not args.visualize):
        # 默认执行全部
        df = run_generate(config, logger)
        detected_df, report, suspicious_players = run_analyze(config, logger, df)
        run_visualize(detected_df, report, suspicious_players, config, logger)
    else:
        if args.generate:
            df = run_generate(config, logger)
        if args.analyze:
            detected_df, report, suspicious_players = run_analyze(config, logger)
        if args.visualize:
            if detected_df is None:
                detected_df, report, suspicious_players = run_analyze(config, logger)
            run_visualize(detected_df, report, suspicious_players, config, logger)

    logger.info("=" * 50)
    logger.info("处理完成！")


if __name__ == "__main__":
    main()