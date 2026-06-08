"""
Crawler Core Module - Fetch air quality data via WAQI (aqicn.org) API
爬虫核心模块 - 通过 WAQI (aqicn.org) API 获取空气质量数据

Data Source Description / 数据源说明：
- Uses the free API from the World Air Quality Index Project
- 使用全球空气质量指数项目的免费 API
- API: https://api.waqi.info/feed/{city}/?token={token}
- Free token registration: https://aqicn.org/api/
"""

from __future__ import annotations

import time
import logging
from typing import Optional

import requests

from src.config import (
    WAQI_API_BASE_URL,
    REQUEST_TIMEOUT,
    REQUEST_INTERVAL,
    MAX_RETRIES,
)

# Configure logging / 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class AirQualityCrawler:
    """
    Air Quality Data Crawler
    空气质量数据爬虫

    Fetches real-time air quality data for specified cities via WAQI API,
    including AQI, PM2.5, PM10, O₃, NO₂, SO₂, CO and other indicators.
    通过 WAQI API 获取指定城市的实时空气质量数据，
    包含 AQI、PM2.5、PM10、O₃、NO₂、SO₂、CO 等指标。
    """

    def __init__(self, api_token: str):
        """
        Initialize the crawler / 初始化爬虫

        Args:
            api_token: WAQI API access token (free from https://aqicn.org/api/)
                       WAQI API 的访问令牌（从 https://aqicn.org/api/ 免费获取）
        """
        self.api_token = api_token
        self.last_request_time = 0.0  # Timestamp of last request for rate limiting / 上次请求时间，用于限流

    def _rate_limit(self):
        """
        Rate limiting to avoid triggering API throttling
        请求频率控制，避免触发 API 限流
        """
        elapsed = time.time() - self.last_request_time
        if elapsed < REQUEST_INTERVAL:
            wait_time = REQUEST_INTERVAL - elapsed
            logger.debug(f"Rate limit: waiting {wait_time:.1f}s / 频率控制：等待 {wait_time:.1f} 秒...")
            time.sleep(wait_time)
        self.last_request_time = time.time()

    def fetch_city_data(self, city_name_cn: str, city_name_en: str) -> Optional[dict]:
        """
        Fetch air quality data for a single city
        获取单个城市的空气质量数据

        Args:
            city_name_cn: City name in Chinese (e.g. "郑州")
                          城市中文名（如 "郑州"）
            city_name_en: City name in English/pinyin (e.g. "zhengzhou")
                          城市英文名/拼音（如 "zhengzhou"）

        Returns:
            Dict with air quality data on success, None on failure
            成功返回包含空气质量的字典，失败返回 None
        """
        url = f"{WAQI_API_BASE_URL}/{city_name_en}/?token={self.api_token}"

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                self._rate_limit()
                logger.info(
                    f"[{city_name_cn}] Fetching data (attempt {attempt}) / "
                    f"正在获取数据（第 {attempt} 次尝试）..."
                )
                response = requests.get(url, timeout=REQUEST_TIMEOUT)
                response.raise_for_status()  # Raises exception for non-2xx status codes / 非 2xx 状态码会抛出异常

                data = response.json()

                # Check API response status / 检查 API 返回状态
                if data.get("status") != "ok":
                    error_msg = data.get("data", "Unknown error / 未知错误")
                    logger.warning(
                        f"[{city_name_cn}] API returned error / API 返回异常: {error_msg}"
                    )
                    return None

                # Parse the returned data / 解析返回的数据
                raw = data.get("data", {})
                if not raw or raw.get("aqi") == "-" or raw.get("aqi") is None:
                    logger.warning(f"[{city_name_cn}] AQI data unavailable / AQI 数据不可用")
                    return None

                # Extract and normalize results / 提取并标准化结果
                result = self._parse_response(city_name_cn, raw)
                logger.info(
                    f"[{city_name_cn}] Success / 获取成功 | AQI: {result['AQI']} | "
                    f"PM2.5: {result['PM2.5']} | Level / 等级: {result['质量等级']}"
                )
                return result

            except requests.exceptions.Timeout:
                logger.warning(
                    f"[{city_name_cn}] Request timeout, retrying / 请求超时，重试中..."
                )
            except requests.exceptions.ConnectionError:
                logger.warning(
                    f"[{city_name_cn}] Connection failed, retrying / 连接失败，重试中..."
                )
            except requests.exceptions.HTTPError as e:
                logger.error(
                    f"[{city_name_cn}] HTTP error / HTTP 错误: {e}"
                )
                # HTTP errors (e.g. 401/403) don't make sense to retry
                # HTTP 错误（如 401/403）重试也无意义，直接退出
                return None
            except Exception as e:
                logger.error(
                    f"[{city_name_cn}] Unknown error / 未知错误: {e}"
                )
                return None

            # Wait before retry / 重试前等待
            if attempt < MAX_RETRIES:
                time.sleep(REQUEST_INTERVAL * attempt)

        logger.error(
            f"[{city_name_cn}] Exceeded max retries, giving up / 超过最大重试次数，放弃"
        )
        return None

    def _parse_response(self, city_name_cn: str, raw: dict) -> dict:
        """
        Parse raw WAQI API response, extract key indicators
        解析 WAQI API 返回的原始数据，提取关键指标

        Args:
            city_name_cn: City name in Chinese / 城市中文名
            raw: The "data" field content from API response / API 返回的 data 字段内容

        Returns:
            Standardized air quality data dict / 标准化后的空气质量数据字典
        """
        iaqi = raw.get("iaqi", {})  # Individual air quality index for each pollutant / 各项污染物的实时指数

        # Helper function to safely get pollutant values / 安全获取污染物数值的辅助函数
        def get_pollutant(name: str) -> float:
            """Get pollutant value from iaqi, returns -1.0 if not available
               从 iaqi 中提取污染物数值，不存在则返回 -1.0"""
            item = iaqi.get(name, {})
            val = item.get("v")
            if val is not None:
                return float(val)
            return -1.0

        # Get city basic info (latitude, longitude) / 获取城市基本信息（经纬度）
        city_info = raw.get("city", {})
        geo = city_info.get("geo", [])
        lat = geo[0] if len(geo) > 0 else None
        lng = geo[1] if len(geo) > 1 else None

        # Get update time / 提取更新时间
        time_info = raw.get("time", {})
        update_time = time_info.get("s", "")  # ISO format time string / ISO 格式时间字符串

        # Get AQI value and dominant pollutant / 获取 AQI 值和首要污染物
        aqi = raw.get("aqi")
        dominant_pol = raw.get("dominentpol", "")

        # Convert AQI value to level / 将 AQI 数值转为等级
        quality_level = self._aqi_to_level(aqi)

        return {
            "城市": city_name_cn,                          # City name in Chinese / 城市中文名
            "AQI": int(aqi) if aqi else -1,                # Air Quality Index / 空气质量指数
            "质量等级": quality_level,                      # Air quality level / 空气质量等级
            "首要污染物": dominant_pol if dominant_pol else "无",  # Dominant pollutant / 首要污染物
            "PM2.5": get_pollutant("pm25"),                 # Fine particulate matter (μg/m³) / 细颗粒物
            "PM10": get_pollutant("pm10"),                  # Inhalable particles (μg/m³) / 可吸入颗粒物
            "O₃": get_pollutant("o3"),                      # Ozone (μg/m³) / 臭氧
            "NO₂": get_pollutant("no2"),                    # Nitrogen dioxide (μg/m³) / 二氧化氮
            "SO₂": get_pollutant("so2"),                    # Sulfur dioxide (μg/m³) / 二氧化硫
            "CO": get_pollutant("co"),                      # Carbon monoxide (mg/m³) / 一氧化碳
            "温度": get_pollutant("t"),                     # Temperature (°C) / 温度
            "湿度": get_pollutant("h"),                     # Humidity (%) / 湿度
            "风速": get_pollutant("w"),                     # Wind speed (m/s) / 风速
            "气压": get_pollutant("p"),                     # Pressure (hPa) / 气压
            "纬度": lat,                                    # Latitude / 纬度
            "经度": lng,                                    # Longitude / 经度
            "数据时间": update_time,                         # Data update time / 数据更新时间
        }

    @staticmethod
    def _aqi_to_level(aqi) -> str:
        """
        Convert AQI numeric value to air quality level
        将 AQI 数值转换为空气质量等级

        Standard basis: HJ 633-2012 Technical Regulation on Ambient Air Quality Index
        标准依据：《环境空气质量指数（AQI）技术规定》（HJ 633-2012）

        AQI Range / 范围  |  Level / 等级
        0-50             |  Excellent / 优
        51-100           |  Good / 良
        101-150          |  Lightly Polluted / 轻度污染
        151-200          |  Moderately Polluted / 中度污染
        201-300          |  Heavily Polluted / 重度污染
        300+             |  Severely Polluted / 严重污染
        """
        if aqi is None or aqi == "-":
            return "无数据 / No Data"
        aqi = float(aqi)
        if aqi <= 50:
            return "优 / Excellent"
        elif aqi <= 100:
            return "良 / Good"
        elif aqi <= 150:
            return "轻度污染 / Lightly Polluted"
        elif aqi <= 200:
            return "中度污染 / Moderately Polluted"
        elif aqi <= 300:
            return "重度污染 / Heavily Polluted"
        else:
            return "严重污染 / Severely Polluted"

    def fetch_all_cities(self, city_dict: dict) -> list[dict]:
        """
        Batch fetch air quality data for multiple cities
        批量获取多个城市的空气质量数据

        Args:
            city_dict: City name dict in format {Chinese_name: English_name/pinyin}
                       城市名字典，格式 {中文名: 英文名/拼音}

        Returns:
            List of air quality data for all cities
            所有城市空气质量数据的列表
        """
        results = []
        success_count = 0
        fail_count = 0

        logger.info(
            f"Starting batch collection for {len(city_dict)} cities / "
            f"开始批量采集 {len(city_dict)} 个城市的空气质量数据..."
        )
        print("=" * 60)

        for city_cn, city_en in city_dict.items():
            data = self.fetch_city_data(city_cn, city_en)
            if data:
                results.append(data)
                success_count += 1
            else:
                fail_count += 1
                logger.warning(f"[{city_cn}] Collection failed / 采集失败")

        print("=" * 60)
        logger.info(
            f"Collection complete! / 采集完成！"
            f" Success / 成功: {success_count}, Failed / 失败: {fail_count}"
        )
        return results