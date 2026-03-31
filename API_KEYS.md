# API Key 资源清单

**⚠️ 此文件只记录"有什么 key"，不记录 key 的值。**
**实际 key 存放在 ~/.config/startup-briefing/.env（不入 git）**

## 已有的 Key

| 服务 | 用途 | 状态 | 获取方式 |
|---|---|---|---|
| Tavily | 网页搜索、内容提取、爬站 | ✅ 已有 | tavily.com |

## 待申请的 Key

| 服务 | 用途 | 费用 | 获取方式 |
|---|---|---|---|
| ScrapeCreators | Reddit 评论 + TikTok + Instagram | 免费 100 次 | scrapecreators.com |
| Exa | 语义网页搜索 | 免费 1000 次/月 | exa.ai |
| Brave Search | 网页搜索 | 免费 2000 次/月 | brave.com/search/api |

## Key 存放位置

所有 key 统一存放在：
```
~/.config/startup-briefing/.env
```

格式：
```
TAVILY_API_KEY=tvly-xxx
SCRAPECREATORS_API_KEY=xxx
EXA_API_KEY=xxx
BRAVE_API_KEY=xxx
```

## 配置文件引用关系

| 组件 | 配置文件 | 需要哪些 key |
|---|---|---|
| last30days | ~/.config/last30days/.env | SCRAPECREATORS_API_KEY, EXA_API_KEY, BRAVE_API_KEY |
| Tavily CLI | tvly login | TAVILY_API_KEY |
| briefing.py | 不需要 key | （用免费公开 API） |
| analyst.py | 不需要 key | （调用 kiro-cli） |
