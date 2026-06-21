"""工具函数模块：配置加载、日志设置、目录创建"""

import os
import logging
import yaml


def load_config(config_path="config/settings.yaml"):
    """加载YAML配置文件"""
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return config


def setup_logger(name="anticheat", log_file="logs/app.log", level="INFO"):
    """设置日志记录器"""
    ensure_dir(os.path.dirname(log_file))
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    # 文件处理器
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    # 控制台处理器
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    # 格式
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s",
                            datefmt="%Y-%m-%d %H:%M:%S")
    fh.setFormatter(fmt)
    ch.setFormatter(fmt)
    if not logger.handlers:
        logger.addHandler(fh)
        logger.addHandler(ch)
    return logger


def ensure_dir(path):
    """确保目录存在，不存在则创建"""
    if path and not os.path.exists(path):
        os.makedirs(path, exist_ok=True)