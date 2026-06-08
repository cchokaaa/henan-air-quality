"""
Utility Functions Module - Auxiliary functions
工具函数模块 - 提供一些辅助功能
"""

from __future__ import annotations

import os
import sys
from typing import Optional


def get_project_root() -> str:
    """
    Get the absolute path of the project root directory
    获取项目根目录的绝对路径

    Uses marker files (README.md, LICENSE, main.py, pyproject.toml) to locate the root.
    Falls back to parent directory of current file if markers are not found.
    通过查找项目中的标记文件（如 README.md 或 LICENSE）来确定根目录。
    如果找不到标记文件，则返回当前文件所在目录的父目录。
    """
    # Start from current file's directory / 从当前文件所在目录开始向上查找
    current_dir = os.path.dirname(os.path.abspath(__file__))

    while True:
        # Check for project marker files / 检查是否存在项目标记文件
        markers = ["README.md", "LICENSE", "main.py", "pyproject.toml"]
        has_marker = any(
            os.path.isfile(os.path.join(current_dir, m)) for m in markers
        )
        if has_marker:
            return current_dir

        # Reached root without finding markers, return parent of current
        # 到达根目录仍未找到，返回当前目录的父目录
        parent = os.path.dirname(current_dir)
        if parent == current_dir:
            return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        current_dir = parent


def resolve_path(path: str) -> str:
    """
    Resolve file path / 解析文件路径

    If it's a relative path, resolve it relative to the project root.
    如果是相对路径，则相对于项目根目录进行解析。

    Args:
        path: File path (relative or absolute) / 文件路径（相对或绝对）

    Returns:
        Resolved absolute path / 解析后的绝对路径
    """
    if os.path.isabs(path):
        return path
    return os.path.join(get_project_root(), path)


def print_summary(records: list[dict]):
    """
    Print air quality data summary in terminal
    在终端打印空气质量数据摘要

    Args:
        records: List of air quality data records / 空气质量数据记录列表
    """
    if not records:
        print("No data to display / 没有数据可展示")
        return

    # Sort by AQI (best to worst) / 按 AQI 排序（从好到差）
    sorted_records = sorted(records, key=lambda r: r.get("AQI", 999))

    print("\n" + "=" * 68)
    print(f"{'Henan Air Quality Ranking / 河南省实时空气质量排行':^66}")
    print("=" * 68)
    print(
        f"{'Rank':<5} {'City':<8} {'AQI':<6} {'Level':<12} {'PM2.5':<8} {'Pollutant':<14}"
    )
    print("-" * 68)

    for i, record in enumerate(sorted_records, 1):
        city = record.get("城市", "")
        aqi = record.get("AQI", "")
        level = record.get("质量等级", "")
        pm25 = record.get("PM2.5", "")
        if isinstance(pm25, float) and pm25 > 0:
            pm25_str = f"{pm25:.1f}"
        else:
            pm25_str = "-"
        pollutant = record.get("首要污染物", "")

        print(
            f"{i:<5} {city:<8} {aqi:<6} {level:<12} {pm25_str:<8} {pollutant:<14}"
        )

    print("=" * 68)
    print(
        f"Total {len(records)} cities / 共 {len(records)} 个城市"
        f" | Source: aqicn.org (WAQI)"
    )
    print("=" * 68 + "\n")