# 会话整理（2026-09-06 · Memory Unit spec 收敛 + 涌现/研究分支探索）

> 性质：**整理版，非逐字**（不含工具/系统内部）。由本会话 user/assistant 实质往来整理。
> 主题：① 读交接链接手 → ② Memory Unit 拍点收敛(B1-B6) → ③ spec v1.0 落盘 → ④ 涌现/架构脑暴 → ⑤ research/、discussions/ 归档 + 会话记忆导出。
> 关联：详细理由见 `docs/handoff/SESSION_2026-09-06_MemoryUnitSpecResearch.md`；定稿见 `docs/spec/memory_unit_spec.md`(v1.0)。
> ⚠️ 三件套缺 `_readable.md`/`_raw.jsonl`（仅 Cherry 宿主可导），本篇为 agent 整理版。

---

## 1. 接手（读交接链）
读完 根README → docs/README → HANDOFF → 前任SESSION_09-05 → 最新会话。卡点 = HANDOFF 待办1「Memory Unit spec 拍 4 点 + emo.py」。

## 2. Memory Unit 收敛（本会话主线，逐点拍）
- **B1 validity 放 C 还 S**：详解两种世界观 → 用户**接受"留 S + 机制独立"**(由证据写入翻面，非巩固渐变)。
- **B2 source 独立字段？**：起初建议不拆，用户点出"多用户/分支是方向"→ 我**收回立场**，同意拆成**可空小参数**(放 C 本体)。用户**接受**。
- **B3 modal 单列 preference？**：用户质疑"两把尺能否合一"。论证正交不可塌(25 格平面 vs 一条线)、偏好=type=preference+无对错=modal=belief → **接受不单列**。
- **B4 relation 并入 attribute？**：察觉 relation 别扭的根是 **subject 定义不清**（单值塞不下双端点）→ 厘清：顶层 subject=寻址主锚(单值)，多实体写 content 三元组。用户**对 relation 保留意见、留实验判断**。
- **新增 level 间联系考量**：跨层血缘(evidence)=必要；晋升通道=存疑留实验。
- **初始化/参数时标**（用户提出 unit 起步值怎么给）：定"初始=先验区间+按上下文取值、靠演化收敛"；澄清 importance(静态存)/salience(运行时,**无此字段不存**)/activation(观测，别被重要性直接指派) 三时标。

## 3. spec v1.0 落盘 + 文档归档
- `memory_unit_spec.md` → **v1.0**：整合 A1 id / A2 goal统一三态 / A3 C骨R肉 / A4 type(relation保留待实验) / B1 validity / B2 source / B3 modal / B6 append+supersede / subject三轴 / 正交轴铁律 / §7 写模式 / §8 初始化。
- 建 `docs/plan_emergence.md`（涌现路线）、`docs/research/`(5 研究分支)、`docs/discussions/`(5 讨论点)，全部登记进 `docs/README.md`。
- 更新根 README 接续清单、HANDOFF(09-06)。

## 4. 涌现对话（灵感线）
用户愿景：自演化 → 类似涌现。给涌现判据(防自欺)+候选物分级(A概念轴⭐…)。用户贴复杂系统科学定义 → 我映射"非线性/反馈对需设计注入、临界=规模门槛最可写论文"。已登记 research/emergence + 待导出思想原稿。

## 5. 脑暴种子（已归档）
方向2(unit=概念边) → research/graph_unit；方向3(无事实只有观点) → research/epistemic_views；多用户/分支 → research/multi_user_branch；判别/参数 → research/param_dynamics。

## 6. 网络经验
GitHub 需代理 7890 且**极慢**(~12s 边缘)。push 成功命令含 `http.lowSpeedLimit=1 -c http.lowSpeedTime=60`。

## 7. 待办交接
1. 写 `src/tms/memory/emo.py` 最小子集(按 spec v1.0)。
2. 涌现思想原稿导出。
3. relation 并入否 / level 甲乙 → discussions，待实验/里程碑。
4. L0-A2 全量评测(前任遗留)。
5. 仓库未提交 L0 实验产物待确认。
6. 本篇 `_readable.md`/`_raw.jsonl` 待宿主补三件套。

*整理：研究协同官，2026-09-06。*
