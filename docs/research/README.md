# Research 分支 · 种子想法登记

> 目的：把**尚不落地、留作将来探索的架构种子**单独登记，作为研究分支。与 `spec/`（当前定稿/讨论）、`handoff/`（交接）区分——这里的每一条都**未拍板、未实现**，是之后可能单开的研究线路。
> 说明：每条记录 = 一句话本质 + 来源对话 + 当前状态 + 将来里程碑 + 关联现有文档。

---

## 如何新增一条分支

1. 确认在 `docs/research/` 建 `<分支名>.md`（小写 snake_case，一句话定位）。
2. 在下方表加一行 + 指向该文件。
3. 状态统一用：`种子`（刚冒出）→ `待研`（值得深挖）→ `吸收`（已并入 spec 主线）→ `废弃`（想清是坑）。
4. 保持精简——这里记**想法与动机**，不写完整设计（完整设计将来成熟后升 `spec/`）。

---

## 分支索引

| 分支 | 一句话本质 | 状态 | 文件 |
|---|---|---|---|
| 自演化 → 涌现 | 局部演化使系统层面涌现出单条没有的宏观性质 | 待研 | [`emergence.md`](emergence.md)（主稿在 `spec/plan_emergence.md`）|
| unit = 概念间边 | 记忆本体化为概念图的边，根治"谁是主体" | 待研 | [`graph_unit.md`](graph_unit.md) |
| 无事实只有观点 | 认识论深化：置信连续 + 证据权衡，无硬真值 | 待研 | [`epistemic_views.md`](epistemic_views.md) |
| 多用户 / 分支语义 | owner/source/subject 三轴分离，source 可空小参数 | 吸收(部分并入 spec) | [`multi_user_branch.md`](multi_user_branch.md) |
| 参数定值机制 | 初始=范围+上下文取值；importance静态 / salience上下文 / activation观测 | 待研 | [`param_dynamics.md`](param_dynamics.md) |

---

*登记：研究协同官，2026-09-06。*
