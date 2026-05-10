<p align="center">
  <a href="#简体中文">简体中文</a> | 
  <a href="#繁體中文">繁體中文</a> | 
  <a href="#english">English</a>
</p>

---

<a name="简体中文"></a>

# ⚡ LoadForge

<p align="center">
  <strong>现代化终端HTTP负载测试与性能分析工具</strong>
</p>

<p align="center">
  <a href="#-项目介绍">项目介绍</a> •
  <a href="#-核心特性">核心特性</a> •
  <a href="#-快速开始">快速开始</a> •
  <a href="#-详细使用指南">详细使用指南</a> •
  <a href="#-设计思路">设计思路</a>
</p>

---

## 🎉 项目介绍

**LoadForge** 是一款专为开发者打造的现代化HTTP负载测试工具。它解决了传统负载测试工具（如Apache Bench、wrk）学习曲线陡峭、输出难以解读的痛点，提供**实时TUI仪表盘**、**全面的统计分析**和**多格式报告导出**功能。

### 🌟 自研差异化亮点

| 特性 | 传统工具 | LoadForge |
|------|----------|-----------|
| 实时可视化 | ❌ 无 | ✅ TUI实时仪表盘 |
| 响应时间分布 | ❌ 基础 | ✅ 完整分布图 |
| 报告格式 | ❌ 单一文本 | ✅ JSON/Markdown/CSV/HTML |
| 断言测试 | ❌ 不支持 | ✅ 内置断言框架 |
| 渐进式负载 | ❌ 不支持 | ✅ 多阶段压力测试 |

### 💡 灵感来源

本项目受现代API开发流程启发，旨在为开发者提供一个**开箱即用**、**结果直观**的负载测试解决方案。

---

## ✨ 核心特性

### 🚀 高性能测试引擎

- **并发请求执行** - 基于线程池的高效并发模型
- **渐进式负载** - 支持多阶段压力测试，自动识别系统瓶颈
- **可配置超时** - 灵活的请求超时与重试策略

### 📊 实时TUI仪表盘

- **进度追踪** - 实时显示测试进度与完成状态
- **响应时间监控** - 动态更新平均/最小/最大响应时间
- **成功率统计** - 即时显示成功/失败请求比例

### 📈 全面的统计分析

- **响应时间百分位** - P50/P90/P95/P99 完整统计
- **响应时间分布** - 直观的分布区间统计
- **状态码分布** - 2xx/3xx/4xx/5xx 分类统计
- **错误分析** - 自动分类错误类型

### 📄 多格式报告导出

- **JSON** - 机器可读，便于集成
- **Markdown** - 文档友好，适合分享
- **CSV** - 表格兼容，数据分析
- **HTML** - 可视化报告，一键生成

### ⚙️ 灵活配置

- **YAML/JSON配置文件** - 项目级配置管理
- **环境变量支持** - CI/CD友好
- **命令行参数** - 快速覆盖配置

---

## 🚀 快速开始

### 📋 环境要求

- Python **3.10+**
- pip 包管理器

### 📦 安装

```bash
# 使用 pip 安装
pip install loadforge

# 或从源码安装
git clone https://github.com/gitstq/loadforge.git
cd loadforge
pip install -e .
```

### 🎯 基本使用

```bash
# 快速测试 - 100个请求，10并发
loadforge run https://api.example.com

# 自定义参数
loadforge run https://api.example.com \
    --requests 1000 \
    --concurrency 50 \
    --timeout 30

# POST 请求测试
loadforge run https://api.example.com/users \
    --method POST \
    --json-body '{"name": "test"}' \
    --headers "Authorization: Bearer token"

# 生成HTML报告
loadforge run https://api.example.com \
    --output report.html \
    --format html
```

---

## 📖 详细使用指南

### 🔧 命令行参数

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--method` | `-m` | HTTP方法 | GET |
| `--requests` | `-n` | 总请求数 | 100 |
| `--concurrency` | `-c` | 并发数 | 10 |
| `--ramp-up` | `-r` | 爬升时间(秒) | 0 |
| `--timeout` | `-t` | 请求超时(秒) | 30 |
| `--headers` | `-H` | 自定义请求头 | - |
| `--body` | `-b` | 请求体 | - |
| `--json-body` | `-j` | JSON请求体 | - |
| `--output` | `-o` | 输出文件 | - |
| `--format` | `-f` | 输出格式 | json |
| `--stop-on-error` | - | 遇错停止 | false |

### 📝 配置文件

创建 `loadforge.yaml` 配置文件：

```yaml
# 请求设置
request:
  timeout: 30.0
  follow_redirects: true
  headers:
    User-Agent: "LoadForge/1.0.0"

