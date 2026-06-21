"""可视化模块：生成检测报告图表"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import seaborn as sns
import numpy as np
import os


def _setup_chinese_font():
    """设置中文字体支持"""
    candidates = ["Microsoft YaHei", "SimHei", "KaiTi", "FangSong", "Microsoft JhengHei"]
    for font_name in candidates:
        fonts = [f for f in fm.fontManager.ttflist if font_name in f.name]
        if fonts:
            plt.rcParams["font.sans-serif"] = [font_name]
            plt.rcParams["axes.unicode_minus"] = False
            return font_name
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
    plt.rcParams["axes.unicode_minus"] = False
    return "default"


_setup_chinese_font()
sns.set_style("whitegrid")


def _save_fig(fig, save_path):
    """保存图表"""
    if save_path:
        d = os.path.dirname(save_path)
        if d:
            os.makedirs(d, exist_ok=True)
        fig.savefig(save_path, dpi=150, bbox_inches="tight", facecolor="white")
        print(f"[可视化] 图表已保存至: {save_path}")


def plot_suspicion_distribution(df, save_path=None):
    """绘制可疑分数分布直方图"""
    fig, ax = plt.subplots(figsize=(10, 6))
    if "label" in df.columns:
        normal = df[df["label"] == 0]
        suspicious = df[df["label"] == 1]
    else:
        normal = df[~df["is_suspicious"]]
        suspicious = df[df["is_suspicious"]]

    ax.hist(normal["suspicion_score"], bins=20, alpha=0.7, label="正常玩家", color="#4CAF50", edgecolor="white")
    ax.hist(suspicious["suspicion_score"], bins=20, alpha=0.7, label="可疑玩家", color="#F44336", edgecolor="white")
    ax.set_xlabel("可疑分数", fontsize=12)
    ax.set_ylabel("记录数", fontsize=12)
    ax.set_title("可疑分数分布", fontsize=14, fontweight="bold")
    ax.legend(fontsize=11)
    ax.axvline(x=0.8, color="red", linestyle="--", alpha=0.5)
    _save_fig(fig, save_path)
    plt.close(fig)
    return fig


def plot_feature_comparison(df, save_path=None):
    """绘制正常 vs 可疑玩家特征对比箱线图"""
    features = ["vision_kill_ratio", "pre_juking_ratio", "reaction_time_avg", "suspicion_score"]
    labels = ["视野外击杀比例", "预判躲避比例", "平均反应时间(ms)", "可疑分数"]

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    for idx, (feat, label) in enumerate(zip(features, labels)):
        ax = axes[idx // 2][idx % 2]
        if "label" in df.columns:
            data_normal = df[df["label"] == 0][feat]
            data_susp = df[df["label"] == 1][feat]
        else:
            data_normal = df[~df["is_suspicious"]][feat]
            data_susp = df[df["is_suspicious"]][feat]

        bp = ax.boxplot([data_normal, data_susp], tick_labels=["正常", "可疑"],
                        patch_artist=True, widths=0.5)
        bp["boxes"][0].set_facecolor("#4CAF50")
        bp["boxes"][1].set_facecolor("#F44336")
        for box in bp["boxes"]:
            box.set_alpha(0.7)
        ax.set_title(label, fontsize=12, fontweight="bold")
        ax.set_ylabel(label, fontsize=10)

    fig.suptitle("正常玩家 vs 可疑玩家特征对比", fontsize=14, fontweight="bold", y=1.02)
    plt.tight_layout()
    _save_fig(fig, save_path)
    plt.close(fig)
    return fig


def plot_detection_report(report, save_path=None):
    """绘制检测报告柱状图"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # 左图：记录统计
    categories = ["总记录", "可疑记录"]
    values = [report["总记录数"], report["可疑记录数"]]
    colors = ["#2196F3", "#F44336"]
    axes[0].bar(categories, values, color=colors, edgecolor="white", width=0.5)
    axes[0].set_title("记录统计", fontsize=12, fontweight="bold")
    axes[0].set_ylabel("数量", fontsize=10)
    for i, v in enumerate(values):
        axes[0].text(i, v + 0.5, str(v), ha="center", fontsize=11, fontweight="bold")

    # 右图：置信度分布
    conf = report.get("置信度分布", {})
    if conf:
        lbls = list(conf.keys())
        vals = list(conf.values())
        color_map = {"正常": "#4CAF50", "低可疑": "#FFC107", "中可疑": "#FF9800", "高度可疑": "#F44336"}
        bar_colors = [color_map.get(l, "#9E9E9E") for l in lbls]
        axes[1].bar(lbls, vals, color=bar_colors, edgecolor="white", width=0.5)
        axes[1].set_title("置信度分布", fontsize=12, fontweight="bold")
        axes[1].set_ylabel("记录数", fontsize=10)
        for i, v in enumerate(vals):
            axes[1].text(i, v + 0.5, str(v), ha="center", fontsize=11, fontweight="bold")

    fig.suptitle("透视外挂检测报告", fontsize=14, fontweight="bold")
    plt.tight_layout()
    _save_fig(fig, save_path)
    plt.close(fig)
    return fig


def plot_player_radar(player_data, save_path=None):
    """绘制单个玩家的雷达图"""
    categories = ["视野外击杀比", "预判躲避比", "可疑分数", "击杀数", "反应速度"]
    values = [
        player_data.get("avg_vision_kill_ratio", 0),
        player_data.get("avg_pre_juking_ratio", 0),
        player_data.get("avg_suspicion_score", 0),
        min(player_data.get("total_kills", 0) / 200, 1),
        1 - min(player_data.get("avg_reaction_time", 300) / 400, 1),
    ]

    angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
    values += values[:1]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    ax.fill(angles, values, color="#F44336", alpha=0.25)
    ax.plot(angles, values, color="#F44336", linewidth=2)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=11)
    ax.set_ylim(0, 1)
    name = player_data.get("player_name", "未知")
    ax.set_title(f"玩家「{name}」行为特征雷达图", fontsize=14, fontweight="bold", pad=20)
    _save_fig(fig, save_path)
    plt.close(fig)
    return fig