# 🌍 河南省空气质量数据采集工具 / Henan Air Quality Data Collector

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

---

## 📖 项目简介 / Introduction

**中文**：本项目用于采集河南省各城市的实时空气质量数据（AQI），通过调用 [WAQI (World Air Quality Index)](https://aqicn.org/) 的免费 API，获取包括 **PM2.5、PM10、O₃、NO₂、SO₂、CO** 等多项污染物的实时浓度值，并将结果保存为 **CSV** 和 **JSON** 格式，方便后续分析和可视化。

**English**: This project collects real-time air quality data (AQI) for cities in Henan Province, China. It uses the free [WAQI (World Air Quality Index)](https://aqicn.org/) API to retrieve pollutant concentrations including **PM2.5, PM10, O₃, NO₂, SO₂, CO**, and saves the results in **CSV** and **JSON** formats for further analysis and visualization.

---

## 🗺️ 覆盖城市 / Covered Cities

覆盖河南省 **18 个城市**（17 个地级市 + 1 个省直辖县级市）：

| 城市 City | 城市 City | 城市 City |
|----------|----------|----------|
| 郑州 Zhengzhou | 开封 Kaifeng | 洛阳 Luoyang |
| 平顶山 Pingdingshan | 安阳 Anyang | 鹤壁 Hebi |
| 新乡 Xinxiang | 焦作 Jiaozuo | 濮阳 Puyang |
| 许昌 Xuchang | 漯河 Luohe | 三门峡 Sanmenxia |
| 南阳 Nanyang | 商丘 Shangqiu | 信阳 Xinyang |
| 周口 Zhoukou | 驻马店 Zhumadian | 济源 Jiyuan |

---

## 🚀 快速开始 / Quick Start

### 前置条件 / Prerequisites

- Python 3.8+
- 免费获取 WAQI Token：https://aqicn.org/api/
- Free WAQI API Token: https://aqicn.org/api/

---

## 📋 本地操作步骤 / Local Setup Guide

### 第 1 步：打开 VS Code
把 `henan-air-quality` 文件夹拖进 VS Code

**Step 1: Open VS Code**
Drag the `henan-air-quality` folder into VS Code.

### 第 2 步：打开终端
按 **Ctrl + `**（键盘左上角，ESC 下面那个键）

**Step 2: Open Terminal**
Press **Ctrl + `** (the backtick key next to ESC).

### 第 3 步：创建虚拟环境

```powershell
python -m venv .venv
```

**Step 3: Create Virtual Environment**

> 成功后在左侧会出现 `.venv` 文件夹 ✅

### 第 4 步：解除 PowerShell 限制（只需做一次）

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

按 **Y** 回车确认。

**Step 4: Bypass PowerShell Restriction (one-time only)**

Press **Y** and Enter to confirm.

### 第 5 步：激活虚拟环境

```powershell
.\.venv\Scripts\Activate.ps1
```

看到前面出现 **`(.venv)`** 就成功了 ✅

**Step 5: Activate Virtual Environment**

You should see **`(.venv)`** appear at the beginning of the prompt ✅

### 第 6 步：安装依赖

```powershell
pip install -r requirements.txt
```

看到 `Successfully installed requests, pandas` 等字样 ✅

**Step 6: Install Dependencies**

Wait for `Successfully installed ...` ✅

### 第 7 步：运行单元测试

```powershell
python tests\test_core.py
```

预期输出 / Expected output:
```
✅ test_aqi_to_level 通过
✅ test_parse_response 通过
✅ test_city_count 通过
...

🎉 所有测试通过！
```

**Step 7: Run Unit Tests**

### 第 8 步：采集数据 🎉

```powershell
python main.py --token 你的Token
```

**Step 8: Start Collecting Data 🎉**

预期输出 / Expected output:
```
🌍 河南省空气质量数据采集工具
📊 目标城市: 18 个
🔑 API Token: ******
--------------------------------------------------
[郑州] 获取成功 | AQI: 95 | PM2.5: 95.0 | 等级: 良
...
============================================================
              河南省实时空气质量排行
============================================================
排名   城市     AQI    等级
1    南阳     25     优
2    信阳     46     优
...
============================================================
采集完成！成功: 13 个, 失败: 5 个
✅ data/河南省空气质量_xxx.csv
✅ data/河南省空气质量_xxx.json
```

### 第 9 步：查看结果
打开 VS Code 左侧的 `data` 文件夹，双击 `.csv` 文件用 Excel 打开。

**Step 9: View Results**
Open the `data` folder in VS Code sidebar, double-click the `.csv` file to open in Excel.

---

## 🔧 其他运行方式 / Other Run Options

**环境变量传 Token / Use environment variable:**
```bash
export WAQI_API_TOKEN=YOUR_TOKEN
python main.py
```

**仅保存 CSV / CSV only:**
```bash
python main.py --token xxxxx --format csv
```

**详细日志 / Verbose mode:**
```bash
python main.py --token xxxxx --verbose
```

---

## 📊 输出示例 / Sample Output

### 终端展示 / Console Display

```
🌍 河南省空气质量数据采集工具
📊 目标城市: 18 个
🔑 API Token: abcdef******
--------------------------------------------------
开始批量采集 18 个城市的空气质量数据...
============================================================
[郑州] 获取成功 | AQI: 65 | PM2.5: 35.2 | 等级: 良
[洛阳] 获取成功 | AQI: 82 | PM2.5: 42.1 | 等级: 良
...
============================================================
采集完成！成功: 18 个城市, 失败: 0 个城市

============================================================
            河南省实时空气质量排行
============================================================
排名 城市    AQI   等级        PM2.5    首要污染物
------------------------------------------------------------
1    信阳    45    优          28.3      -
2    南阳    52    良          30.1      PM2.5
...
============================================================
共 18 个城市 | 数据来源: aqicn.org (WAQI)
============================================================
```

### 数据文件 / Data Files

```
data/
├── 河南省空气质量_20250101_143000.csv    # CSV 格式
├── 河南省空气质量_20250101_143000.json   # JSON 格式
└── 河南省空气质量_历史_20250101.csv       # 历史累计（可选）
```

**CSV 字段说明 / CSV Fields**:

| 字段 Field | 说明 Description | 单位 Unit |
|-----------|----------------|----------|
| 城市 | City name | - |
| AQI | Air Quality Index | - |
| 质量等级 | Quality level (优/良/轻度污染...) | - |
| 首要污染物 | Primary pollutant | - |
| PM2.5 | Fine particulate matter | μg/m³ |
| PM10 | Inhalable particles | μg/m³ |
| O₃ | Ozone | μg/m³ |
| NO₂ | Nitrogen dioxide | μg/m³ |
| SO₂ | Sulfur dioxide | μg/m³ |
| CO | Carbon monoxide | mg/m³ |
| 温度 | Temperature | °C |
| 湿度 | Humidity | % |
| 风速 | Wind speed | m/s |

---

## 📁 项目结构 / Project Structure

```
henan-air-quality/
├── main.py              # 主入口 / Main entry point
├── requirements.txt     # 依赖列表 / Dependencies
├── LICENSE              # MIT 开源许可证 / MIT License
├── README.md            # 本文件 / This file
├── src/                 # 源代码 / Source code
│   ├── __init__.py
│   ├── config.py        # 配置（城市列表、API 参数）/ Configuration
│   ├── crawler.py       # 爬虫核心逻辑 / Crawler core
│   ├── data_saver.py    # 数据保存模块 / Data saver
│   └── utils.py         # 工具函数 / Utilities
├── data/                # 数据输出目录 / Data output
└── config/              # 配置文件目录 / Config files
```

---

## 🔧 技术栈 / Tech Stack

- **Python**: 3.8+
- **HTTP 请求**: [Requests](https://requests.readthedocs.io/)
- **数据处理**: [Pandas](https://pandas.pydata.org/)
- **数据源**: [WAQI API (aqicn.org)](https://aqicn.org/api/)

---

## 📜 数据来源声明 / Data Source Attribution

本工具使用的空气质量数据来源于 [World Air Quality Index (WAQI) Project](https://aqicn.org/)，数据版权归原始数据提供方所有。WAQI 项目聚合了来自各国环保部门及监测站的数据，为用户提供全球空气质量信息。

This tool uses air quality data from the [World Air Quality Index (WAQI) Project](https://aqicn.org/). Data copyright belongs to the original data providers. The WAQI project aggregates data from environmental protection agencies and monitoring stations worldwide.

---

## 📄 许可证 / License

本项目采用 **MIT License** 开源，详情请参阅 [LICENSE](LICENSE) 文件。

This project is open-sourced under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

## 🤝 贡献指南 / Contributing

欢迎提交 Issue 和 Pull Request！如有任何问题，请先查看已有 Issues。

Contributions are welcome! Please feel free to submit Issues and Pull Requests.

---

## ⚠️ 免责声明 / Disclaimer

本项目仅供学习和研究使用。数据来自公开 API，请遵守 WAQI 服务条款，不要频繁请求以免触发限流。

This project is for educational and research purposes only. Data comes from public APIs. Please comply with WAQI's terms of service and avoid excessive requests to prevent rate limiting.