#!/usr/bin/env python3
"""
展望顾问 — 基于简报分析 + 用户背景，给出可借鉴的方向和资源缺口
"""

import glob
import os
import re
import subprocess
import sys

PROJ_DIR = os.path.dirname(os.path.abspath(__file__))
USER_MD = os.path.join(PROJ_DIR, "USER.md")


def load_file(path):
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def find_latest(pattern):
    files = glob.glob(os.path.join(PROJ_DIR, pattern))
    files += glob.glob(os.path.join(PROJ_DIR, "output", pattern))
    return max(files, key=os.path.getmtime) if files else None


def advise(custom_prompt=None):
    briefing_path = find_latest("创业情报日报_*.md")
    analysis_path = find_latest("创业情报日报_*_分析.md")

    if not briefing_path:
        print("❌ 没有找到简报文件")
        return

    briefing = load_file(briefing_path)
    analysis = load_file(analysis_path) if analysis_path else "（无分析结果，请先运行 analyst.py）"
    user_prefs = load_file(USER_MD)

    prompt = f"""你是一个创业战略顾问。基于今日简报和分析结果，结合用户背景，给出可借鉴的展望和资源缺口分析。

## 用户背景
{user_prefs}

## 你的任务

请输出以下内容（中文，直接说结论）：

### 🔭 可借鉴的方向（3-5 个）
从今日信息中提炼出用户可以借鉴或切入的方向，每个包含：
- 方向名称
- 为什么现在是好时机（结合简报中的具体信号）
- 最小可行的切入方式（不需要大投入就能开始验证的方法）

### 🧩 你还缺什么（资源缺口）
诚实评估用户要抓住这些机会，还缺哪些关键资源：
- 技术能力缺口
- 数据/信息缺口
- 人脉/渠道缺口
- 资金/时间缺口
每个缺口给一个具体的补齐建议（工具、社区、学习资源等）

### 🎯 本周一件事
如果本周只能做一件事来推进，应该做什么？给出具体、可执行的行动。

---

## 今日简报
{briefing[:3000]}

## 分析结果
{analysis[:2000]}
"""

    if custom_prompt:
        prompt += f"\n\n## 额外背景\n{custom_prompt}"

    try:
        result = subprocess.run(
            ["kiro-cli", "chat", "--no-interactive"],
            input=prompt, capture_output=True, text=True, timeout=300,
        )
        output = re.sub(r'\x1b\[[0-9;]*m', '', result.stdout).strip()
        lines = [l for l in output.split('\n')
                 if '▸ Credits' not in l and '▸ Time' not in l]
        lines = [l[2:] if l.startswith('> ') else l for l in lines]
        advice = '\n'.join(lines).strip()

        out_path = (analysis_path or briefing_path).replace('_分析.md', '_展望.md').replace('.md', '_展望.md')
        if '_展望_展望' in out_path:
            out_path = out_path.replace('_展望_展望', '_展望')
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(f"# 展望与资源缺口分析\n\n")
            f.write(f"**基于:** {os.path.basename(briefing_path)}\n\n")
            f.write(advice + "\n")

        print(advice)
        print(f"\n✅ 展望已保存到 {out_path}")

    except Exception as e:
        print(f"❌ 展望生成失败: {e}")


if __name__ == "__main__":
    custom = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else None
    advise(custom_prompt=custom)
