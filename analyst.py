#!/usr/bin/env python3
"""
简报分析师 — 读取最新简报，按用户偏好筛选、点评、给出行动建议
通过 ACP Bridge 暴露给 QClaw 调用
"""

import glob
import os
import subprocess
import sys

PROJ_DIR = os.path.dirname(os.path.abspath(__file__))
USER_MD = os.path.join(PROJ_DIR, "USER.md")


def find_latest_briefing():
    """找到最新的简报 md 文件"""
    patterns = [
        os.path.join(PROJ_DIR, "output", "创业情报日报_*.md"),
        os.path.join(PROJ_DIR, "创业情报日报_*.md"),
    ]
    files = []
    for p in patterns:
        files.extend(glob.glob(p))
    if not files:
        return None
    return max(files, key=os.path.getmtime)


def load_file(path):
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def analyze(briefing_path=None, custom_prompt=None):
    """调用 kiro-cli 分析简报"""
    if not briefing_path:
        briefing_path = find_latest_briefing()
    if not briefing_path:
        print("❌ 没有找到简报文件")
        return None

    briefing = load_file(briefing_path)
    user_prefs = load_file(USER_MD)

    prompt = f"""你是一个创业情报分析师。请根据用户偏好分析以下简报。

## 用户偏好
{user_prefs}

## 你的任务

请输出以下内容（中文）：

### 📌 今日必看 TOP 5
从简报中挑出最值得关注的 5 条，每条包含：
- 原标题和链接
- 一句话说明为什么值得关注
- 一个具体的行动建议（深入研究？收藏？试用？忽略？）

### 📈 趋势信号
如果多条信息指向同一个趋势，提炼出来（1-3 个趋势即可）

### 🗑️ 可跳过
简要说明哪些内容是噪音，不值得花时间

### 💡 一句话总结
用一句话概括今天的创业情报全貌

---

## 简报内容

{briefing}
"""

    if custom_prompt:
        prompt = f"{prompt}\n\n## 额外要求\n{custom_prompt}"

    try:
        result = subprocess.run(
            ["kiro-cli", "chat", "--no-interactive"],
            input=prompt, capture_output=True, text=True, timeout=120,
        )
        import re
        output = re.sub(r'\x1b\[[0-9;]*m', '', result.stdout).strip()
        # 清理 kiro 输出格式
        lines = []
        for line in output.split('\n'):
            line = line.strip()
            if '▸ Credits' in line or '▸ Time' in line:
                continue
            if line.startswith('> '):
                line = line[2:]
            lines.append(line)
        analysis = '\n'.join(lines).strip()

        # 保存分析结果
        out_path = briefing_path.replace('.md', '_分析.md')
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(f"# 简报分析\n\n")
            f.write(f"**来源:** {os.path.basename(briefing_path)}\n\n")
            f.write(analysis + "\n")

        # 同时输出到控制台
        print(analysis)
        print(f"\n✅ 分析已保存到 {out_path}")
        return analysis

    except Exception as e:
        print(f"❌ 分析失败: {e}")
        return None


if __name__ == "__main__":
    custom = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else None
    analyze(custom_prompt=custom)