# 负载测试设置
load_test:
  total_requests: 100
  concurrency: 10
  ramp_up_seconds: 0.0
  stop_on_error: false

# 输出设置
output:
  format: json
  save_results: true
  output_dir: ./loadforge_reports
  verbose: false
```

使用配置文件：

```bash
loadforge run https://api.example.com --config loadforge.yaml
```

### 📊 报告示例

**Markdown报告片段：**

```markdown
# 📊 LoadForge Test Report

**Generated:** 2026-05-10T12:00:00

## 📈 Summary

| Metric | Value |
|--------|-------|
| Total Requests | 1,000 |
| Successful | 980 (98.0%) |
| Failed | 20 |
| Duration | 15.23s |
| Requests/sec | 65.66 |
```

---

## 💡 设计思路与迭代规划

### 🎯 设计理念

1. **开发者优先** - 直观的命令行界面，符合开发者习惯
2. **结果导向** - 关注可操作的测试结果，而非原始数据
3. **轻量高效** - 最小依赖，快速启动，低资源占用

### 🔮 迭代规划

| 版本 | 功能 |
|------|------|
| v1.1 | WebSocket负载测试支持 |
| v1.2 | 测试脚本录制与回放 |
| v1.3 | 分布式测试支持 |
| v1.4 | 实时图表可视化 |
| v1.5 | CI/CD集成模板 |

### 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

---

## 📦 打包与部署指南

### 本地开发

```bash
# 克隆仓库
git clone https://github.com/gitstq/loadforge.git
cd loadforge

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 代码格式化
black loadforge
isort loadforge
```

### 构建发布

```bash
# 构建包
python -m build

