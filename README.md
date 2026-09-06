# TransformerMemorySystem — 认知记忆架构

为「冻结主模型 + 分层持续记忆(Concept/EMO/L1-L3/L4)」体系做机制实证。目标：**发表论文**。
GitHub（**私有**，分支 `main`）：`https://github.com/Cloudtrace0/TransformerMemorySystem`

---

## ⚡ 当前状态（30 秒）

- ✅ **受控寻址已证明**：显式「概念 + EMO 状态」寻址 recall@1=**1.0**（纯向量 0.35–0.64），大库/时间线/多用户稳健。见 `docs/experiment_reports/experiment_report_001.md`。
- ✅ **L0 已突破**：本地 Qwen2.5-1.5B(transformers/CPU) 概念归纳跑通（"熬夜→作息/past/我" 正确；死规则仅 19%、聚类做不到）。≈52s/句。
- ⏳ **真瓶颈 → L0 端到端**：自动抽概念/元数据需跑全量评测（去 gold 注入）。
- 🖥 试验机：i3-4130/2核4线程/8GB/GT1030（跑 1.5B 慢、内存紧）。

---

## 🧭 新 agent 接班路径（按顺序读下去，就能接上手）

> 目标：读完这条路径，你应能说出"之前发生了什么、哪些没弄完、哪些问题待解决、接下来该干嘛"。

1. **本文 README**（你在这）—— 项目是什么、当前状态、接续清单。
2. **`docs/README.md`** —— docs 地图：每个目录放什么、**会话记录规约**（见下）。
3. **`docs/handoff/HANDOFF.md`** —— 交接：角色铁律、立即待办、硬知识、未决点。
4. **`docs/handoff/SESSION_….md`** —— 前任完整记忆（全部讨论/决策/批判）。
5. **按时间倒序读 `docs/sessions/` 会话记录** —— 看最近一次保存前发生了什么（含"未完成"线索）。
6. **`docs/spec/memory_unit_spec.md`** + `docs/spec/MEMORY_UNIT_DISCUSSION.md` —— Memory Unit 定稿现状与讨论。
7. **`ROADMAP.md` → `PLAN.md` → `EXPERIMENT_LOG.md`**（仓库根）—— 路线 / 实验细则 / 逐次运行记录。
8. 环境：**`docs/env/SETUP_env_rebuild.md`**（换机/试验机重建）。

> 读完 1–8，按下方"接续清单"从待办 1 继续即可。

---

## 📋 接续清单（上次保存时：未完成 / 待解决 / 接下来）

**未完成（卡在这）：**
1. **Memory Unit spec v1.0 + `src/tms/memory/emo.py` 待落盘**。拍点已收敛（09-06）：A1 id、A2 goal 统一三态、A3 C骨R肉、A4 type(relation 保留待实验)、B1 validity 留 S 机制独立、B2 source 可空小参数、B3 modal 不单列 preference、B6 append+supersede。收敛史见 `docs/discussions/memory_unit_convergence.md`。
2. **L0-A2 全量评测未跑**（Qwen 已能跑；40+ 句 × 50s，可后台）。

**待解决（未决问题）：**
- **Memory Unit 的 level 归属**：L1-L3 是"同一对象成熟度"还是"不同抽象对象类"——003 老矛盾，**挂起**；甲乙模型 + 裁定实验见 `docs/discussions/l1_l3_level_definition.md`。
- **relation 并入 attribute 否**：v1.0 暂保留 type，**待实验**（见 `docs/discussions/relation_type_pending.md`）。
- **涌现 / 研究分支**：`docs/spec/plan_emergence.md` + `docs/research/`(5 分支) 已登记待研。
- **L0 概念粒度口径需先统一**（避免上次 19% 的口径污染）。
- **M5-b 密度曲线**：已判为已知（M5-b 已覆盖 in-cluster 噪声，微降非断崖）；除非用户想验证，否则不再追。

**接下来（建议顺序）：**
1. 把已收敛拍点写进 `memory_unit_spec.md` 升 v1.0 + 写 emo.py（最小子集）。
2. 跑 L0-A2 评测（对比 死规则 19% / oracle 100%）。
3. 换试验机则按 `docs/env/SETUP_env_rebuild.md` 重建环境。
4. 论文补齐（外部基线 / 消融表 / 多 seed 误差线）在 L0 有结果后做。

---

## 📂 文档结构与规约

- **会话记录规约**（`docs/sessions/`）：每次会话 = **三件套**，同一基名：
  `<基名>_正文记录.md`（agent 整理，含决策）· `<基名>_readable.md`（从 jsonl 抽的可读全文）· `<基名>_raw.jsonl`（宿主逐字）。
  基名 = `session_<YYYY-MM-DD>-<NN>_<短主题>`（NN=当天第几场，**多机同天不冲突**；取号规则见 `docs/README.md`）。当前：
  - `session_2026-09-05-1_lab_build_*`（前任：从空目录搭实验 M0–M5）
  - `session_2026-09-05-2_memoryunit_y_正文记录.md`（本期：Memory Unit + Y，三件套已齐）
- **报告规约**：实验报告 `experiment_report_<编号>.md` → `docs/experiment_reports/`。
- docs 全目录见 **`docs/README.md`**。

---

## ⚙️ 运行（换机见 `docs/env/SETUP_env_rebuild.md`）

```bash
uv sync                                   # 清华源装依赖（torch cpu + transformers 供 Y）
uv run python experiments/001_addressing/smoke_embedding.py   # 冒烟（自动下 bge）
uv run python experiments/001_addressing/l0_qwen_smoke.py     # Y 概念归纳冒烟（需先下 Qwen 3GB）
```
- 模型不入库：bge 首次自动下；Qwen 3GB 用 `curl --noproxy '*'` 直连 hf-mirror + 循环 `-C -` 续传（见 env/SETUP §5）。
- 数据自动保存纪律：每次实验落盘 `data/eval/` + 记 `EXPERIMENT_LOG.md` + `git push`。

## 🏗 结构
```
src/tms/            源码包（EMO 待实现）
experiments/001_addressing/   实验脚本（实际逻辑所在）
data/               语料 + 结果（论文素材）
models/             模型权重（不入库）
docs/               交接/会话/规格/环境/报告/研究分支/讨论点
```
