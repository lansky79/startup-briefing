# 创业情报简报系统

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Kiro CLI](https://img.shields.io/badge/Kiro_CLI-compatible-purple?logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJ3aGl0ZSI+PHBhdGggZD0iTTEyIDJMMiA3bDEwIDUgMTAtNS0xMC01ek0yIDE3bDEwIDUgMTAtNS0xMC01LTEwIDV6TTIgMTJsMTAgNSAxMC01LTEwLTUtMTAgNXoiLz48L3N2Zz4=)](https://kiro.dev)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-skill_ready-orange?logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJ3aGl0ZSI+PGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iMTAiLz48L3N2Zz4=)](https://github.com/openclaw/openclaw)
[![ACP Bridge](https://img.shields.io/badge/ACP_Bridge-integrated-red)](https://github.com/aws-samples/sample-acp-bridge)
[![Data Sources](https://img.shields.io/badge/Data_Sources-6+-brightgreen)](#数据源)

从多个数据源自动拉取创业相关情报，生成每日简报、分析报告和展望建议。

## 数据源

| 来源 | 认证 | 说明 |
|------|------|------|
| Hacker News | 无需 | 热帖、Show HN、Ask HN、关键词搜索、热门评论 |
| GitHub | 可选 Token | 按关键词搜索趋势仓库 |
| arXiv | 无需 | 前沿论文追踪（接近产品化的研究） |
| RSS | 无需 | TechCrunch、YC、Product Hunt 等 |
| Reddit | 需 API Key | r/Entrepreneur、r/startups（可选） |
| World Bank | 无需 | 全球宏观经济指标 |

## 三个核心功能

| 功能 | 脚本 | 说明 |
|------|------|------|
| 生成简报 | `briefing.py` | 拉取数据源，生成 .md + .html |
| 分析简报 | `analyst.py` | 读取最新简报，筛选 TOP5、趋势信号、行动建议 |
| 展望建议 | `advisor.py` | 基于分析结果，给出可借鉴方向和资源缺口 |

## 安装

```bash
pip install -r requirements.txt
```

## 配置

### 1. 环境变量（API Key）

```bash
# 创建 key 存放目录（不在项目目录内，不会入 git）
mkdir -p ~/.config/startup-briefing
cp .env.example ~/.config/startup-briefing/.env
chmod 600 ~/.config/startup-briefing/.env

# 编辑填入你的 API Key
vi ~/.config/startup-briefing/.env
```

> ⚠️ API Key 不要放在项目目录里。`.env.example` 只是模板，实际 key 存在 `~/.config/startup-briefing/.env`。

### 2. 自定义配置

编辑 `config.py`：
- `BRIEFING_TITLE` — 简报标题
- `HN_KEYWORDS` — HN 搜索关键词
- `GITHUB_SEARCH_QUERIES` — GitHub 搜索条件
- `ARXIV_KEYWORDS` — arXiv 论文追踪关键词
- `RSS_FEEDS` — RSS 订阅源
- `OUTPUT_FILE` — 输出文件名模板（支持 `{datetime}` 变量）

### 3. 用户偏好

编辑 `USER.md` 设置你的关注方向和偏好，分析师和展望顾问会据此筛选和推荐。

## 运行

```bash
# 生成简报
python briefing.py

# 分析最新简报
python analyst.py

# 生成展望建议（可附加额外背景）
python advisor.py
python advisor.py "我正在做一个 AI 代码审查工具"
```

简报输出到当前目录，文件名如 `创业情报日报_20260329_1258.md` + `.html`。

## 测试

```bash
python -m unittest test_briefing.py -v
```

## 文件结构

```
├── briefing.py          # 简报生成
├── analyst.py           # 简报分析
├── advisor.py           # 展望建议
├── config.py            # 数据源和关键词配置
├── USER.md              # 用户偏好（分析/展望依据）
├── test_briefing.py     # 单元测试
├── requirements.txt     # Python 依赖
├── .env.example         # 环境变量模板（不含实际 key）
├── API_KEYS.md          # API 资源清单（不含实际 key）
├── ASSETS.md            # 数字资产清单
├── configs/             # 各组件配置备份
└── output/              # 简报产出（不入 git）
```

## 配合 ACP Bridge / QClaw 使用

本项目可通过 ACP Bridge 暴露给 QClaw（OpenClaw）调用：

| QClaw 指令 | 执行 |
|---|---|
| "生成简报" | `python briefing.py` |
| "分析简报" | `python analyst.py` |
| "展望建议" | `python advisor.py` |

详见 `configs/acp-bridge.yaml` 和 `ASSETS.md`。