# 上传到 PyPI
twine upload dist/*
```

---

## 📄 开源协议说明

本项目采用 **MIT License** 开源协议。

```
MIT License

Copyright (c) 2026 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

---

<a name="繁體中文"></a>

# ⚡ LoadForge

<p align="center">
  <strong>現代化終端HTTP負載測試與效能分析工具</strong>
</p>

<p align="center">
  <a href="#-專案介紹">專案介紹</a> •
  <a href="#-核心特性-1">核心特性</a> •
  <a href="#-快速開始-1">快速開始</a> •
  <a href="#-詳細使用指南-1">詳細使用指南</a>
</p>

---

## 🎉 專案介紹

**LoadForge** 是一款專為開發者打造的現代化HTTP負載測試工具。它解決了傳統負載測試工具（如Apache Bench、wrk）學習曲線陡峭、輸出難以解讀的痛點，提供**即時TUI儀表板**、**全面的統計分析**和**多格式報告匯出**功能。

### 🌟 自研差異化亮點

| 特性 | 傳統工具 | LoadForge |
|------|----------|-----------|
| 即時視覺化 | ❌ 無 | ✅ TUI即時儀表板 |
| 回應時間分佈 | ❌ 基礎 | ✅ 完整分佈圖 |
| 報告格式 | ❌ 單一文字 | ✅ JSON/Markdown/CSV/HTML |
| 斷言測試 | ❌ 不支援 | ✅ 內建斷言框架 |
| 漸進式負載 | ❌ 不支援 | ✅ 多階段壓力測試 |

### 💡 靈感來源

本專案受現代API開發流程啟發，旨在為開發者提供一個**開箱即用**、**結果直觀**的負載測試解決方案。

---

## ✨ 核心特性 <a name="-核心特性-1"></a>

### 🚀 高效能測試引擎

- **並行請求執行** - 基於執行緒池的高效並行模型
- **漸進式負載** - 支援多階段壓力測試，自動識別系統瓶頸
- **可設定逾時** - 彈性的請求逾時與重試策略

### 📊 即時TUI儀表板

- **進度追蹤** - 即時顯示測試進度與完成狀態
- **回應時間監控** - 動態更新平均/最小/最大回應時間
- **成功率統計** - 即時顯示成功/失敗請求比例

### 📈 全面的統計分析

- **回應時間百分位** - P50/P90/P95/P99 完整統計
- **回應時間分佈** - 直觀的分佈區間統計
- **狀態碼分佈** - 2xx/3xx/4xx/5xx 分類統計
- **錯誤分析** - 自動分類錯誤類型

### 📄 多格式報告匯出

- **JSON** - 機器可讀，便於整合
- **Markdown** - 文件友善，適合分享
- **CSV** - 表格相容，資料分析
- **HTML** - 視覺化報告，一鍵生成

---

## 🚀 快速開始 <a name="快速開始-1"></a>

### 📋 環境要求

- Python **3.10+**
- pip 套件管理器

### 📦 安裝

```bash
# 使用 pip 安裝
pip install loadforge

# 或從原始碼安裝
git clone https://github.com/gitstq/loadforge.git
cd loadforge
pip install -e .
```

### 🎯 基本使用

```bash
# 快速測試 - 100個請求，10並行
loadforge run https://api.example.com

# 自訂參數
loadforge run https://api.example.com \
    --requests 1000 \
    --concurrency 50 \
    --timeout 30

# POST 請求測試
loadforge run https://api.example.com/users \
    --method POST \
    --json-body '{"name": "test"}' \
    --headers "Authorization: Bearer token"

# 產生HTML報告
loadforge run https://api.example.com \
    --output report.html \
    --format html
```

---

## 📖 詳細使用指南 <a name="詳細使用指南-1"></a>

### 🔧 命令列參數

| 參數 | 簡寫 | 說明 | 預設值 |
|------|------|------|--------|
| `--method` | `-m` | HTTP方法 | GET |
| `--requests` | `-n` | 總請求數 | 100 |
| `--concurrency` | `-c` | 並行數 | 10 |
| `--ramp-up` | `-r` | 爬升時間(秒) | 0 |
| `--timeout` | `-t` | 請求逾時(秒) | 30 |
| `--headers` | `-H` | 自訂請求標頭 | - |
| `--body` | `-b` | 請求內容 | - |
| `--json-body` | `-j` | JSON請求內容 | - |
| `--output` | `-o` | 輸出檔案 | - |
| `--format` | `-f` | 輸出格式 | json |

### 📝 設定檔

建立 `loadforge.yaml` 設定檔：

```yaml
# 請求設定
request:
  timeout: 30.0
  follow_redirects: true
  headers:
    User-Agent: "LoadForge/1.0.0"

# 負載測試設定
load_test:
  total_requests: 100
  concurrency: 10
  ramp_up_seconds: 0.0
  stop_on_error: false

# 輸出設定
output:
  format: json
  save_results: true
  output_dir: ./loadforge_reports
  verbose: false
```

---

## 🤝 貢獻指南

歡迎提交 Issue 和 Pull Request！

1. Fork 本儲存庫
2. 建立特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 建立 Pull Request

---

## 📄 開源授權說明

本專案採用 **MIT License** 開源授權。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

---

<a name="english"></a>

# ⚡ LoadForge

<p align="center">
  <strong>Modern Terminal-Based HTTP Load Testing & Performance Analysis Tool</strong>
</p>

<p align="center">
  <a href="#-introduction">Introduction</a> •
  <a href="#-key-features">Key Features</a> •
  <a href="#-quick-start">Quick Start</a> •
  <a href="#-detailed-usage">Detailed Usage</a>
</p>

---

## 🎉 Introduction <a name="-introduction"></a>

**LoadForge** is a modern HTTP load testing tool designed for developers. It addresses the pain points of traditional load testing tools (like Apache Bench, wrk) with steep learning curves and hard-to-interpret outputs, providing **real-time TUI dashboard**, **comprehensive statistical analysis**, and **multi-format report export**.

### 🌟 Key Differentiators

| Feature | Traditional Tools | LoadForge |
|---------|-------------------|-----------|
| Real-time Visualization | ❌ None | ✅ TUI Live Dashboard |
| Response Time Distribution | ❌ Basic | ✅ Full Distribution |
| Report Formats | ❌ Plain Text | ✅ JSON/Markdown/CSV/HTML |
| Assertion Testing | ❌ Not Supported | ✅ Built-in Framework |
| Progressive Load | ❌ Not Supported | ✅ Multi-stage Testing |

### 💡 Inspiration

This project is inspired by modern API development workflows, aiming to provide developers with an **out-of-the-box**, **intuitive results** load testing solution.

---

## ✨ Key Features <a name="-key-features"></a>

### 🚀 High-Performance Testing Engine

- **Concurrent Request Execution** - Efficient thread-pool based concurrency model
- **Progressive Load** - Multi-stage stress testing with automatic bottleneck detection
- **Configurable Timeouts** - Flexible request timeout and retry strategies

### 📊 Real-time TUI Dashboard

- **Progress Tracking** - Real-time test progress and completion status
- **Response Time Monitoring** - Dynamic average/min/max response time updates
- **Success Rate Statistics** - Instant success/failure request ratio display

### 📈 Comprehensive Statistical Analysis

- **Response Time Percentiles** - Complete P50/P90/P95/P99 statistics
- **Response Time Distribution** - Intuitive distribution interval statistics
- **Status Code Distribution** - 2xx/3xx/4xx/5xx classification
- **Error Analysis** - Automatic error type categorization

### 📄 Multi-Format Report Export

- **JSON** - Machine-readable, easy integration
- **Markdown** - Documentation-friendly, shareable
- **CSV** - Spreadsheet-compatible, data analysis
- **HTML** - Visual reports, one-click generation

### ⚙️ Flexible Configuration

- **YAML/JSON Config Files** - Project-level configuration management
- **Environment Variable Support** - CI/CD friendly
- **Command-line Arguments** - Quick config overrides

---

## 🚀 Quick Start <a name="-quick-start"></a>

### 📋 Requirements

- Python **3.10+**
- pip package manager

### 📦 Installation

```bash
# Install via pip
pip install loadforge

# Or install from source
git clone https://github.com/gitstq/loadforge.git
cd loadforge
pip install -e .
```

### 🎯 Basic Usage

```bash
# Quick test - 100 requests, 10 concurrent
loadforge run https://api.example.com

# Custom parameters
loadforge run https://api.example.com \
    --requests 1000 \
    --concurrency 50 \
    --timeout 30

# POST request test
loadforge run https://api.example.com/users \
    --method POST \
    --json-body '{"name": "test"}' \
    --headers "Authorization: Bearer token"

# Generate HTML report
loadforge run https://api.example.com \
    --output report.html \
    --format html
```

---

## 📖 Detailed Usage <a name="-detailed-usage"></a>

### 🔧 Command-line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--method` | `-m` | HTTP method | GET |
| `--requests` | `-n` | Total requests | 100 |
| `--concurrency` | `-c` | Concurrency level | 10 |
| `--ramp-up` | `-r` | Ramp-up time (seconds) | 0 |
| `--timeout` | `-t` | Request timeout (seconds) | 30 |
| `--headers` | `-H` | Custom headers | - |
| `--body` | `-b` | Request body | - |
| `--json-body` | `-j` | JSON request body | - |
| `--output` | `-o` | Output file | - |
| `--format` | `-f` | Output format | json |
| `--stop-on-error` | - | Stop on first error | false |

### 📝 Configuration File

Create a `loadforge.yaml` configuration file:

```yaml
# Request settings
request:
  timeout: 30.0
  follow_redirects: true
  headers:
    User-Agent: "LoadForge/1.0.0"

# Load test settings
load_test:
  total_requests: 100
  concurrency: 10
  ramp_up_seconds: 0.0
  stop_on_error: false

# Output settings
output:
  format: json
  save_results: true
  output_dir: ./loadforge_reports
  verbose: false
```

Use configuration file:

```bash
loadforge run https://api.example.com --config loadforge.yaml
```

### 📊 Report Example

**Markdown Report Snippet:**

```markdown
# 📊 LoadForge Test Report

**Generated:** 2026-05-10T12:00:00

## 📈 Summary

| Metric | Value |
|--------|-------|
| Total Requests | 1,000 |
| Successful | 980 (98.0%) |
| Failed | 20 |
| Duration | 15.23s |
| Requests/sec | 65.66 |
```

---

## 💡 Design Philosophy & Roadmap

### 🎯 Design Principles

1. **Developer-First** - Intuitive CLI interface matching developer workflows
2. **Results-Oriented** - Focus on actionable test results, not raw data
3. **Lightweight & Efficient** - Minimal dependencies, fast startup, low resource usage

### 🔮 Roadmap

| Version | Features |
|---------|----------|
| v1.1 | WebSocket load testing support |
| v1.2 | Test script recording & playback |
| v1.3 | Distributed testing support |
| v1.4 | Real-time chart visualization |
| v1.5 | CI/CD integration templates |

### 🤝 Contributing

Issues and Pull Requests are welcome!

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Create a Pull Request

---

## 📦 Build & Deployment

### Local Development

```bash
# Clone repository
git clone https://github.com/gitstq/loadforge.git
cd loadforge

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate  # Windows

# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black loadforge
isort loadforge
```

### Build for Release

```bash
# Build package
python -m build

# Upload to PyPI
twine upload dist/*
```

---

## 📄 License

This project is licensed under the **MIT License**.

```
MIT License

Copyright (c) 2026 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
