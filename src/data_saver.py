"""
Data Saver Module - Save air quality data as CSV and JSON format
数据保存模块 - 将爬取的空气质量数据保存为 CSV 和 JSON 格式
"""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime
from typing import Optional

import pandas as pd

from src.config import DATA_DIR

logger = logging.getLogger(__name__)


class DataSaver:
    """
    Data Saver / 数据保存器

    Supports saving air quality data as CSV and JSON formats.
    Files are named by date and saved in the data/ directory.
    支持将空气质量数据保存为 CSV 和 JSON 两种格式，
    文件按日期命名，保存在 data/ 目录下。
    """

    def __init__(self, data_dir: str = DATA_DIR):
        """
        Initialize the data saver / 初始化数据保存器

        Args:
            data_dir: Data save directory (relative to project root or absolute)
                      数据保存目录（相对于项目根目录或绝对路径）
        """
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)  # Ensure directory exists / 确保目录存在

    def _get_timestamp(self) -> str:
        """Get current timestamp string for filename / 获取当前时间戳，用于文件名"""
        return datetime.now().strftime("%Y%m%d_%H%M%S")

    def save_as_csv(self, records: list[dict]) -> Optional[str]:
        """
        Save data as CSV file / 将数据保存为 CSV 文件

        Args:
            records: List of air quality data records
                     空气质量数据记录列表

        Returns:
            File path on success, None on failure
            成功返回文件路径，失败返回 None
        """
        if not records:
            logger.warning("No data to save / 没有数据可保存")
            return None

        try:
            df = pd.DataFrame(records)
            # Sort columns: put important fields (city name, AQI, etc.) first
            # 对列进行排序，让城市名和 AQI 等重要字段在前
            preferred_cols = ["城市", "AQI", "质量等级", "首要污染物"]
            other_cols = [c for c in df.columns if c not in preferred_cols]
            sorted_cols = preferred_cols + [c for c in other_cols if c in df.columns]
            df = df[sorted_cols]

            timestamp = self._get_timestamp()
            filename = f"Henan_Air_Quality_{timestamp}.csv"
            filepath = os.path.join(self.data_dir, filename)

            # Write CSV with UTF-8 BOM encoding for better Excel compatibility
            # 写入 CSV（UTF-8 编码带 BOM，方便 Excel 直接打开）
            df.to_csv(filepath, index=False, encoding="utf-8-sig")
            logger.info(f"CSV saved / 数据已保存为 CSV: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Failed to save CSV / 保存 CSV 文件失败: {e}")
            return None

    def save_as_json(self, records: list[dict]) -> Optional[str]:
        """
        Save data as JSON file / 将数据保存为 JSON 文件

        Args:
            records: List of air quality data records
                     空气质量数据记录列表

        Returns:
            File path on success, None on failure
            成功返回文件路径，失败返回 None
        """
        if not records:
            logger.warning("No data to save / 没有数据可保存")
            return None

        try:
            timestamp = self._get_timestamp()
            filename = f"Henan_Air_Quality_{timestamp}.json"
            filepath = os.path.join(self.data_dir, filename)

            # Build JSON structure with metadata / 构建带有元数据的 JSON 结构
            output = {
                "元数据 / Metadata": {
                    "数据来源 / Data Source": "WAQI (World Air Quality Index) - aqicn.org",
                    "采集时间 / Collection Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "城市数量 / City Count": len(records),
                    "描述 / Description": "Henan Province real-time air quality data / 河南省各城市实时空气质量数据",
                },
                "数据 / Data": records,
            }

            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(output, f, ensure_ascii=False, indent=2)

            logger.info(f"JSON saved / 数据已保存为 JSON: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Failed to save JSON / 保存 JSON 文件失败: {e}")
            return None

    def append_to_history(self, records: list[dict]) -> Optional[str]:
        """
        Append data to historical CSV file / 将数据追加到历史 CSV 文件中

        One history file per day, data is appended for trend tracking.
        每天仅保留一个历史文件，按日期追加，适合长期跟踪趋势。

        Args:
            records: List of air quality data records
                     空气质量数据记录列表

        Returns:
            File path on success, None on failure
            成功返回文件路径，失败返回 None
        """
        if not records:
            logger.warning("No data to save / 没有数据可保存")
            return None

        try:
            df_new = pd.DataFrame(records)
            # Add collection timestamp column / 添加采集时间戳列
            df_new["采集时间 / Collection Time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            today = datetime.now().strftime("%Y%m%d")
            filename = f"Henan_Air_Quality_History_{today}.csv"
            filepath = os.path.join(self.data_dir, filename)

            # If history file exists, append data / 如果历史文件已存在，追加数据
            if os.path.exists(filepath):
                df_old = pd.read_csv(filepath, encoding="utf-8-sig")
                df_all = pd.concat([df_old, df_new], ignore_index=True)
                df_all.to_csv(filepath, index=False, encoding="utf-8-sig")
                logger.info(
                    f"Data appended to history (total {len(df_all)} records) / "
                    f"数据已追加到历史文件（共 {len(df_all)} 条记录）: {filepath}"
                )
            else:
                df_new.to_csv(filepath, index=False, encoding="utf-8-sig")
                logger.info(f"New history file created / 已创建新的历史文件: {filepath}")

            return filepath

        except Exception as e:
            logger.error(f"Failed to append to history / 追加到历史文件失败: {e}")
            return None