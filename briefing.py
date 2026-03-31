"""
创业情报每日简报生成器
数据源: Hacker News, GitHub, RSS/Product Hunt, arXiv, (可选) Reddit, World Bank
"""

import json
import os
import re
import sys
import time
import html as html_mod
from datetime import datetime, timedelta

import feedparser
import requests
from dotenv import load_dotenv

import config

load_dotenv()

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "startup-briefing/1.0"})

_output_lines = []


def out(text=""):
    print(text)
    _output_lines.append(text)


def fetch_json(url, params=None, headers=None):
    try:
        r = SESSION.get(url, params=params, headers=headers, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"_error": str(e)}


def ago(timestamp):
    if not timestamp:
        return ""
    try:
        ts = int(timestamp)
        delta = time.time() - ts
        if delta < 3600:
            return f"{int(delta / 60)} 分钟前"
        if delta < 86400:
            return f"{int(delta / 3600)} 小时前"
        return f"{int(delta / 86400)} 天前"
    except (TypeError, ValueError):
        return ""


def section(title):
    out(f"\n## {title}\n")


def strip_html(text):
    text = re.sub(r"<[^>]+>", "", text)
    return html_mod.unescape(text).strip()


# ========== Hacker News ==========

def fetch_hn_comments(story_id, limit=3):
    story = fetch_json(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json")
    if not isinstance(story, dict) or "kids" not in story:
        return []
    comments = []
    for cid in story["kids"][:limit * 2]:
        c = fetch_json(f"https://hacker-news.firebaseio.com/v0/item/{cid}.json")
        if isinstance(c, dict) and c.get("text") and not c.get("deleted"):
            comments.append(strip_html(c["text"])[:200])
            if len(comments) >= limit:
                break
        time.sleep(0.03)
    return comments


def fetch_hn():
    items = {"top": [], "show": [], "ask": [], "search": []}
    for category, endpoint in [("top", "topstories"), ("show", "showstories"), ("ask", "askstories")]:
        data = fetch_json(f"https://hacker-news.firebaseio.com/v0/{endpoint}.json")
        if isinstance(data, dict) and "_error" in data:
            continue
        limit = getattr(config, f"HN_{category.upper()}_STORIES", 10)
        for sid in data[:limit]:
            story = fetch_json(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json")
            if story and isinstance(story, dict) and "title" in story:
                items[category].append(story)
            time.sleep(0.05)
    if config.HN_KEYWORDS:
        keyword = " OR ".join(config.HN_KEYWORDS)
        ts_7d_ago = int(time.time()) - 7 * 86400
        params = {
            "query": keyword, "tags": "story",
            "numericFilters": f"created_at_i>{ts_7d_ago}",
            "hitsPerPage": config.HN_SEARCH_RESULTS,
        }
        data = fetch_json("https://hn.algolia.com/api/v1/search_by_date", params=params)
        if isinstance(data, dict) and "hits" in data:
            items["search"] = data["hits"]
    return items


def _fmt_hn_item(s, with_comments=False):
    title = s.get("title", "")
    t = ago(s.get("time")) if s.get("time") else ago(s.get("created_at_i"))
    sid = s.get("id") or s.get("objectID", "")
    url = s.get("url", "") or f"https://news.ycombinator.com/item?id={sid}"
    hn_url = f"https://news.ycombinator.com/item?id={sid}"
    score = s.get("score", s.get("points", 0))
    comments_count = s.get("descendants", s.get("num_comments", 0))
    text = strip_html(s.get("text", "") or "")[:200]

    out(f"- [{title}]({url}) ([讨论]({hn_url}))")
    out(f"  {t} | {score} pts / {comments_count} comments")
    if text:
        out(f"  > {text}")

    if with_comments and sid:
        top_comments = getattr(config, "HN_TOP_COMMENTS", 3)
        comments = fetch_hn_comments(int(sid), limit=top_comments)
        if comments:
            out(f"  **热门评论:**")
            for i, c in enumerate(comments, 1):
                out(f"  {i}. {c[:150]}")


def format_hn(hn_data):
    section("🔥 Hacker News 热帖")
    for s in hn_data["top"][:config.HN_TOP_STORIES]:
        _fmt_hn_item(s, with_comments=True)
    section("🚀 Show HN 项目展示")
    for s in hn_data["show"][:config.HN_SHOW_HN]:
        _fmt_hn_item(s, with_comments=True)
    section("❓ Ask HN 社区提问")
    for s in hn_data["ask"][:config.HN_ASK_HN]:
        _fmt_hn_item(s, with_comments=True)
    if hn_data["search"]:
        section("🔍 创业关键词匹配 (近7天)")
        for h in hn_data["search"][:config.HN_SEARCH_RESULTS]:
            _fmt_hn_item(h)


# ========== GitHub ==========

def fetch_github():
    token = os.getenv("GITHUB_TOKEN", "")
    headers = {"Authorization": f"token {token}"} if token else {}
    repos = []
    for query in config.GITHUB_SEARCH_QUERIES:
        params = {"q": query, "sort": "stars", "order": "desc", "per_page": 5}
        data = fetch_json("https://api.github.com/search/repositories", params=params, headers=headers)
        if isinstance(data, dict) and "items" in data:
            repos.extend(data["items"])
        time.sleep(0.5)
    seen = set()
    unique = []
    for r in repos:
        name = r.get("full_name", "")
        if name not in seen:
            seen.add(name)
            unique.append(r)
    return unique[:config.GITHUB_TRENDING_REPOS]


def format_github(repos):
    section("📦 GitHub 趋势仓库")
    if not repos:
        out("  (无结果)")
        return
    for r in repos:
        name = r.get("full_name", "")
        desc = (r.get("description", "") or "")[:200]
        stars = r.get("stargazers_count", 0)
        lang = r.get("language", "") or "N/A"
        url = r.get("html_url", "")
        created = r.get("created_at", "")[:10]
        topics = r.get("topics", [])
        out(f"- [{name}]({url})")
        out(f"  {created} | {stars} ★ | {lang}")
        if topics:
            out(f"  标签: {', '.join(topics[:5])}")
        if desc:
            out(f"  > {desc}")


# ========== RSS ==========

def fetch_rss():
    feeds = {}
    for name, url in config.RSS_FEEDS.items():
        try:
            r = SESSION.get(url, timeout=15)
            r.raise_for_status()
            feed = feedparser.parse(r.content)
            feeds[name] = feed.entries[:config.RSS_ARTICLES]
        except Exception as e:
            feeds[name] = [{"title": f"RSS 获取失败: {e}", "link": ""}]
        time.sleep(0.3)
    return feeds


def format_rss(feeds):
    for name, entries in feeds.items():
        section(f"📰 {name}")
        for e in entries:
            title = e.get("title", "")
            link = e.get("link", "")
            published = e.get("published", "")[:25] if e.get("published") else ""
            summary = strip_html(e.get("summary", "") or "")
            summary = re.sub(r'\s+', ' ', summary).strip()[:200]
            out(f"- [{title}]({link})")
            if published:
                out(f"  {published}")
            if summary:
                out(f"  > {summary}")


# ========== Reddit (可选) ==========

def fetch_reddit():
    client_id = os.getenv("REDDIT_CLIENT_ID", "")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET", "")
    if not client_id or not client_secret:
        return None
    auth = requests.auth.HTTPBasicAuth(client_id, client_secret)
    ua = os.getenv("REDDIT_USER_AGENT", "startup-briefing/1.0")
    resp = requests.post(
        "https://www.reddit.com/api/v1/access_token",
        data={"grant_type": "client_credentials"},
        auth=auth, headers={"User-Agent": ua}, timeout=15,
    )
    if resp.status_code != 200:
        return None
    token = resp.json().get("access_token")
    headers = {"Authorization": f"bearer {token}", "User-Agent": ua}
    results = {}
    for subreddit in ["Entrepreneur", "startups", "SideProject"]:
        try:
            resp = requests.get(
                f"https://oauth.reddit.com/r/{subreddit}/hot",
                params={"limit": 5}, headers=headers, timeout=15,
            )
            if resp.status_code == 200:
                results[subreddit] = resp.json()["data"]["children"]
            time.sleep(3)
        except Exception:
            pass
    return results


def format_reddit(reddit_data):
    if reddit_data is None:
        out("\n[Reddit] 未配置 API Key，已跳过")
        return
    for subreddit, posts in reddit_data.items():
        section(f"💬 Reddit r/{subreddit}")
        for post in posts:
            d = post["data"]
            title = d.get("title", "")
            score = d.get("score", 0)
            comments = d.get("num_comments", 0)
            selftext = (d.get("selftext", "") or "")[:200]
            url = f"https://www.reddit.com{d.get('permalink', '')}"
            out(f"- [{title}]({url})")
            out(f"  {score} pts / {comments} comments")
            if selftext:
                out(f"  > {selftext}")


# ========== arXiv 论文追踪 ==========

def fetch_arxiv():
    """搜索最近 7 天的 arXiv 论文"""
    import urllib.parse
    keywords = getattr(config, "ARXIV_KEYWORDS", [])
    if not keywords:
        return []
    query = " OR ".join(f'all:"{kw}"' for kw in keywords)
    params = {
        "search_query": query,
        "start": 0,
        "max_results": getattr(config, "ARXIV_PAPERS", 8),
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    url = f"http://export.arxiv.org/api/query?{urllib.parse.urlencode(params)}"
    try:
        r = SESSION.get(url, timeout=20)
        r.raise_for_status()
        feed = feedparser.parse(r.content)
        return feed.entries
    except Exception:
        return []


def format_arxiv(papers):
    section("📄 arXiv 前沿论文")
    if not papers:
        out("  (无结果)")
        return
    for p in papers:
        title = p.get("title", "").replace("\n", " ").strip()
        link = p.get("link", "")
        published = p.get("published", "")[:10]
        summary = p.get("summary", "").replace("\n", " ").strip()[:200]
        authors = ", ".join(a.get("name", "") for a in p.get("authors", [])[:3])
        if len(p.get("authors", [])) > 3:
            authors += " et al."
        out(f"- [{title}]({link})")
        out(f"  {published} | {authors}")
        if summary:
            out(f"  > {summary}")


# ========== World Bank ==========

def fetch_worldbank():
    indicators = {"GDP增长率 (%)": "NY.GDP.MKTP.KD.ZG"}
    results = {}
    for label, code in indicators.items():
        data = fetch_json(
            f"https://api.worldbank.org/v2/country/WLD/indicator/{code}",
            params={"format": "json", "per_page": 3},
        )
        if isinstance(data, list) and len(data) > 1 and data[1]:
            for entry in data[1]:
                if entry.get("value") is not None:
                    results[f"{label} {entry['date']}"] = entry["value"]
    return results


def format_worldbank(data):
    if not data:
        return
    section("🌍 全球宏观数据")
    for k, v in data.items():
        out(f"- {k}: {v}")


# ========== 文件输出 ==========

def md_to_html(md_text, title):
    """将 Markdown 文本转为简洁 HTML"""
    lines = md_text.split('\n')
    body_parts = []
    for line in lines:
        if line.startswith('# '):
            body_parts.append(f'<h1>{_inline_md(line[2:])}</h1>')
        elif line.startswith('## '):
            body_parts.append(f'<h2>{_inline_md(line[3:])}</h2>')
        elif line.startswith('- ['):
            # Markdown list item with link
            body_parts.append(f'<li>{_inline_md(line[2:])}</li>')
        elif line.startswith('  > '):
            body_parts.append(f'<blockquote>{_inline_md(line[4:])}</blockquote>')
        elif line.startswith('  **'):
            body_parts.append(f'<p><strong>{_inline_md(line.strip().strip("*"))}</strong></p>')
        elif re.match(r'  \d+\. ', line):
            body_parts.append(f'<li class="comment">{_inline_md(line.strip()[3:])}</li>')
        elif line.startswith('- '):
            body_parts.append(f'<li>{_inline_md(line[2:])}</li>')
        elif line.startswith('**') and line.endswith('**'):
            body_parts.append(f'<p><strong>{line.strip("*")}</strong></p>')
        elif line.startswith('*') and line.endswith('*'):
            body_parts.append(f'<p><em>{line.strip("*")}</em></p>')
        elif line.strip() == '---':
            body_parts.append('<hr>')
        elif line.strip():
            body_parts.append(f'<p>{_inline_md(line)}</p>')

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; line-height: 1.6; color: #333; }}
  h1 {{ border-bottom: 2px solid #333; padding-bottom: 8px; }}
  h2 {{ color: #1a73e8; margin-top: 2em; border-bottom: 1px solid #eee; padding-bottom: 4px; }}
  li {{ margin: 8px 0; list-style: none; padding-left: 0; }}
  li.comment {{ margin: 4px 0 4px 20px; color: #555; font-size: 0.9em; list-style: decimal; }}
  a {{ color: #1a73e8; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  blockquote {{ margin: 4px 0 4px 16px; padding: 4px 12px; border-left: 3px solid #ddd; color: #666; font-size: 0.9em; }}
  hr {{ margin: 2em 0; border: none; border-top: 1px solid #ddd; }}
  p {{ margin: 4px 0; }}
</style>
</head>
<body>
{''.join(body_parts)}
</body>
</html>"""


def _inline_md(text):
    """处理行内 Markdown：链接和加粗"""
    # [text](url)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" target="_blank">\1</a>', text)
    # **bold**
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    return text


def save_to_file(filepath):
    md_content = "\n".join(_output_lines) + "\n"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(md_content)
    out(f"✅ 已保存到 {filepath}")

    html_path = re.sub(r'\.md$', '.html', filepath)
    title = getattr(config, "BRIEFING_TITLE", "简报")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(md_to_html(md_content, title))
    out(f"✅ 已保存到 {html_path}")


# ========== 主流程 ==========

def main():
    global _output_lines
    _output_lines = []

    start = time.time()
    now_dt = datetime.now()
    now = now_dt.strftime("%Y-%m-%d %H:%M")

    title = getattr(config, "BRIEFING_TITLE", "创业情报日报")
    out(f"# {title}")
    out(f"**{now}**\n")

    steps = [
        ("1/6", "Hacker News", fetch_hn, format_hn),
        ("2/6", "GitHub", fetch_github, format_github),
        ("3/6", "RSS / Product Hunt", fetch_rss, format_rss),
        ("4/6", "arXiv", fetch_arxiv, format_arxiv),
        ("5/6", "Reddit", fetch_reddit, format_reddit),
        ("6/6", "World Bank", fetch_worldbank, format_worldbank),
    ]

    for step, name, fetcher, formatter in steps:
        out(f"\n[{step}] 拉取 {name}...")
        try:
            data = fetcher()
            formatter(data)
        except Exception as e:
            out(f"  ⚠ {name} 获取失败: {e}")

    elapsed = time.time() - start
    out(f"\n---")
    out(f"*简报完成，耗时 {elapsed:.1f} 秒*")

    if config.OUTPUT_FILE:
        filepath = config.OUTPUT_FILE.format(
            date=now_dt.strftime("%Y%m%d"),
            time=now_dt.strftime("%H%M"),
            datetime=now_dt.strftime("%Y%m%d_%H%M"),
        )
        save_to_file(filepath)


if __name__ == "__main__":
    main()
