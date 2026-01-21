# -*- coding: utf-8 -*-
"""
工具函数模块（无外部依赖版本）
提供: 日志配置、数据保存等
仅使用Python标准库
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict

from .config import Config

def setup_logging(log_level=logging.INFO) -> logging.Logger:
    """配置日志系统"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    log_file = Config.LOG_DIR / f'crawl_log_{timestamp}.txt'

    # 确保日志目录存在
    Config.LOG_DIR.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

    logger = logging.getLogger('HospitalSurvey')
    logger.info(f"日志已初始化,保存至: {log_file}")
    return logger

def print_progress(current: int, total: int, desc: str = "处理中"):
    """打印进度"""
    percentage = (current / total) * 100 if total > 0 else 0
    print(f"\r{desc}: {current}/{total} ({percentage:.1f}%)", end='', flush=True)
