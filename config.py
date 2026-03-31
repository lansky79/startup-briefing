"""简报配置 - 在这里自定义你的需求"""

# 简报标题（区分不同类型简报）
BRIEFING_TITLE = "创业情报日报"

# HN 关键词过滤（用 Algolia 搜索，空列表则不过滤）
HN_KEYWORDS = [
    "startup",
    "funding",
    "venture capital",
    "SaaS",
    "AI agent",
    "YC",
    "seed round",
    "Series A",
    "indie hacker",
    "side project",
    "product launch",
]

# 每个数据源拉取的条数
HN_TOP_STORIES = 10
HN_SHOW_HN = 8
HN_ASK_HN = 5
HN_SEARCH_RESULTS = 10
GITHUB_TRENDING_REPOS = 10
RSS_ARTICLES = 5
# HN 热门评论摘要：每个帖子取前 N 条高赞评论
HN_TOP_COMMENTS = 3

# ========== RSS 订阅源 ==========
RSS_FEEDS = {
    "TechCrunch": "https://techcrunch.com/feed/",
    "Y Combinator": "https://ycombinator.com/blog/rss.xml",
    "Product Hunt (Today)": "https://www.producthunt.com/feed",
}

# ========== GitHub 趋势搜索 ==========
GITHUB_SEARCH_QUERIES = [
    "stars:>200 created:>2025-01-01 SaaS boilerplate",
    "stars:>100 created:>2025-01-01 micro-SaaS",
    "stars:>100 created:>2025-01-01 indie hacker",
    "stars:>100 created:>2025-01-01 AI agent framework",
]

# ========== arXiv 论文追踪 ==========
# 搜索最近 7 天的论文，关注接近产品化的研究
ARXIV_KEYWORDS = [
    "AI agent",
    "large language model application",
    "text to video",
    "SaaS",
    "code generation",
]
ARXIV_PAPERS = 8  # 每次拉取的论文数

# ========== 输出 ==========
OUTPUT_FILE = "创业情报日报_{datetime}.md"
LANG = "zh"
