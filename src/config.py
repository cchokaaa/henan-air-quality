"""
Configuration Module - Henan cities list, API config, etc.
配置模块 - 包含河南省城市列表、API 配置等
"""

# ============================================================
# Henan Province City List (Prefecture-level cities + Jiyuan)
# Using WAQI (aqicn.org) API recognizable English city names (pinyin)
# 河南省城市列表（地级市 + 省直辖县级市）
# 使用 WAQI (aqicn.org) API 可识别的英文城市名（拼音）
# ============================================================
HENAN_CITIES = {
    "郑州": "zhengzhou",
    "开封": "kaifeng",
    "洛阳": "luoyang",
    "平顶山": "pingdingshan",
    "安阳": "anyang",
    "鹤壁": "hebi",
    "新乡": "xinxiang",
    "焦作": "jiaozuo",
    "濮阳": "puyang",
    "许昌": "xuchang",
    "漯河": "luohe",
    "三门峡": "sammenxia",
    "南阳": "nanyang",
    "商丘": "shangqiu",
    "信阳": "xinyang",
    "周口": "zhoukou",
    "驻马店": "zhumadian",
    "济源": "jiyuan",
}

# WAQI API base URL
# WAQI API 基础地址
WAQI_API_BASE_URL = "https://api.waqi.info/feed"

# Request timeout in seconds
# 请求超时时间（秒）
REQUEST_TIMEOUT = 15

# Request interval in seconds, to avoid rate limiting
# 请求间隔时间（秒），防止触发限流
REQUEST_INTERVAL = 2.0

# Data file save directory (relative to project root)
# 数据文件保存目录（相对于项目根目录）
DATA_DIR = "data"

# Maximum retry attempts per city
# 每次爬取最多重试次数
MAX_RETRIES = 3