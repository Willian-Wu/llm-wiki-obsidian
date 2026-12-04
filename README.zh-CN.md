# llm-wiki-obsidian（Obsidian AI 知识库维护实战指南）

[English](./README.md) | **简体中文**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B%20(%E9%9B%B6%E4%BE%9D%E8%B5%96)-green.svg)](./scripts/check_kb.py)
[![Agents](https://img.shields.io/badge/Agents-Antigravity%20%7C%20Codex%20%7C%20Claude%20Code%20%7C%20Cursor-purple.svg)](./docs/zh-CN/multi-agent-setup.md)

> **把 Obsidian 变成 AI Coding Agent 的可信长期工程记忆——防文档腐烂、省上下文 Token、零敏感信息泄漏。**

---

## 为什么需要这套方法？

绝大多数工程知识库都会在几个月内“写完就烂”；而在 AI Coding Agent 介入开发后，过期的文档甚至比没文档更危险——Agent 会自信地依据旧结论写出 Bug。反过来，如果没有长期记忆，AI 每次新开会话都要重新摸索架构边界、认证白名单和历史踩坑。

本仓库整理了一套经过真实项目长期检验的维护体系，核心只有一句话：

> **把 Obsidian Wiki 作为项目长期记忆，把当前代码仓库作为实际行为的最终依据。**

不同于把文档塞进代码仓库或把聊天记录原样贴进笔记，本仓库提供完整闭环：
1. **开箱即用的双语 AI Skill**（`SKILL.md` + `agents/openai.yaml`，中/英双版本）
2. **双层联动配置**（代码仓根目录 `AGENTS.md` + 独立 Obsidian Vault）
3. **防文档腐烂三件套**（《来源地图》、横切变更联动表、基于 Git Diff 的绿/黄/红时效分级）
4. **零依赖本地校验 CLI**（`scripts/check_kb.py`）：一键查断链、孤立页、Frontmatter、敏感信息、日志体积与 Git 过期状态
5. **可直接用 Obsidian 打开的双语示例库**（`examples/demo-vault-zh` 与 `examples/demo-vault-en`）

---

## 效果预览

| 知识库关系图谱（入口页 + 15 篇互链示例） | 待验证工单动态看板（Obsidian `Dataview` 实景） |
| :---: | :---: |
| ![Obsidian 关系图谱](./assets/graph-view.png) | ![待验证工单看板](./assets/dataview-dashboard.png) |

> 直接使用 Obsidian 打开 [`examples/demo-vault-zh`](./examples/demo-vault-zh) 的实景效果，展示结构化笔记属性与 **Dataview** 动态聚合的待部署验证工单。

---

## 完整维护工作流

```mermaid
flowchart LR
    A["1. 开始任务"] --> B["读取 00-项目知识库 入口"]
    B --> C["按需沿 WikiLink 深挖"]
    C --> D["核对当前工作树源码 (rg / 限定读取)"]
    D --> E["完成改动并实测验证"]
    E --> F{"是否产生可复用长期知识？"}
    F -- "否" --> G["不创建空洞记录"]
    F -- "是" --> H["优先更新已有页面，必要时新建"]
    H --> I["同步入口索引、来源地图与维护日志"]
    I --> J["每周巡检：check_kb.py + Git 时效核验"]
```

---

## 核心维护技巧一览

| 技巧 | 解决的痛点 | 查看示例 / 详情 |
| --- | --- | --- |
| **独立 Vault + 代码仓 `AGENTS.md` 指针** | 不污染业务代码 PR 与分支切换，同时让 Agent 第一时间知道知识库位置、仓库暗坑与红线。 | [templates/AGENTS.zh-CN.example.md](./templates/AGENTS.zh-CN.example.md) |
| **三跳渐进式披露** | 按「入口 → 相关 WikiLink → 精确源码核验」读取，绝不把整库塞进上下文烧 Token。 | [skills/zh-CN/.../SKILL.md](./skills/zh-CN/project-knowledge-maintainer/SKILL.md) |
| **《来源地图》+ 横切变更联动表** | 维护 `知识页面 ↔ 首要代码来源 ↔ 过期信号`，改了全局入口/守卫/迁移时一眼看出要复核哪些页。 | [demo-vault-zh/90-知识库运维/来源地图.md](./examples/demo-vault-zh/90-知识库运维/来源地图.md) |
| **Git 绿 / 黄 / 红时效分级** | 用 `git diff <source_commit>..HEAD -- <source_paths>` 精准识别过期页，杜绝“新日期、旧结论”的机械刷新。 | [scripts/check_kb.py](./scripts/check_kb.py) |
| **“两句式”工单摘要规范** | 每篇工单页固定保留独立可读的“问题 / 最终解决方案”两句话，未解决时如实标明“尚未确定”。 | [demo-vault-zh/04-需求与变更/ORD-101](./examples/demo-vault-zh/04-需求与变更/ORD-101%20订单下单接口幂等性改造.md) |
| **Obsidian Dataview 动态看板** | 统一 `status` 枚举 + `status_detail`，自动汇总“已实现未验证”与“待部署验证”工单。 | [demo-vault-zh/90-知识库运维/待验证工单.md](./examples/demo-vault-zh/90-知识库运维/待验证工单.md) |
| **维护日志按月归档（Log Rotation）** | 活跃维护日志超过 ~80 KB 时按月拆入 `维护日志归档/`，防止长期运行后拖垮 AI 上下文。 | [demo-vault-zh/90-知识库运维/知识库维护日志.md](./examples/demo-vault-zh/90-知识库运维/知识库维护日志.md) |
| **多模型协作写隔离**（可选进阶） | 开发模型与独立评审模型分权写入 `06-代码评审/`，避免评审记录被串写或失真。 | [docs/zh-CN/methodology.md](./docs/zh-CN/methodology.md) |

---

## 5 分钟快速上手

### 1. 克隆仓库并用 Obsidian 打开演示知识库
```bash
git clone https://github.com/Willian-Wu/llm-wiki-obsidian.git
cd llm-wiki-obsidian
```
直接用 Obsidian 打开 `examples/demo-vault-zh`（或英文版 `examples/demo-vault-en`），即可直观查看编号目录结构、关系图谱（Graph View）、《来源地图》和 Dataview 待验证看板。

### 2. 为你的 AI 工具安装 Skill
根据偏好复制中文版（`skills/zh-CN/project-knowledge-maintainer`）或英文版（`skills/en/project-knowledge-maintainer`）：

```bash
# Google Antigravity
mkdir -p ~/.gemini/config/skills
cp -R skills/zh-CN/project-knowledge-maintainer ~/.gemini/config/skills/

# OpenAI Codex
mkdir -p ~/.codex/skills
cp -R skills/zh-CN/project-knowledge-maintainer ~/.codex/skills/

# Claude Code
mkdir -p ~/.claude/skills
cp -R skills/zh-CN/project-knowledge-maintainer ~/.claude/skills/
```

项目级安装与 Cursor 适配方式见 [docs/zh-CN/multi-agent-setup.md](./docs/zh-CN/multi-agent-setup.md)。

### 3. 在代码仓库根目录放置 `AGENTS.md`
将 [templates/AGENTS.zh-CN.example.md](./templates/AGENTS.zh-CN.example.md) 复制到你的代码仓根目录并重命名为 `AGENTS.md`（或合并到 `CLAUDE.md` / `GEMINI.md`），填好本机 Vault 路径与项目避坑清单。

### 4. 运行零依赖本地健康检查脚本

```bash
# 校验自带的中文示例知识库
python3 scripts/check_kb.py examples/demo-vault-zh --lang zh

# 校验你自己的知识库 + 联动 Git 源码仓库做绿/黄/红时效分级
python3 scripts/check_kb.py /path/to/your/kb --repo /path/to/your/code-repo --lang zh

# 输出 Markdown 报告（可直接贴入《知识库健康检查》或维护日志）
python3 scripts/check_kb.py /path/to/your/kb --repo /path/to/your/code-repo --lang zh --format markdown
```

### 5. 一键初始化你自己的项目知识库
从 [docs/zh-CN/prompts.md](./docs/zh-CN/prompts.md) 复制「从零初始化」Prompt 发送给你的 AI Agent 即可开跑。

---

## 仓库目录结构

```text
llm-wiki-obsidian/
├── README.md                                  # 英文总览
├── README.zh-CN.md                            # 中文总览（本文件）
├── LICENSE                                    # MIT 开源协议
├── .gitignore
├── assets/
│   ├── graph-view.png                         # Obsidian 关系图谱预览图
│   └── dataview-dashboard.png                 # 待验证工单看板预览图
├── docs/
│   ├── en/
│   │   ├── methodology.md                     # 英文深度方法论
│   │   ├── multi-agent-setup.md               # 英文多 AI 工具接入指南
│   │   └── prompts.md                         # 英文常用 Prompt 速查
│   └── zh-CN/
│       ├── methodology.md                     # 中文深度方法论
│       ├── multi-agent-setup.md               # 中文多 AI 工具接入指南
│       └── prompts.md                         # 中文常用 Prompt 速查
├── skills/
│   ├── en/project-knowledge-maintainer/       # 英文通用 Skill（SKILL.md + 模板 + openai.yaml）
│   └── zh-CN/project-knowledge-maintainer/    # 中文通用 Skill（SKILL.md + 模板 + openai.yaml）
├── templates/
│   ├── AGENTS.en.example.md                   # 代码仓侧接入模板（英文）
│   └── AGENTS.zh-CN.example.md                # 代码仓侧接入模板（中文）
├── scripts/
│   └── check_kb.py                            # 零依赖健康检查与 Git 时效分级脚本
├── tests/
│   └── test_check_kb.py                       # 单元测试与集成测试
└── examples/
    ├── demo-vault-en/                         # 虚构项目 acme-orders-api 英文示例库（15 篇）
    └── demo-vault-zh/                         # 虚构项目 acme-orders-api 中文示例库（15 篇）
```

---

## 避坑与反模式清单（Anti-Patterns）

| 反模式 | 为什么会出问题 | 正确做法 |
| --- | --- | --- |
| 把整套知识库放进业务代码仓库 | 污染 PR Diff、切分支丢笔记、无法跨仓库联动 | 独立 Obsidian Vault + 代码仓根目录轻量 `AGENTS.md` |
| 不核对源码就机械刷新 `source_checked` / `source_commit` | 制造“新日期、旧结论”陷阱，误导人与 AI | 仅核对源码后刷新来源字段；纯改排版只刷新 `updated` |
| 把原始 AI 对话或未验证猜测倒进知识库 | 噪音淹没高价值结论，降低后续检索信噪比 | 只沉淀经源码/测试确认的行为、根因、决策与可复用排查法 |
| 给仅顺带提到的工单建空页 | 产生大量孤立页与索引垃圾 | 只为产生可复用知识的工单建唯一主页面 |
| 把 `.env` 值、密钥或用户隐私贴进笔记 | 通过云同步 Vault 造成敏感信息泄漏 | 只记录变量名、风险类型和代码位置，定期跑 `check_kb.py` 扫描 |

---

## 运行测试

```bash
python3 -m unittest discover -s tests -v
```

---

## 开源协议

[MIT](./LICENSE)
