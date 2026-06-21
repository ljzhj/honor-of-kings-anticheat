# 王者荣耀对战数据异常检测工具

> 基于 Python 的游戏行为数据分析项目，通过统计方法检测疑似透视外挂的异常玩家。

## 项目简介

本项目是一个**游戏反作弊数据分析工具**，通过模拟王者荣耀对战数据，利用特征工程和统计异常检测方法，识别行为模式异常的可疑玩家。

**合法合规**：本项目仅分析模拟生成的公开数据，不涉及游戏内存修改、网络抓包或任何实际外挂行为。

## 功能特性

- **数据生成**：模拟真实对战数据，包含正常玩家和可疑玩家的行为数据
- **数据清洗**：自动去重、缺失值处理、数据类型转换
- **特征工程**：计算视野外击杀比例、预判躲避比例、综合可疑分数等衍生指标
- **异常检测**：基于多维度阈值的统计检测，支持可配置的检测参数
- **可视化分析**：生成可疑度分布图、特征对比箱线图、检测报告图、玩家雷达图
- **CLI 入口**：支持命令行一键执行完整流水线

## 技术栈

- Python 3.12
- pandas / numpy — 数据处理
- matplotlib / seaborn — 数据可视化
- PyYAML — 配置管理
- argparse — 命令行解析

## 项目结构

```
honor_of_kings_anticheat/
├── config/
│   └── settings.yaml          # 检测阈值、路径等配置
├── data/
│   ├── raw/                   # 原始数据
│   └── processed/             # 清洗后数据 + 可视化图表
├── logs/                      # 运行日志
├── src/
│   ├── data_generator.py      # 数据生成
│   ├── data_cleaner.py        # 数据清洗 + 特征工程
│   ├── anomaly_detector.py    # 异常检测
│   ├── visualizer.py          # 可视化
│   ├── main.py                # CLI 入口
│   └── utils.py               # 工具函数
├── tests/                     # 单元测试
├── requirements.txt
└── README.md
```

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 一键运行完整流程（生成数据 → 清洗 → 检测 → 可视化）
python -m src.main --all

# 3. 单独运行各步骤
python -m src.main --generate      # 仅生成数据
python -m src.main --analyze       # 仅异常检测
python -m src.main --visualize     # 仅可视化
```

## 检测指标

| 指标 | 说明 | 可疑阈值 |
|------|------|----------|
| `vision_kill_ratio` | 视野外击杀占总击杀的比例 | ≥ 0.5 |
| `pre_juking_ratio` | 预判躲避次数与死亡数的比值 | ≥ 0.4 |
| `suspicion_score` | 综合可疑分数（加权） | ≥ 0.6 |

当 2 项及以上指标触发阈值时，判定为**可疑玩家**。

## 可视化输出

运行后在 `data/processed/` 目录下生成 4 张分析图表：

- `suspicion_distribution.png` — 可疑度分布直方图
- `feature_comparison.png` — 正常 vs 可疑玩家特征对比
- `detection_report.png` — 检测结果统计报告
- `top_suspicious_radar.png` — Top 可疑玩家雷达图

## 作者

商丘学院 · 计算机科学与技术 · 大三
