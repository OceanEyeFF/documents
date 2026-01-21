# -*- coding: utf-8 -*-
"""
爬虫核心模块
负责: HTTP请求、反爬虫处理、异常处理
"""

import time
import random
import logging
from typing import Optional, Dict
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import Config

class HaodfCrawler:
    """好大夫网站爬虫核心类"""

    def __init__(self):
        self.config = Config.CRAWL_CONFIG
        self.user_agents = Config.load_user_agents()
        self.session = self._create_session()
        self.captcha_count = 0  # 验证码计数
        self.request_count = 0  # 请求计数
        self.failed_count = 0   # 失败计数

        # 配置日志
        self.logger = logging.getLogger(__name__)

    def _create_session(self) -> requests.Session:
        """创建带重试机制的Session"""
        session = requests.Session()

        # 配置重试策略
        retry_strategy = Retry(
            total=self.config['max_retries'],
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]  # 使用allowed_methods替代method_whitelist
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def _get_random_headers(self) -> Dict[str, str]:
        """生成随机请求头"""
        return {
            'User-Agent': random.choice(self.user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0',
        }

    def _check_captcha(self, html_content: str) -> bool:
        """检测是否遇到验证码"""
        captcha_indicators = [
            '验证码',
            'captcha',
            'verify',
            '人机验证',
            '滑动验证'
        ]
        return any(indicator in html_content.lower() for indicator in captcha_indicators)

    def _handle_captcha(self, url: str):
        """处理验证码拦截"""
        self.captcha_count += 1
        self.logger.warning(f"遇到验证码拦截 (第{self.captcha_count}次): {url}")

        if self.captcha_count >= self.config['captcha_threshold']:
            self.logger.error(f"验证码拦截次数超过阈值({self.config['captcha_threshold']}),暂停爬取")
            print(f"\n{'='*60}")
            print(f"⚠️  验证码拦截过多,已暂停!")
            print(f"累计拦截次数: {self.captcha_count}")
            print(f"请手动访问网站完成验证: {url}")
            print(f"{'='*60}\n")

            # 等待用户确认
            input("完成验证后按Enter继续...")
            self.captcha_count = 0  # 重置计数

    def fetch(self, url: str, retry_count: int = 0) -> Optional[str]:
        """
        获取页面内容

        Args:
            url: 目标URL
            retry_count: 重试计数

        Returns:
            HTML内容或None(失败时)
        """
        try:
            # 请求间隔控制
            if self.request_count > 0:
                sleep_time = self.config['request_interval']
                # 添加随机波动(±5秒)
                sleep_time += random.uniform(-5, 5)
                self.logger.info(f"等待 {sleep_time:.1f} 秒后发起请求...")
                time.sleep(max(1, sleep_time))

            # 发起请求
            headers = self._get_random_headers()
            response = self.session.get(
                url,
                headers=headers,
                timeout=self.config['request_timeout'],
                allow_redirects=True  # 处理重定向
            )

            self.request_count += 1

            # 检查响应状态
            response.raise_for_status()

            # 检测编码
            response.encoding = response.apparent_encoding
            html_content = response.text

            # 检测验证码
            if self._check_captcha(html_content):
                self._handle_captcha(url)
                # 验证码处理后重试
                if retry_count < self.config['max_retries']:
                    return self.fetch(url, retry_count + 1)
                return None

            self.logger.info(f"成功获取: {url}")
            return html_content

        except requests.exceptions.RequestException as e:
            self.failed_count += 1
            self.logger.error(f"请求失败: {url}, 错误: {str(e)}")

            # 重试逻辑
            if retry_count < self.config['max_retries']:
                retry_interval = self.config['retry_interval'] * (retry_count + 1)
                self.logger.info(f"等待 {retry_interval} 秒后重试...")
                time.sleep(retry_interval)
                return self.fetch(url, retry_count + 1)

            return None

        except Exception as e:
            self.failed_count += 1
            self.logger.error(f"未知错误: {url}, 错误: {str(e)}")
            return None

    def get_success_rate(self) -> float:
        """计算爬取成功率"""
        if self.request_count == 0:
            return 0.0
        return 1 - (self.failed_count / self.request_count)

    def get_statistics(self) -> Dict:
        """获取爬取统计信息"""
        return {
            'total_requests': self.request_count,
            'failed_requests': self.failed_count,
            'captcha_count': self.captcha_count,
            'success_rate': self.get_success_rate()
        }
