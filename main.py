#!/usr/bin/env python3
"""
Henan Province Air Quality Data Collection Tool - Main Entry
河南省空气质量数据采集工具 - 主程序入口

Usage / 使用方法:
    python main.py --token <your_waqi_token>
    python main.py --token <your_waqi_token> --format csv
    python main.py --token <your_waqi_token> --history

Examples / 示例:
    python main.py --token 5742f31a4b3b4577d6a5bbe4c8ffc8b20b6d3dc9
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from typing import Optional

# Insert project root to Python path / 将项目根目录添加到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.config import HENAN_CITIES
from src.crawler import AirQualityCrawler
from src.data_saver import DataSaver
from src.utils import print_summary, resolve_path


def parse_arguments() -> argparse.Namespace:
    """
    Parse command line arguments / 解析命令行参数

    Returns:
        Parsed argument namespace / 解析后的参数对象
    """
    parser = argparse.ArgumentParser(
        description=(
            "Henan Province Air Quality Data Collection Tool / 河南省空气质量数据采集工具\n\n"
            "Collects real-time air quality data for 18 cities in Henan Province.\n"
            "数据来源：WAQI (aqicn.org) - 覆盖河南省18个城市"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--token",
        type=str,
        help=(
            "WAQI API Token / WAQI API 令牌 (free at / 免费获取: https://aqicn.org/api/)"
        ),
    )

    parser.add_argument(
        "--format",
        type=str,
        choices=["csv", "json", "all"],
        default="all",
        help=(
            "Output format / 输出格式: csv, json, all (default: all / 默认: all)"
        ),
    )

    parser.add_argument(
        "--history",
        action="store_true",
        help=(
            "Append data to daily history file / 追加数据到每日历史文件"
        ),
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show detailed debug logs / 显示详细的调试日志",
    )

    parser.add_argument(
        "--output-dir",
        type=str,
        default="data",
        help=(
            "Data output directory / 数据输出目录 (default / 默认: data)"
        ),
    )

    return parser.parse_args()


def setup_logging(verbose: bool = False):
    """
    Configure logging / 配置日志

    Args:
        verbose: Enable debug level logging / 是否启用调试级别日志
    """
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )


def get_api_token(args: argparse.Namespace) -> Optional[str]:
    """
    Get API token from command line args or environment variable
    从命令行参数或环境变量中获取 API Token

    Priority / 优先级:
        1. --token command line argument / 命令行参数
        2. WAQI_API_TOKEN environment variable / 环境变量

    Args:
        args: Parsed command line arguments / 解析后的命令行参数

    Returns:
        API token string or None / API Token 字符串，如果都未提供则返回 None
    """
    token = args.token or os.environ.get("WAQI_API_TOKEN")
    return token


def main():
    """
    Main function / 主函数

    Execution flow / 执行流程:
        1. Parse command line arguments / 解析命令行参数
        2. Initialize API token / 初始化 API Token
        3. Create crawler and data saver instances / 创建爬虫和数据保存器实例
        4. Fetch air quality data for all cities / 发起所有城市的空气质量数据采集
        5. Print summary to terminal / 在终端打印摘要
        6. Save data to files / 将数据保存到文件
    """
    # Step 1: Parse arguments / 解析参数
    args = parse_arguments()
    setup_logging(args.verbose)

    # Step 2: Get API token / 获取 API Token
    api_token = get_api_token(args)
    if not api_token:
        print("\n❌ Error / 错误: API Token not provided / 未提供 API Token")
        print("  You need to get a free token / 你需要免费获取一个 Token:")
        print("  🔗 https://aqicn.org/api/")
        print("\n  Then use one of these methods / 然后使用以下任一方式:")
        print("  1. python main.py --token YOUR_TOKEN")
        print("  2. set WAQI_API_TOKEN=YOUR_TOKEN  (Windows / Windows系统)")
        print("  3. export WAQI_API_TOKEN=YOUR_TOKEN (Mac/Linux / Mac/Linux系统)")
        sys.exit(1)

    # Print startup info / 打印启动信息
    print(f"\n🌍 Henan Air Quality Collector / 河南省空气质量数据采集工具")
    print(f"📊 Target cities / 目标城市: {len(HENAN_CITIES)}")
    print(f"🔑 API Token: {api_token[:8]}******")
    print("-" * 50)

    # Step 3: Create crawler instance / 创建爬虫实例
    crawler = AirQualityCrawler(api_token)

    # Step 4: Fetch data / 采集数据
    records = crawler.fetch_all_cities(HENAN_CITIES)

    if not records:
        print("\n❌ No data retrieved / 未获取到数据")
        print("  Possible reasons / 可能的原因:")
        print("  1. API Token is invalid / API Token 无效")
        print("  2. Network issue / 网络连接问题")
        print("  3. WAQI service temporarily unavailable / WAQI 服务暂时不可用")
        sys.exit(1)

    # Step 5: Print summary / 打印摘要
    print_summary(records)

    # Step 6: Save data / 保存数据
    saver = DataSaver(data_dir=args.output_dir)
    saved_files = []

    if args.format in ("csv", "all"):
        csv_path = saver.save_as_csv(records)
        if csv_path:
            saved_files.append(csv_path)

    if args.format in ("json", "all"):
        json_path = saver.save_as_json(records)
        if json_path:
            saved_files.append(json_path)

    if args.history:
        history_path = saver.append_to_history(records)
        if history_path:
            saved_files.append(history_path)

    # Print result / 打印最终结果
    if saved_files:
        print(f"\n📁 Files saved / 已保存文件:")
        for fp in saved_files:
            size_kb = os.path.getsize(fp) / 1024
            print(f"   ✅ {fp} ({size_kb:.1f} KB)")

    print(f"\n✅ Collection complete / 采集完成！")
    print(f"💡 Data source / 数据来源: World Air Quality Index (aqicn.org)")
    print(f"📝 License / 许可证: MIT License")


if __name__ == "__main__":
    main()