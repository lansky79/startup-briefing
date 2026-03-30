# 数字资产清单与保存指南

**日期：** 2026-03-31
**风险：** /tmp 目录重启可能丢失，当前无版本管理

---

## 一、资产清单

### 代码资产（需要版本管理）

| 文件 | 位置 | 说明 |
|---|---|---|
| `briefing.py` | /tmp/claude_kiro_br/ | 简报生成器主程序 |
| `config.py` | /tmp/claude_kiro_br/ | 简报配置（关键词、数据源、输出格式） |
| `analyst.py` | /tmp/claude_kiro_br/ | 简报分析师（调用 kiro-cli 分析） |
| `advisor.py` | /tmp/claude_kiro_br/ | 展望顾问（方向建议+资源缺口） |
| `test_briefing.py` | /tmp/claude_kiro_br/ | 单元测试 |
| `USER.md` | /tmp/claude_kiro_br/ | 用户偏好档案（记忆文件） |
| `OPUS_TASKS.md` | /tmp/claude_kiro_br/ | Opus 任务清单 |
| `README.md` | /tmp/claude_kiro_br/ | 项目说明 |
| `.env.example` | /tmp/claude_kiro_br/ | 环境变量模板 |
| `requirements.txt` | /tmp/claude_kiro_br/ | Python 依赖 |

### 配置资产（需要备份）

| 文件 | 位置 | 说明 |
|---|---|---|
| ACP Bridge config | /root/acp-bridge/config.yaml | Kiro agent 注册 |
| acpx config | /root/.acpx/config.json | acpx 默认 agent 设置 |
| last30days config | ~/.config/last30days/.env | 数据源 API key |
| Kiro MCP config | ~/.kiro/settings/mcp.json | MCP server 配置 |

### 数据资产（简报产出）

| 文件 | 数量 | 说明 |
|---|---|---|
| 创业情报日报_*.md | 6 份 | Markdown 简报 |
| 创业情报日报_*.html | 6 份 | HTML 简报 |
| *_分析.md | 4 份 | 分析报告 |
| *_展望.md | 3 份 | 展望报告 |

### 第三方工具（已安装，不需要版本管理）

| 工具 | 位置 | 说明 |
|---|---|---|
| ACP Bridge | /root/acp-bridge/ | QClaw ↔ Kiro 桥接 |
| last30days skill | ~/.claude/skills/last30days/ | 多源调研工具 |
| acpx | 全局 npm | ACP 客户端 |
| yt-dlp | /usr/local/bin/ | YouTube 搜索 |

---

## 二、风险

1. **`/tmp` 重启丢失** — WSL2 重启或系统更新可能清空 /tmp
2. **无版本管理** — 改坏了没法回退
3. **配置散落** — 多个位置的配置文件，不好统一管理

---

## 三、建议方案

### 立即做：移出 /tmp + git init

```bash
# 1. 移到安全目录
mv /tmp/claude_kiro_br ~/projects/startup-briefing

# 2. 初始化 git
cd ~/projects/startup-briefing
git init
echo "__pycache__/" > .gitignore
echo "*.pyc" >> .gitignore
echo ".env" >> .gitignore
echo "创业情报日报_*" >> .gitignore  # 产出文件不入库
git add -A
git commit -m "初始版本：简报系统 + 分析 + 展望"

# 3. 更新 ACP Bridge 的 working_dir
# 把 /root/acp-bridge/config.yaml 里的 working_dir 改为新路径

# 4. 更新 QClaw 的三个 skill 路径
```

### 可选：推到 GitHub

```bash
# 创建私有仓库后
git remote add origin git@github.com:你的用户名/startup-briefing.git
git push -u origin main
```

### 配置文件备份

```bash
# 把所有配置集中备份
mkdir -p ~/projects/startup-briefing/configs
cp /root/acp-bridge/config.yaml ~/projects/startup-briefing/configs/acp-bridge.yaml
cp /root/.acpx/config.json ~/projects/startup-briefing/configs/acpx.json
cp ~/.config/last30days/.env ~/projects/startup-briefing/configs/last30days.env.example
cp ~/.kiro/settings/mcp.json ~/projects/startup-briefing/configs/kiro-mcp.json
```

---

## 四、目录结构（整理后）

```
~/projects/startup-briefing/
├── briefing.py          # 简报生成
├── analyst.py           # 简报分析
├── advisor.py           # 展望建议
├── config.py            # 简报配置
├── test_briefing.py     # 测试
├── USER.md              # 用户偏好（记忆）
├── OPUS_TASKS.md        # 任务清单
├── README.md            # 项目说明
├── requirements.txt     # 依赖
├── .env.example         # 环境变量模板
├── .gitignore           # git 忽略规则
├── configs/             # 各组件配置备份
│   ├── acp-bridge.yaml
│   ├── acpx.json
│   ├── last30days.env.example
│   └── kiro-mcp.json
└── output/              # 简报产出（不入 git）
    ├── 创业情报日报_20260329_*.md
    ├── 创业情报日报_20260329_*.html
    └── ...
```
