# 多 AI 工具接入指南

[English](../en/multi-agent-setup.md) | **简体中文**

本项目提供的标准 `SKILL.md` + `agents/openai.yaml` 目录结构，几乎零修改即可适配主流 AI Coding Agent。

---

## 1. 选择 Skill 语言版本

- **简体中文版**：`skills/zh-CN/project-knowledge-maintainer/`
- **英文版**：`skills/en/project-knowledge-maintainer/`

两个版本保持一致的 Skill 名称（`project-knowledge-maintainer`），方便与 `AGENTS.md` 中的引用对齐。

---

## 2. 按工具选择安装路径

| AI 工具 | 全局 Skill 路径 | 项目级 Skill 路径 | 代码仓入口配置文件 |
| --- | --- | --- | --- |
| **Antigravity** | `~/.gemini/config/skills/project-knowledge-maintainer/` | `<repo>/.agents/skills/project-knowledge-maintainer/` | `AGENTS.md` 或 `GEMINI.md` |
| **OpenAI Codex** | `~/.codex/skills/project-knowledge-maintainer/` | `<repo>/.agents/skills/project-knowledge-maintainer/` | `AGENTS.md`（自动识别 `agents/openai.yaml`） |
| **Claude Code** | `~/.claude/skills/project-knowledge-maintainer/` | `<repo>/.claude/skills/project-knowledge-maintainer/` | `CLAUDE.md` |
| **Cursor** | 将核心流程写入 Cursor User Rules | `<repo>/.cursor/rules/project-kb.mdc` | `.cursor/rules/` 或 `AGENTS.md` |

### 一键复制命令示例（macOS / Linux）

```bash
# Antigravity（全局安装中文版）
mkdir -p ~/.gemini/config/skills
cp -R skills/zh-CN/project-knowledge-maintainer ~/.gemini/config/skills/

# Codex（全局安装中文版）
mkdir -p ~/.codex/skills
cp -R skills/zh-CN/project-knowledge-maintainer ~/.codex/skills/

# Claude Code（全局安装中文版）
mkdir -p ~/.claude/skills
cp -R skills/zh-CN/project-knowledge-maintainer ~/.claude/skills/
```

---

## 3. 在代码仓库中挂载指针

1. 将 [templates/AGENTS.zh-CN.example.md](../../templates/AGENTS.zh-CN.example.md) 复制到你的代码仓库根目录并命名为 `AGENTS.md`（或把其中的「知识库与硬边界」小节合并到你已有的 `AGENTS.md` / `CLAUDE.md` / `GEMINI.md`）。
2. 把示例中的 `/path/to/your/Obsidian-Vault/...` 替换成你本机 Obsidian Vault 中知识库入口文件的实际路径。
3. 顺手补充 3–5 条本仓库最容易踩的坑（例如 Lint 是否全仓修改、数据库迁移命令、认证白名单规则等）。

---

## 4. Obsidian 推荐配置

1. 打开你的 Vault（也可以直接用 Obsidian 打开本仓库自带的 `examples/demo-vault-zh` 预览完整效果）。
2. **推荐安装社区插件 Dataview**：启用后，`90-知识库运维/待验证工单.md` 会自动动态聚合所有 `待部署验证` 和 `已实现` 状态的工单。
3. 若使用 Git 同步 Obsidian Vault，记得忽略 `.obsidian/workspace.json`、`.obsidian/workspace-mobile.json` 与 `.obsidian/cache`，避免个人窗口布局造成无意义冲突。

---

## 5. 运行本地健康检查脚本（`scripts/check_kb.py`）

仅依赖 Python 3.9+ 标准库，无需安装任何第三方依赖：

```bash
# 检查目录结构、WikiLink 断链、孤立页、frontmatter、敏感信息与日志大小
python3 scripts/check_kb.py /path/to/your/kb-folder --lang zh

# 联动代码仓库 Git 历史，输出绿 / 黄 / 红来源时效分级
python3 scripts/check_kb.py /path/to/your/kb-folder --repo /path/to/your/code-repo --lang zh

# 输出 Markdown 报告，可直接贴入《知识库健康检查》或维护日志
python3 scripts/check_kb.py /path/to/your/kb-folder --repo /path/to/your/code-repo --lang zh --format markdown
```
