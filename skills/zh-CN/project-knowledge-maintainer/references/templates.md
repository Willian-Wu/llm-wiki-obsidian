# 知识库初始化模板

当为一个新项目初始化知识库时，可按需在 `<知识库根目录>/` 下创建以下基础文件。

---

## 1. 唯一入口：`00-项目知识库.md`

```markdown
---
tags:
  - 项目简称
  - 索引
type: 参考
status: 维护中
updated: YYYY-MM-DD
source_checked: 不适用（索引页）
source_commit: 不适用
---

# <项目名称> 项目知识库

> 本知识库作为 `<项目简称>` 的长期工程记忆；所有代码行为结论均以当前源码仓库为准。

- **代码仓库**：`<本地路径或 Git 地址>`
- **来源地图**：[[来源地图]]
- **工单索引**：[[工单索引]]
- **待验证工单**：[[待验证工单]]
- **健康检查**：[[知识库健康检查]]
- **维护日志**：[[知识库维护日志]]

## 01-项目总览

- [[系统架构与模块边界]]
- [[本地开发与部署指南]]

## 02-接口与协议

- [[REST API 导航]]

## 03-核心模块

- （按实际业务域补充专题页）

## 04-需求与变更

- [[工单索引]]

## 05-问题与排障

- （补充已验证排障记录）

## 90-知识库运维

- [[来源地图]]
- [[知识库健康检查]]
- [[工单页面模板]]
- [[待验证工单]]
- [[知识库维护日志]]
```

---

## 2. 来源地图：`90-知识库运维/来源地图.md`

```markdown
---
tags:
  - 项目简称
  - knowledge-maintenance
type: 参考
status: 维护中
updated: YYYY-MM-DD
source_checked: YYYY-MM-DD
source_commit: Git短哈希
---

# 来源地图

## 页面与代码对应

| 知识页面 | 首要代码来源 | 过期信号 |
| --- | --- | --- |
| [[系统架构与模块边界]] | `src/main.ts`、`src/app.module.ts`、`package.json` | 模块增删、全局 provider 或启动流程变化 |
| [[REST API 导航]] | `src/modules/**/controller/*.ts`、`src/modules/**/dto/*.ts` | 路由、DTO 校验或响应协议增删改 |

## 横切变更的联动页面

| 代码变更 | 至少复核 |
| --- | --- |
| `src/app.module.ts`、`src/main.ts` | [[系统架构与模块边界]]、[[REST API 导航]] |
| `src/guards/**`、认证中间件 | [[系统架构与模块边界]]、[[REST API 导航]] |
| `src/migrations/**`、核心实体 | [[系统架构与模块边界]]、对应业务专题页 |

## 验证优先级

1. 当前工作树中的源码和测试。
2. 当前 migration、配置和部署文件。
3. 本知识库页面。
4. README、历史 PR 描述与口头信息。

## 敏感信息边界

允许记录变量名、秘密管理方式和风险位置；禁止记录 `.env` 值、密钥、token、密码、用户隐私或生产 payload。
```

---

## 3. 工单页面模板：`90-知识库运维/工单页面模板.md`

```markdown
---
tags:
  - 项目简称
  - ticket
type: 需求 | 排障
status: 维护中
ticket_id: ORD-101
updated: YYYY-MM-DD
source_checked: YYYY-MM-DD
source_commit: Git短哈希
source_paths:
  - src/相关代码路径
---

# ORD-101 工单标题

## 一句话概括

一句话写已核实的需求结果或问题结论。

## 问题与最终解决方案

- **问题：**用一句简单的话说明用户遇到的问题或需求缺口。
- **最终解决方案：**用一句简单的话说明最终落地的处理方式；尚未解决时明确写“尚未确定”及下一步证据。

## 改动点

- 用户或客户端可见行为。
- 接口、数据或内部实现的关键变化。

## 验证与状态

写清静态检查、测试、手测、部署验证的实际结果，以及未验证范围。

## 背景与决策

只保留理解改动所必需的上下文与取舍理由。

## 代码路径

- `src/path/to/file.ts`（`symbolName`）：关键改动说明。

## 相关页面

- [[00-项目知识库]]
```

---

## 4. 待验证工单看板：`90-知识库运维/待验证工单.md`

```markdown
---
tags:
  - 项目简称
  - knowledge-maintenance
type: 参考
status: 维护中
updated: YYYY-MM-DD
source_checked: 不适用（运维页）
source_commit: 不适用
---

# 待验证工单

> `status` 统一为：`草稿`、`维护中`、`已实现`、`待部署验证`、`已验证`、`已被替代`；补充细节写在 `status_detail`。

## 待部署验证

```dataview
TABLE status_detail AS "细节", updated AS "更新"
FROM ""
WHERE status = "待部署验证"
SORT updated DESC
```

## 已实现，尚未验证

```dataview
TABLE status_detail AS "细节", updated AS "更新"
FROM ""
WHERE status = "已实现"
SORT updated DESC
```
```

---

## 5. 健康检查清单：`90-知识库运维/知识库健康检查.md`

```markdown
---
tags:
  - 项目简称
  - knowledge-maintenance
type: 参考
status: 维护中
updated: YYYY-MM-DD
source_checked: 不适用（运维页）
source_commit: 不适用
---

# 知识库健康检查

## 每次更新检查

- 新页面是否从 [[00-项目知识库]] 或另一主题页可达。
- WikiLink 是否能解析到唯一 Markdown 页面，是否存在孤立页。
- frontmatter 是否包含 `tags`、`type`、`status`、`updated`；代码事实页是否包含 `source_checked`、`source_commit`、`source_paths`。
- 页面是否只承担一个主要主题，是否与已有页面重复。
- “已验证”结论是否有当前代码、测试或运行结果支持。
- 是否误写 `.env` 值、密钥、token、密码、用户隐私或生产数据。
- 被修改源码是否命中 [[来源地图]] 的过期信号。

## 每周 / 定期巡检

1. 从 [[工单索引]] 核对每篇工单主页面都有两句简明且不矛盾的“问题 / 最终解决方案”；未解决的工单保留待验证状态。
2. 用 `git diff <source_commit>..HEAD -- <source_paths>`（或运行 `scripts/check_kb.py`）对页面做来源时效分级：
   - **绿色**：`source_commit` 是当前 HEAD，或相关 `source_paths` 自该 commit 后无变化。
   - **黄色**：代码基线较旧，但相关路径未变更；下次触及该主题时刷新。
   - **红色**：相关路径在 `source_commit` 后发生变化或与现网代码冲突；引用前必须重新核验并更新。
3. 扫描失效链接、孤立页、元数据缺失与敏感信息泄漏。
4. 若 [[知识库维护日志]] 超过 ~80 KB，将早期记录按月移入 `90-知识库运维/维护日志归档/维护日志 YYYY-MM.md`。
5. 将本次检查范围、修订与遗留项追加到 [[知识库维护日志]]。
```

---

## 6. 维护日志：`90-知识库运维/知识库维护日志.md`

```markdown
---
tags:
  - 项目简称
  - knowledge-maintenance
type: 参考
status: 维护中
updated: YYYY-MM-DD
source_checked: 不适用（运维页）
source_commit: 不适用
---

# 知识库维护日志

> 只追加（Append-Only）。当单文件超过 ~80 KB 时，按月将早期记录归档至 `90-知识库运维/维护日志归档/维护日志 YYYY-MM.md`。

## YYYY-MM-DD

- **变更**：初始化项目知识库结构。
- **来源**：初始代码基线（`<short-hash>`）。
- **检查**：0 个失效 WikiLink、0 个孤立页、0 个敏感信息泄漏。
```
