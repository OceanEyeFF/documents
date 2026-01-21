# -*- coding: utf-8 -*-
"""
配置管理模块
负责: 加载配置、管理常量、提供配置访问接口
"""

import json
import os
from pathlib import Path
from typing import Dict, List

class Config:
    """全局配置类"""

    # 项目根目录
    BASE_DIR = Path(__file__).parent.parent

    # 目标城市配置
    CITIES = {
        'guangzhou': {
            'name': '广州',
            'code': '4401',
            'url': 'https://www.haodf.com/hospital/list-4401.html'
        },
        'shenzhen': {
            'name': '深圳',
            'code': '4403',
            'url': 'https://www.haodf.com/hospital/list-4403.html'
        }
    }

    # 爬虫配置
    CRAWL_CONFIG = {
        'request_interval': 30,           # 请求间隔(秒)
        'request_timeout': 15,            # 请求超时(秒)
        'max_retries': 3,                 # 最大重试次数
        'retry_interval': 5,              # 重试间隔(秒)
        'captcha_threshold': 10,          # 验证码阈值
        'success_rate_threshold': 0.8,    # 成功率阈值
    }

    # 医院等级过滤
    TARGET_LEVELS = ['二级甲等', '二甲']

    # 科室关键词
    DEPT_KEYWORDS = ['风湿免疫', '风湿病', '风湿科']

    # 医院类型推断规则
    HOSPITAL_TYPE_RULES = {
        '中医': ['中医', '中西医'],
        '妇幼': ['妇幼', '妇产', '儿童'],
        '专科': ['肿瘤', '口腔', '眼科', '骨科', '精神', '传染'],
        '综合': []  # 默认类型
    }

    # 数据目录
    DATA_DIR = BASE_DIR / 'data'
    OUTPUT_DIR = BASE_DIR / 'output'
    LOG_DIR = BASE_DIR / 'logs'
    CONFIG_DIR = BASE_DIR / 'config'

    # 文件路径
    BASELINE_FILE = DATA_DIR / 'd2_hospitals_baseline.csv'
    SURVEY_FILE = DATA_DIR / 'survey_results.csv'
    VALIDATION_FILE = DATA_DIR / 'validation_evidence.md'
    SUMMARY_FILE = OUTPUT_DIR / 'executive_summary.md'

    @classmethod
    def load_user_agents(cls) -> List[str]:
        """加载User-Agent列表"""
        ua_file = cls.CONFIG_DIR / 'user_agents.txt'
        if ua_file.exists():
            with open(ua_file, 'r', encoding='utf-8') as f:
                return [line.strip() for line in f if line.strip()]
        # 默认User-Agent列表
        return [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
        ]

    @classmethod
    def ensure_directories(cls):
        """确保必要目录存在"""
        for dir_path in [cls.DATA_DIR, cls.OUTPUT_DIR, cls.LOG_DIR, cls.CONFIG_DIR]:
            dir_path.mkdir(parents=True, exist_ok=True)
