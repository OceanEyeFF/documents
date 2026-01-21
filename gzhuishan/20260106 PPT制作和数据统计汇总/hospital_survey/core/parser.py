# -*- coding: utf-8 -*-
"""
HTML解析模块
负责: 从HTML中提取医院信息、科室信息
"""

import re
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
import logging

from .config import Config

class HaodfParser:
    """好大夫网站内容解析器"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def parse_hospital_list(self, html: str, city_name: str) -> List[Dict]:
        """
        解析医院列表页面

        Args:
            html: HTML内容
            city_name: 城市名称

        Returns:
            医院信息列表
        """
        hospitals = []
        soup = BeautifulSoup(html, 'html.parser')

        # 查找医院列表容器(需根据实际页面结构调整选择器)
        # 尝试多种可能的选择器
        hospital_items = soup.select('div.hospital-item, li.hospital-list-item, div.m_cttlist li')

        if not hospital_items:
            # 尝试其他可能的选择器
            hospital_items = soup.find_all('div', class_=re.compile('hospital'))
            if not hospital_items:
                hospital_items = soup.find_all('li', class_=re.compile('hos'))

        self.logger.info(f"找到 {len(hospital_items)} 个医院条目")

        for item in hospital_items:
            try:
                hospital_info = self._extract_hospital_info(item, city_name)
                if hospital_info and self._is_target_hospital(hospital_info):
                    hospitals.append(hospital_info)
            except Exception as e:
                self.logger.error(f"解析医院条目失败: {str(e)}")
                continue

        return hospitals

    def _extract_hospital_info(self, item, city_name: str) -> Optional[Dict]:
        """从HTML元素提取医院信息"""
        try:
            # 提取医院名称
            name_elem = item.find('a', class_=re.compile('name|title'))
            if not name_elem:
                name_elem = item.find('h3') or item.find('h4') or item.find('a')

            if not name_elem:
                return None

            hospital_name = name_elem.get_text(strip=True)

            # 提取医院链接和hospital_id
            link = name_elem.get('href', '')
            hospital_id = self._extract_hospital_id(link)

            # 提取医院等级
            # 尝试多种方式查找等级信息
            level_elem = item.find(text=re.compile(r'[二三]级|甲等|乙等'))
            if level_elem:
                hospital_level = level_elem.strip()
            else:
                # 在父元素中查找
                level_text = item.get_text()
                level_match = re.search(r'([二三]级[甲乙]等|[二三]甲|[二三]乙)', level_text)
                hospital_level = level_match.group(1) if level_match else '未知'

            # 推断医院类型
            hospital_type = self._infer_hospital_type(hospital_name)

            return {
                'hospital_name': hospital_name,
                'city': city_name,
                'level': hospital_level,
                'hospital_id': hospital_id,
                'hospital_type': hospital_type,
                'url': f"https://www.haodf.com{link}" if link.startswith('/') else link
            }

        except Exception as e:
            self.logger.error(f"提取医院信息失败: {str(e)}")
            return None

    def _extract_hospital_id(self, url: str) -> str:
        """从URL中提取hospital_id"""
        # 匹配模式: /hospital/1234 或 /hospital/1234.htm
        match = re.search(r'/hospital/(\d+)', url)
        if match:
            return match.group(1)

        # 尝试其他可能的模式
        match = re.search(r'hospitalId=(\d+)', url)
        if match:
            return match.group(1)

        return ''

    def _is_target_hospital(self, hospital_info: Dict) -> bool:
        """判断是否为目标医院(二甲)"""
        level = hospital_info.get('level', '')
        return any(target in level for target in Config.TARGET_LEVELS)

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
        soup = BeautifulSoup(html, 'html.parser')

        # 查找科室列表(需根据实际页面结构调整)
        dept_items = soup.select('div.dept-item, li.dept-list-item, a.dept-name, div.keshi-list a')

        if not dept_items:
            # 尝试其他选择器
            dept_items = soup.find_all('a', href=re.compile('keshi'))
            if not dept_items:
                # 尝试查找包含科室名称的链接
                dept_items = soup.find_all('a')

        all_departments = []
        matched_dept = None

        for item in dept_items:
            dept_name = item.get_text(strip=True)
            # 过滤无效内容
            if dept_name and len(dept_name) > 1 and len(dept_name) < 50:
                all_departments.append(dept_name)

                # 检查是否匹配风湿免疫科
                if not matched_dept:
                    for keyword in Config.DEPT_KEYWORDS:
                        if keyword in dept_name:
                            matched_dept = dept_name
                            break

        return {
            'has_rheumatology': matched_dept is not None,
            'matched_dept_name': matched_dept or '',
            'total_departments': len(all_departments),
            'all_departments': all_departments
        }
