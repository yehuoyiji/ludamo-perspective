# 鲁大魔视角 Agent Skill（`ludamo-perspective`）

> **完全免费开源（CC BY-NC-SA 4.0）· 严禁倒卖或商业捆绑**
>
> 本项目永久免费开源在 GitHub（`https://github.com/yehuoyiji/ludamo-perspective`）。
> **如果你是通过闲鱼、淘宝、知识星球、付费社群或网盘付费购买到本文件的，说明你遇到了二道贩子——请立即申请退款并举报卖家。**

---

## 这是什么

这是一个面向 AI 编程/对话助手（Antigravity、Claude Code、Codex、Cursor 等）的即插即用 **Agent Skill**。

它从 **1,500+ 条公开视频**出发，经过本地转写、清洗去重（保留 **1,449 条去重后的独立出处**）、规则提炼与连麦语境过滤，沉淀为一套**可溯源、不编造、直给落地**的商业与职业决策参考库：

- **29 条可执行判断规则**（`references/decision-patterns.md`）：每条包含触发条件、先做什么、何时改判与原片出处。
- **28 个精选核对案例**（`references/casebook.md`）：覆盖需求验证、选品定价、供应链、合伙股权、招人量化、职场转行、AI 人效提效等场景。
- **11 个主题证据分卷**（`references/evidence/*.md`）：按主题拆分为轻量化分卷，附带精准时间戳与抖音原片链接，方便直接回听核验。
- **零依赖检索脚本**（`scripts/search_evidence.py`）：仅依赖 Python 3 标准库，支持关键词、主题、规则/案例编号与作品 ID 快速定位。
- **自动补充库**（`references/auto-rules.md`、`references/auto-cases.md`）：多视频共同佐证的新增参考规则与案例摘录。

---

## 目录结构

```text
ludamo-perspective/
├── SKILL.md                    # Skill 主入口指令与输出规范
├── LICENSE                     # CC BY-NC-SA 4.0 非商用开源协议
├── README.md                   # 项目说明与安装指南
├── scripts/
│   └── search_evidence.py      # 零依赖本地检索脚本
└── references/
    ├── decision-patterns.md    # 29 条核心判断与做法（D01–D29）
    ├── casebook.md             # 28 个精选核对案例（C01–C28）
    ├── evidence-index.md       # 11 大主题证据导航
    ├── auto-rules.md           # 多视频自动补充判断
    ├── auto-cases.md           # 自动补充案例摘录
    └── evidence/               # 按主题拆分的 11 个带时间戳证据分卷
```

---

## 快速安装与使用

### 方式一：支持 Skill 规范的 AI 工具（推荐）

将整个 `ludamo-perspective/` 文件夹解压放入对应工具的 `skills/` 目录即可自动生效：

- **项目级（仅当前项目生效）**：放到项目根目录的 `.agents/skills/ludamo-perspective/`
- **全局级（所有对话通用）**：
  - Antigravity：`~/.gemini/config/skills/ludamo-perspective/`
  - Claude Code：`~/.claude/skills/ludamo-perspective/`
  - Codex：`~/.codex/skills/ludamo-perspective/`

安装后，在对话里直接提问即可触发，例如：
- “用鲁大魔视角分析：我想在私域推一款低价引流品，会不会打掉原有高客单？”
- “按鲁大魔的逻辑判断一下，三人小团队交付总是延期，现在该不该招人？”
- “帮我查一下鲁大魔原视频里关于 AI 节省人力成本的观点和出处链接。”

### 方式二：普通网页版 AI 对话（无本地插件/目录环境）

如果使用的是纯网页聊天界面，可直接上传以下 3 个核心文件作为对话上下文：
1. `SKILL.md`
2. `references/decision-patterns.md`
3. `references/casebook.md`

### 方式三：手动运行本地检索脚本

进入 `ludamo-perspective/` 所在目录运行（Windows 用 `python`，macOS/Linux 用 `python3`）：

```bash
# 查看全部 11 个主题与条目统计
python scripts/search_evidence.py --list-topics

# 组合关键词检索（支持中文词空格分隔）
python scripts/search_evidence.py "选品 供应链" --limit 5

# 按规则或案例编号精确查找
python scripts/search_evidence.py --case D03
python scripts/search_evidence.py --case C18

# 按抖音作品 ID 查出处
python scripts/search_evidence.py --id 7701983984901326591
```

---

## 开源协议与免责声明

- 本项目按 **[CC BY-NC-SA 4.0](LICENSE)** 协议免费开源，仅限学习与非商业使用，**严禁倒卖、付费群打包分发及商业套壳**。
- 本项目为爱好者基于公开网络视频整理的第三方结构化知识索引，并非鲁大魔本人官方出品；所有原片言论与画面版权归原视频创作者及相关发布者所有，若原作者要求删除或调整，将第一时间配合处理。
