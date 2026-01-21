# -*- coding: utf-8 -*-
"""
工具函数模块
提供: 日志配置、数据保存、进度显示等
"""

import logging
import csv
from datetime import datetime
from pathlib import Path
from typing import List, Dict
from tqdm import tqdm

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

def save_to_csv(data: List[Dict], filepath: Path, fieldnames: List[str]):
    """保存数据到CSV"""
    filepath.parent.mkdir(parents=True, exist_ok=True)

    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

def load_from_csv(filepath: Path) -> List[Dict]:
    """从CSV加载数据"""
    if not filepath.exists():
        return []

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        return list(reader)

def remove_duplicates(hospitals: List[Dict], key: str = 'hospital_id') -> List[Dict]:
    """去重"""
    seen = set()
    unique_hospitals = []

    for hospital in hospitals:
        identifier = hospital.get(key)
        if identifier and identifier not in seen:
            seen.add(identifier)
            unique_hospitals.append(hospital)

    return unique_hospitals

def print_progress(current: int, total: int, desc: str = "处理中"):
    """打印进度"""
    percentage = (current / total) * 100 if total > 0 else 0
    print(f"\r{desc}: {current}/{total} ({percentage:.1f}%)", end='', flush=True)

def create_progress_bar(total: int, desc: str = "进度") -> tqdm:
    """创建进度条"""
    return tqdm(total=total, desc=desc, unit='个', ncols=100)
