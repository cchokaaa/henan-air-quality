"""
Unit Tests - Test core logic including AQI level conversion, data parsing, city list, data saving
单元测试 - 测试核心逻辑：AQI等级转换、数据解析、城市列表、数据保存等

How to run / 运行方式:
    python -m pytest tests/ -v       (with pytest / 使用 pytest)
    python tests/test_core.py         (direct run / 直接运行)
"""

from __future__ import annotations

import json
import sys
import os
import tempfile

# Add project root to Python path / 将项目根目录添加到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.crawler import AirQualityCrawler
from src.config import HENAN_CITIES, WAQI_API_BASE_URL
from src.data_saver import DataSaver


def test_aqi_to_level():
    """
    Test AQI level conversion / 测试 AQI 等级转换

    Tests the boundary conditions for each level:
    测试每个等级的边界值：
        - AQI 0-50   → Excellent / 优
        - AQI 51-100 → Good / 良
        - AQI 101-150 → Lightly Polluted / 轻度污染
        - etc.
    """
    crawler = AirQualityCrawler("test")

    # Boundary testing / 边界值测试
    assert "优 / Excellent" in crawler._aqi_to_level(30)
    assert "良 / Good" in crawler._aqi_to_level(75)
    assert "轻度污染 / Lightly Polluted" in crawler._aqi_to_level(120)
    assert "中度污染 / Moderately Polluted" in crawler._aqi_to_level(180)
    assert "重度污染 / Heavily Polluted" in crawler._aqi_to_level(250)
    assert "严重污染 / Severely Polluted" in crawler._aqi_to_level(350)

    # Edge cases / 边界情况
    assert "优 / Excellent" in crawler._aqi_to_level(0)
    assert "优 / Excellent" in crawler._aqi_to_level(50)
    assert "良 / Good" in crawler._aqi_to_level(51)

    # None handling / 空值处理
    assert "无数据 / No Data" in crawler._aqi_to_level(None)
    assert "无数据 / No Data" in crawler._aqi_to_level("-")

    print("✅ test_aqi_to_level passed / 通过")


def test_parse_response():
    """
    Test API response parsing / 测试 API 响应数据解析

    Validates that mock API response data is correctly parsed.
    验证模拟的 API 返回数据能被正确解析。
    """
    crawler = AirQualityCrawler("test")

    # Mock API response / 模拟 API 返回数据
    mock_response = {
        "aqi": 85,
        "dominentpol": "pm25",
        "iaqi": {
            "pm25": {"v": 42.5},
            "pm10": {"v": 68.3},
            "o3": {"v": 55.0},
            "no2": {"v": 25.0},
            "so2": {"v": 8.0},
            "co": {"v": 1.2},
            "t": {"v": 22.5},
            "h": {"v": 65.0},
            "w": {"v": 3.2},
            "p": {"v": 1013.5},
        },
        "city": {"geo": [34.758, 113.651]},
        "time": {"s": "2025-06-08 14:00:00"},
    }

    result = crawler._parse_response("Zhengzhou / 郑州", mock_response)

    # Validate basic fields / 验证基本字段
    assert result["城市"] == "Zhengzhou / 郑州"
    assert result["AQI"] == 85
    assert "良 / Good" in result["质量等级"]
    assert result["首要污染物"] == "pm25"
    assert result["PM2.5"] == 42.5
    assert result["温度"] == 22.5
    assert result["纬度"] == 34.758

    print("✅ test_parse_response passed / 通过")


def test_city_count():
    """
    Test city list integrity / 测试城市列表完整性

    Henan Province has 17 prefecture-level cities + 1 province-administered city (Jiyuan).
    河南省有 17 个地级市 + 1 个省直辖县级市（济源）。
    """
    expected_count = 18
    actual_count = len(HENAN_CITIES)

    assert actual_count == expected_count, (
        f"Expected / 预期 {expected_count} cities, got / 实际 {actual_count}"
    )

    # Check key cities / 检查关键城市
    key_cities = ["郑州", "洛阳", "开封", "南阳"]
    for city in key_cities:
        assert city in HENAN_CITIES, f"Missing key city / 缺少关键城市: {city}"

    print(f"✅ test_city_count passed / 通过 (Total {actual_count} cities / 共 {actual_count} 个城市)")


def test_data_saver_init():
    """
    Test DataSaver initialization / 测试 DataSaver 初始化

    Verifies the data directory is correctly created.
    验证数据目录是否正确创建。
    """
    with tempfile.TemporaryDirectory() as tmp_dir:
        saver = DataSaver(data_dir=tmp_dir)
        assert os.path.isdir(tmp_dir)
        # Save CSV / 保存 CSV
        test_data = [
            {
                "城市": "TestCity / 测试城市",
                "AQI": 42,
                "质量等级": "良 / Good",
                "首要污染物": "pm25",
                "PM2.5": 18.5,
            }
        ]
        csv_path = saver.save_as_csv(test_data)
        assert csv_path is not None
        assert os.path.isfile(csv_path)
        assert csv_path.endswith(".csv")

        # Save JSON / 保存 JSON
        json_path = saver.save_as_json(test_data)
        assert json_path is not None
        assert os.path.isfile(json_path)
        assert json_path.endswith(".json")

    print("✅ test_data_saver_init passed / 通过")


def test_empty_data_save():
    """
    Test saving empty data (should not raise errors)
    测试空数据保存（不应抛出异常）
    """
    with tempfile.TemporaryDirectory() as tmp_dir:
        saver = DataSaver(data_dir=tmp_dir)

        # Should return None for empty data / 空数据应返回 None
        assert saver.save_as_csv([]) is None
        assert saver.save_as_json([]) is None

    print("✅ test_empty_data_save passed / 通过")


if __name__ == "__main__":
    print(f"\n{'='*50}")
    print(f"Running unit tests / 正在运行单元测试...")
    print(f"{'='*50}\n")

    test_aqi_to_level()
    test_parse_response()
    test_city_count()
    test_data_saver_init()
    test_empty_data_save()

    print(f"\n{'='*50}")
    print(f"🎉 All tests passed! / 所有测试通过！")
    print(f"{'='*50}\n")