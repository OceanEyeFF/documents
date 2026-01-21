# -*- coding: utf-8 -*-
"""
阶段1: 采集二甲医院基准清单（无外部依赖版本）

功能:
1. 爬取广州和深圳的医院列表
2. 过滤出二级甲等医院
3. 提取医院基本信息
4. 去重并保存到CSV

输出: data/d2_hospitals_baseline.csv
仅使用Python标准库
"""

import sys
import csv
import io
from pathlib import Path

# 修复Windows编码问题
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.crawler_builtin import HaodfCrawler
from core.parser_builtin import HaodfParser
from core.config import Config
from core.utils_builtin import setup_logging

def remove_duplicates(hospitals, key='hospital_id'):
    """去重函数"""
    seen = set()
    unique_hospitals = []

    for hospital in hospitals:
        identifier = hospital.get(key)
        if identifier and identifier not in seen:
            seen.add(identifier)
            unique_hospitals.append(hospital)

    return unique_hospitals

def save_to_csv(data, filepath, fieldnames):
    """保存数据到CSV"""
    filepath.parent.mkdir(parents=True, exist_ok=True)

    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

def collect_hospitals():
    """采集医院清单主函数"""

    # 初始化
    logger = setup_logging()
    crawler = HaodfCrawler()
    parser = HaodfParser()

    logger.info("="*60)
    logger.info("阶段1: 采集二甲医院基准清单（无依赖版本）")
    logger.info("="*60)

    all_hospitals = []

    # 遍历目标城市
    for city_key, city_info in Config.CITIES.items():
        logger.info(f"\n开始采集 {city_info['name']} 的医院数据...")
        print(f"\n{'='*60}")
        print(f"正在采集: {city_info['name']}")
        print(f"目标URL: {city_info['url']}")
        print(f"{'='*60}\n")

        # 获取页面内容
        html = crawler.fetch(city_info['url'])

        if not html:
            logger.error(f"❌ 获取 {city_info['name']} 医院列表失败")
            continue

        # 解析医院列表
        hospitals = parser.parse_hospital_list(html, city_info['name'])
        logger.info(f"✅ {city_info['name']} 找到 {len(hospitals)} 家二甲医院")

        all_hospitals.extend(hospitals)

        # 显示部分结果
        if hospitals:
            print(f"\n找到的部分医院:")
            for i, h in enumerate(hospitals[:5], 1):
                print(f"  {i}. {h['hospital_name']} - {h['level']} - {h['hospital_type']}")
            if len(hospitals) > 5:
                print(f"  ... 还有 {len(hospitals)-5} 家")

    # 数据去重
    logger.info(f"\n原始医院数量: {len(all_hospitals)}")
    all_hospitals = remove_duplicates(all_hospitals, key='hospital_id')
    logger.info(f"去重后数量: {len(all_hospitals)}")

    # 保存数据
    if all_hospitals:
        fieldnames = [
            'hospital_name', 'city', 'level',
            'hospital_id', 'hospital_type', 'url'
        ]
        save_to_csv(all_hospitals, Config.BASELINE_FILE, fieldnames)
        logger.info(f"✅ 数据已保存到: {Config.BASELINE_FILE}")

        # 统计信息
        stats = crawler.get_statistics()
        print(f"\n{'='*60}")
        print("采集统计:")
        print(f"  总请求数: {stats['total_requests']}")
        print(f"  失败请求数: {stats['failed_requests']}")
        print(f"  验证码次数: {stats['captcha_count']}")
        print(f"  成功率: {stats['success_rate']:.2%}")
        print(f"  二甲医院总数: {len(all_hospitals)}")
        print(f"{'='*60}\n")
    else:
        logger.error("❌ 未采集到任何医院数据")

    return all_hospitals

def main():
    """主函数"""
    try:
        Config.ensure_directories()
        hospitals = collect_hospitals()

        if hospitals:
            print("\n✅ 阶段1完成!")
            print(f"共采集 {len(hospitals)} 家二甲医院")
            print(f"数据文件: {Config.BASELINE_FILE}")
            print("\n请检查数据无误后,运行阶段2脚本")
            return 0
        else:
            print("\n❌ 阶段1失败: 未采集到数据")
            return 1

    except KeyboardInterrupt:
        print("\n\n用户中断操作")
        return 130
    except Exception as e:
        print(f"\n❌ 发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
