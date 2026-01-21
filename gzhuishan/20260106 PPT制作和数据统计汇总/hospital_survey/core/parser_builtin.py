# -*- coding: utf-8 -*-
"""
HTML解析模块（使用内置库版本）
负责: 从HTML中提取医院信息、科室信息
只使用Python标准库的html.parser
"""

import re
from typing import List, Dict, Optional
from html.parser import HTMLParser
import logging

from .config import Config

class HospitalListParser(HTMLParser):
    """医院列表解析器"""

    def __init__(self, city_name: str):
        super().__init__()
        self.city_name = city_name
        self.hospitals = []
        self.in_hospital_item = False
        self.current_hospital = None
        self.in_link = False
        self.in_level = False
        self.level_text = ''

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)

        # 检测医院项开始
        if tag == 'div':
            if 'hospital-item' in attrs_dict.get('class', '') or 'hos' in attrs_dict.get('class', ''):
                self.in_hospital_item = True
                self.current_hospital = {'city': self.city_name}

        # 检测链接
        if tag == 'a' and self.in_hospital_item:
            self.in_link = True
            href = attrs_dict.get('href', '')
            if href:
                self.current_hospital['href'] = href
                # 提取hospital_id
                match = re.search(r'/hospital/(\d+)', href)
                if match:
                    self.current_hospital['hospital_id'] = match.group(1)

    def handle_data(self, data):
        if not data.strip():
            return

        if self.in_link and 'hospital_name' not in self.current_hospital:
            self.current_hospital['hospital_name'] = data.strip()

        # 检测等级
        if self.in_hospital_item and not self.in_link:
            if any(level in data for level in Config.TARGET_LEVELS):
                self.current_hospital['level'] = data.strip()

    def handle_endtag(self, tag):
        if tag == 'a':
            self.in_link = False
        elif tag == 'div' and self.in_hospital_item:
            self.in_hospital_item = False
            if self.current_hospital and 'hospital_id' in self.current_hospital:
                self.hospitals.append(self.current_hospital)
            self.current_hospital = None

class HaodfParser:
    """好大夫网站内容解析器"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def parse_hospital_list(self, html: str, city_name: str) -> List[Dict]:
        """
        解析医院列表页面（使用正则表达式和字符串查找）

        Args:
            html: HTML内容
            city_name: 城市名称

        Returns:
            医院信息列表
        """
        hospitals = []

        # 用正则表达式提取医院项
        # 查找形如 /hospital/数字 的链接
        hospital_links = re.findall(
            r'<a[^>]*href=["\']?(/hospital/\d+)[^>]*>([^<]+)</a>',
            html, re.IGNORECASE
        )

        self.logger.info(f"通过正则找到 {len(hospital_links)} 个医院链接")

        # 同时也查找等级信息
        for link, name in hospital_links:
            try:
                name = name.strip()
                if not name or len(name) > 50:
                    continue

                hospital_id = re.search(r'/hospital/(\d+)', link)
                if not hospital_id:
                    continue

                hospital_id = hospital_id.group(1)

                # 从链接周围的HTML查找等级信息
                # 查找这个链接前后的内容
                link_context_start = max(0, html.find(link) - 200)
                link_context_end = min(len(html), html.find(link) + 200)
                context = html[link_context_start:link_context_end]

                # 查找等级
                level_match = re.search(r'([二三]级[甲乙]等|[二三]甲|[二三]乙)', context)
                level = level_match.group(1) if level_match else '未知'

                # 检查是否为目标等级
                if not any(target in level for target in Config.TARGET_LEVELS):
                    continue

                # 推断类型
                hospital_type = self._infer_hospital_type(name)

                hospital_info = {
                    'hospital_name': name,
                    'city': city_name,
                    'level': level,
                    'hospital_id': hospital_id,
                    'hospital_type': hospital_type,
                    'url': f"https://www.haodf.com{link}"
                }

                hospitals.append(hospital_info)

            except Exception as e:
                self.logger.error(f"解析医院条目失败: {str(e)}")
                continue

        return hospitals

    def _infer_hospital_type(self, hospital_name: str) -> str:
        """根据医院名称推断类型"""
        for type_name, keywords in Config.HOSPITAL_TYPE_RULES.items():
            if type_name == '综合':
                continue
            if any(keyword in hospital_name for keyword in keywords):
                return type_name
        return '综合'

    def parse_department_list(self, html: str) -> Dict:
        """
        解析科室列表页面

        Args:
            html: HTML内容

        Returns:
            {
                'has_rheumatology': bool,
                'matched_dept_name': str,
                'total_departments': int,
                'all_departments': List[str]
            }
        """
        all_departments = []
        matched_dept = None

        # 用正则表达式提取所有可能的科室名称
        # 查找科室链接
        dept_patterns = [
            r'>([^<]*(?:科|科室)[^<]*)<',  # 包含"科"或"科室"的文本
            r'<a[^>]*>([^<]{2,20}科[^<]*)</a>',  # 科室链接
        ]

        for pattern in dept_patterns:
            matches = re.findall(pattern, html, re.IGNORECASE)
            for match in matches:
                match = match.strip()
                if match and 2 <= len(match) <= 50 and match not in all_departments:
                    all_departments.append(match)

                    # 检查是否匹配风湿免疫科
                    if not matched_dept:
                        for keyword in Config.DEPT_KEYWORDS:
                            if keyword in match:
                                matched_dept = match
                                break

        return {
            'has_rheumatology': matched_dept is not None,
            'matched_dept_name': matched_dept or '',
            'total_departments': len(all_departments),
            'all_departments': all_departments
        }
