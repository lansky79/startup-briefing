# 创业情报每日简报生成器

从多个数据源自动拉取创业相关情报，生成每日简报。

## 数据源

| 来源 | 认证 | 说明 |
|------|------|------|
| Hacker News | 无需 | 热帖、Show HN、Ask HN、关键词搜索 |
| GitHub | 可选 Token | 按关键词搜索趋势仓库 |
| SEC EDGAR | 无需 | 上市公司近30天 filing |
| RSS | 无需 | TechCrunch、YC、Lobsters、dev.to 等 |
| Reddit | 需 API Key | r/Entrepreneur、r/startups 热帖 |
| World Bank | 无需 | 全球宏观经济指标 |

## 安装

```bash
pip install -r requirements.txt
```

## 配置

1. 复制环境变量模板：
```bash
cp .env.example .env
```

2. 按需填写 API Key（不填也能运行，对应数据源会跳过）

3. 编辑 `config.py` 自定义：
   - `HN_KEYWORDS` — HN 搜索关键词
   - `GITHUB_SEARCH_QUERIES` — GitHub 搜索条件
   - `SEC_TICKERS` — 关注的公司
   - `RSS_FEEDS` — RSS 订阅源
   - `OUTPUT_FILE` — 输出文件路径（留空则只打印到控制台）

## 运行

```bash
python briefing.py
```

简报会输出到控制台，同时保存到 `briefing.md`（可在 config.py 中修改）。

## 测试

```bash
python -m unittest test_briefing.py -v
```

## 文件结构

```
├── briefing.py        # 主程序
├── config.py          # 配置（关键词、数据源、输出选项）
├── test_briefing.py   # 单元测试
├── requirements.txt   # Python 依赖
├── .env.example       # 环境变量模板
└── briefing.md        # 生成的简报（运行后产生）
```
