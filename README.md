# TransformerMemorySystem — 认知记忆架构

为「冻结主模型 + 分层持续记忆（**C / M / S 三层**）」体系做机制实证。目标：**发表论文**。
GitHub（**私有**，分支 `main`）：`https://github.com/Cloudtrace0/TransformerMemorySystem`

> 🔴 **术语（2026-09-19 用户裁定，最新）**：架构已改称 **C / M / S 三层**。
> **`C` = Concept Graph**（`C0` 实体 → `C1..Cn` 归纳概念）｜ **`M` = Memory Graph**（旧 `L0-L3` → **`M0-M3`**；**`M1+M2+M3` = 全部 unit**，`M0` 为入口）｜ **`S` = Soul Graph**（旧 `L4` 脱离出来，**单独成层**：思索 / 输出 / 询问方式）。
> 另有 **注入强度分层**：`S` 常驻 ｜ `M1` 直注 ｜ `M2` 待定 ｜ `M3` 不注入。
> **权威定义 → `docs/spec/architecture_cms.md`**（含逐字留档 + 术语换算 + 未定项 U1-U6）。**接班必读。**
> ⚠️ 历史沿革：`L1-L3` 曾在 09-10 由「抽象层级/成熟度」改指「与对话相关程度」（见 `docs/discussions/l0_l3_activation_layers.md`）；**该义现已被 `M1/M2/M3` 覆盖**。
> 本次口径变更的**全库回扫** → `docs/principles/rescan_2026-09-19.md`。
>
> 🔴 **文献锚（2026-09-19 首次建立）** → **`docs/research/related_work_scan_2026-09.md`**：
> 本项目的 **C/M 已被 SYNAPSE（Findings of ACL 2026）** 等高度覆盖；**净差异点为 `S` 层 / 注入强度 / evidence 的关系类型化——而这三块均尚未设计**。
> ⚠️ **引用任何文献前须回原文核对**；该扫描为单次检索，非系统性综述。

---

## ⚡ 当前状态（30 秒）

- ✅ **受控寻址已证明**：显式「概念 + EMO 状态」寻址 recall@1=**1.0**（纯向量 0.35–0.64），大库/时间线/多用户稳健。见 `docs/experiment_reports/experiment_report_001.md`。
- ✅ **L0-A2 已评测**（09-06）：Qwen2.5-1.5B(transformers/CPU) 43 受控句 concept **语义(同轴人审)≈0.49** vs 死规则 0.186（≈2.6×）；state/subject 字面即 ~1.0。教训：**concept 不能按字面打分**。
- ⚠️ **L0-A3 已分析**（09-10）：全 40 段/61 gold 单元。**`report_003` 的数字基于"concept == gold 标签"字面口径，已被判定为口径污染**（见下方红线）→ 「严格 .164 / 大筐率 .705」**不可直接用于论文**。相对可靠的是人工配对的「可定位轴 .295」。见 `docs/experiment_reports/experiment_report_003.md`（头部已加声明）。
- ✅ **L0 提示词迭代已做**（09-10）：三变体对照 → v1 有害、v2 schema 约束有效、v3 骗过指标实际更坏。**「提示词改不掉概念坍塌」这部分仍是实测事实**（受口径影响较小）。
- 🔴 **L0 端到端已做**（09-10，去 gold 注入）：受控 1.0 → 真实 **A 0.444 / C 0.222**（纯向量 0.611）；加候选空回退后 **A 0.722 / C 0.556**。见 `docs/experiment_reports/experiment_report_004.md`（头部已加更正声明）。
  - ⚠️ **但"概念层负收益"这一结论已被推翻**——见下方红线。
- 🔴🔴 **关键更正（09-10 用户指出重大失误）**：原用"concept 是否 == gold 标签"评判概念对错，
  但**概念是服务检索的工具，不是需要匹配标准答案的答案**。实测：
  **两侧概念一致时 recall@1 = 0.889（A）/ 1.000（C）** → **系统本身能工作，损失全来自"两侧用词对不上"**；
  9 条"不一致"中**仅 3 条是真语义错**（2 条同轴、2 条层级可解、2 条弃权）。
  → 违反 `docs/principles/PRINCIPLES.md` **原则一**，详见 `principles/failure_case_2026-09-10_concept_eval.md`。
  → **「概念抽取准确率 .562」「概念层负收益」均为口径 artifact，不可用于论文。**
- ✅ **仍然成立**（不依赖上述口径）：受控 1.0（机制成立）；**两侧不一致是主要失败模式**（硬事实）；`state` 判定 .656（模型固有短板）；概念一致时**排序错 0 条**；**概念图的作用 = 共享轴空间**。
- ⏳ **真瓶颈**：① **两侧概念未共享同一套轴**（主因）；② **抽取质量**（待按新口径重测）；③ **`state` 判定 .656**。⚠️ **样本仅 18 题（每题值 5.6 个百分点），一切结论统计上不显著，须先扩样本。**
- ⚠️ **体系覆盖缺口**（09-10 用户追问）：实验只测了"概念当寻址键"；**"活跃 L1"机制零实现、层级代码建了但 `hop=1` 写死+无 query 用父类（实际测的是平铺单层）、入口是问句非记忆**。见 `docs/discussions/architecture_vs_experiments.md`。
- 🔴🔴 **架构层大讨论（2026-09-12 ~ 09-18，进行中）** —— 详见 `docs/principles/failure_case_2026-09-13_experiment_drift.md` + 三份新讨论稿：
  - **实验体系性偏离已定性**：起点错位（`ROADMAP` P0-1 只写了 (a)，用户原型是 (b)）+ **四机制**（度量便利性反向定义任务 / 可见瓶颈聚光灯效应 / 口径污染自我繁殖 / 无锚）→ **四机制已上收为原则五~九**。
  - **`L1-L3` 重新定义**：**与对话相关程度**（用户裁定，旧义作废）→ `docs/discussions/l0_l3_activation_layers.md`（含 31 问）。
  - **概念边类型**：纵向层级 vs 横向共现，利弊 + 可判定实验 → `docs/discussions/concept_edge_types.md`。
  - **对 (b) 联想式激活的完整理解**（草稿）→ `docs/discussions/b_associative_activation_understanding.md`。
- 🖥 机器（**2026-09-10 复核更正**）：**固定机 i3-4130/8GB = 现在这台**（**数据之家**，只做分析/文档/代码，**不跑 Qwen**，~52s/句）；**试验机 i5-1340P/16GB** 跑全部重实验（单句 ~9s、段落 ~23s、端到端 ~18.6s/条），**每次从 GitHub clone、用完即弃**。⚠️ 旧称「工作机 i5／弱机 i3」**已作废**（用法正好相反），见 `docs/handoff/HANDOFF.md §0`。

---

## 🧭 新 agent 接班路径（按顺序读下去，就能接上手）

> 目标：读完这条路径，你应能说出"之前发生了什么、哪些没弄完、哪些问题待解决、接下来该干嘛"。

0. 🔴 **`docs/principles/PRINCIPLES.md`（最高优先级，先读）** —— 项目最高约束，现**九条**：
   ① 结构服务于需求 ② 实验前声明价值/意义/必要性/参考价值 ③ 结论回指需求 ④ 诚实优先
   **⑤ 任务定义不得由度量方式决定 ⑥ 必须审计"不产生指标的结构" ⑦ 错误口径会自我繁殖（须回扫）**
   **⑧ 漂亮结果比难看结果更危险 ⑨ 实验结果三性审查（数据真实性/必要性/后效性）**
   附**两份**失误案例（**都勿重犯**）：
   `principles/failure_case_2026-09-10_concept_eval.md`（概念评估脱离需求）、
   `principles/failure_case_2026-09-13_experiment_drift.md`（**实验体系性偏离**）。
0.5 🔴 **`docs/spec/architecture_cms.md`（架构权威定义，2026-09-19 新增）** —— **C / M / S 三层**的用户口述定义（逐字留档）+ 术语换算 + 未定项。
   附：**`docs/research/related_work_scan_2026-09.md`**（文献锚，先看 §6 净差异点与 §7 方法学记录）；
   **`docs/principles/rescan_2026-09-19.md`**（本次口径变更的全库回扫）。
1. **本文 README**（你在这）—— 项目是什么、当前状态、接续清单。
2. **`docs/README.md`** —— docs 地图：每个目录放什么、**会话记录规约**（见下）。
3. **`docs/handoff/HANDOFF.md`** —— 交接：角色铁律、立即待办、硬知识、未决点。
4. **`docs/handoff/SESSION_….md`** —— 前任完整记忆（全部讨论/决策/批判）。
5. **`docs/sessions/README.md`**（存储/导出机制 + 索引）→ **按 日期 倒序读 `docs/sessions/` 各天文件夹** —— 看最近一次保存前发生了什么（含"未完成"线索）。
6. **`docs/spec/memory_unit_spec.md`** + `docs/spec/MEMORY_UNIT_DISCUSSION.md` —— Memory Unit 定稿现状与讨论。
7. **`ROADMAP.md` → `PLAN.md` → `EXPERIMENT_LOG.md`**（仓库根）—— 路线 / 实验细则 / 逐次运行记录。
8. 环境：**`docs/env/SETUP_env_rebuild.md`**（换机/试验机重建）。
9. 🖥 **换机了？** → 先看 **`docs/env/MIGRATION_CHECKLIST.md`**（带走什么/重建什么/验证清单/风险）；
   自动核对：`uv run python scripts/migration_check.py`。

> 读完 1–8，按下方"接续清单"从待办 1 继续即可。

---

## 📋 接续清单（上次保存时：未完成 / 待解决 / 接下来）

> 🔴 **2026-09-19 回扫新增（`OPEN_ISSUES` H 段，共 14 项）——最紧急的四条：**
> **H2/H3**：`Material/` 里的两个**架构级决策**（`Concept Graph ⊥ Memory Level` 正交；「逻辑链」事实/关联二分 + 不许混）**从未回灌 `docs/`** → **必须补**（已实际导致误判）。
> **H6**：`Material/` 中 **100+ 条质疑/问题**，`OPEN_ISSUES` 仅登记约 28 项，且对 DS/Grok 四份质疑**基本无逐条回应**。
> **H4/H5**：**方差**（曾被称为"最核心的创新点"）与**点积自然衰减**在最终定义中消失，**无放弃理由记录**（违反原则七）。
> 另有 **H10**：**核心内容向量提取**——DS 与 Grok **一致判定为最致命**，至今未解决（用户 09-19 自述"emo的架构我还没定"）。
> 🔴 **H13（本日精读三篇全文后新增，最要紧）**：**S 层可能已被 `HeLa-Mem`（ACL 2026 Long）的 `User Model`（带 confidence + 证据）+ `Agent Knowledge`（persona / preferences / behavioral patterns）先占** → 此前"S 层是唯一净差异点"的说法**已收回为"待核实"**。
> **H14**：三篇文献报同一个 LoCoMo 却用**三套不可横比的指标**（40.5 / 80.8 / 40.14）→ 本项目**口径必须先冻结，且禁止与文献数字直接横比**。

**未完成（卡在这）：**
0. 🔴 **拍板概念正确性三口径**（**阻塞一切后续评估**）：① 两侧**一致性**算不算达标？② **多标签**是否启用（`[小米粥, 早餐]`）？③ **gold 是否重设**为"用户会怎么问"？→ 未拍板前不得开始依赖"概念正确性"的实验（原则二）。见 `principles/OPEN_ISSUES.md` **A5**。
1. **`src/tms/memory/emo.py` 待写（最小子集）**。spec **v1.0 已落盘**（`docs/spec/memory_unit_spec.md`）；拍点 A1 id、A2 goal 统一三态、A3 C骨R肉、A4 type(relation 保留待实验)、B1 validity 留 S 机制独立、B2 source 可空小参数、B3 modal 不单列 preference、B6 append+supersede 均已收敛，收敛史见 `docs/discussions/memory_unit_convergence.md`。
2. ~~**L0-A3 数据分析**~~ ✅ **09-10 完成**（全 40 段）。⚠️ **数字口径污染待重算**（OPEN_ISSUES **A1**）；遗留 v2 的 .230 未做人工配对。
3. ~~**L0 端到端（去 gold 注入）**~~ ✅ **09-10 完成**（`report_004`），**代码/数据已对齐**（重跑实测 = 离线预演 = 0.444）。⚠️ **核心结论口径污染待重述**（OPEN_ISSUES **A1/A2**）。
4. 🔴 **扩评测集**：现仅 32 记忆/18 query，**每题值 5.6 个百分点** → 所有结论统计不显著，扩到 100+ 题是前提。

**待解决（未决问题）：**
- 🔴 **论文主贡献待拍板**：(a) 概念当寻址键[现有实验足够] / (b) 联想式激活网络[需全新实验] / (c) 两者都写。见 `docs/discussions/architecture_vs_experiments.md`。
- 🔴 **「大筐」从未被定义即被测量**（OPEN_ISSUES **A2**）：初步分析认为其害在"不与 query 侧共享 + 区分度不足"，
  而非"粒度粗"——**若成立，则"消灭大筐"是错误目标**（可解释 v1 为何有害）。**待确认**。
- 🔴 **L0–L3 分层的落地细节未定**（**新增，2026-09-10**）：用户给出新定义（L1-L3 = 与对话相关程度）后，留下 **31 个待澄清问题**（`docs/discussions/l0_l3_activation_layers.md` §3）。**最要紧的是 Q15「问题/需求如何表示」**——整套分层以它为中心，却没有表示法。
- 🔴 **概念边类型待裁定**（**新增**）：纵向层级边 vs 横向共现边要不要并用、如何分权重。见 `docs/discussions/concept_edge_types.md`。
- **Memory Unit 的 `level` 字段归属**：抽象层级 vs 成熟度——⚠️ **2026-09-10 已降级**：`L1-L3` 既已改指"与对话相关程度"，甲乙之争**不再是分层定义问题，而是 `level` 字段内部的设计选择**。见 `docs/discussions/l1_l3_level_definition.md`（已加术语横幅）。
- **relation 并入 attribute 否**：v1.0 暂保留 type，**待实验**（见 `docs/discussions/relation_type_pending.md`）。
- **涌现 / 研究分支**：`docs/spec/plan_emergence.md` + `docs/research/`(5 分支) 已登记待研。
- **M5-b 密度曲线**：已判为已知（M5-b 已覆盖 in-cluster 噪声，微降非断崖）；除非用户想验证，否则不再追。

**接下来（建议顺序）：**
0. ✅ ~~**提交并推送未入库产出**~~ —— **2026-09-10 已完成**（`.git` 存在、GitHub 可用、产出已推送到 `main`）。PAT 一项按用户判定「不会泄露」归档，见 `OPEN_ISSUES` E2。
   ⚠️ **后续纪律**：**GitHub 是两台机器之间唯一的传输通道**——实验做完不 push，试验机 clone 到的就永远是旧版本。见 `HANDOFF §0`。
1. 🔴 **拍板三口径**（见"未完成 0"）—— 阻塞重算与扩样本。
2. **扩评测集到 100+ 题** —— 现结论建立在 18 题上，最紧的科学性问题。
3. **按新口径重算** `report_003` / `report_004`（OPEN_ISSUES A1/A2）。
4. 🔴 **拍板论文主贡献 (a)/(b)/(c)**（见 `discussions/architecture_vs_experiments.md`）。
   ⚠️ **`ROADMAP` P0-1 已于 09-10 改写为「(a)/(b) 两条并列 + 约束」**（默认值不再偏向 (a)）；**该改写按"甲"方案、待你确认**。
5. 🔴 **确认 `ROADMAP` P0-1 采用甲/乙/丙哪一版**（`ROADMAP.md` §0 已标注待确认）。
6. 写 `src/tms/memory/emo.py`（spec v1.0 已就绪）。
7. 论文补齐（外部基线 / 消融表 / 多 seed 误差线）。

---

## 📂 文档结构与规约

- **会话记录规约**（`docs/sessions/`，**每天一个文件夹**）：每次会话 = **三件套**，同一基名，并排放进当天文件夹 `docs/sessions/<YYYY-MM-DD>_<当日摘要>/`：
  ⚠️ **例外：跨天会话**——`_raw.jsonl` 由宿主导出且**不可按天切分**，故**"一次会话 = 一个三件套"优先于"按天分文件夹"**；
  跨天会话**整体以存档日归档为一场**，并在正文记录标注（先例：`session_2026-09-18-1_*`，跨 09-10 → 09-18）。
  `<基名>_正文记录.md`（agent 整理，含决策）· `<基名>_readable.md`（从 jsonl 抽的可读全文）· `<基名>_raw.jsonl`（宿主逐字）。
  基名 = `session_<YYYY-MM-DD>-<NN>_<短主题>`（NN=当天第几场，**多机同天不冲突**；取号规则 + 完整导出/存储流程见 `docs/sessions/README.md`）。
- **报告规约**：实验报告 `experiment_report_<编号>.md` → `docs/experiment_reports/`。
- docs 全目录见 **`docs/README.md`**。

---

## ⚙️ 运行（换机见 `docs/env/SETUP_env_rebuild.md`）

```bash
uv sync                                   # 清华源装依赖（torch cpu + transformers 供 Y）
uv run python experiments/001_addressing/smoke_embedding.py   # 冒烟（自动下 bge）
uv run python experiments/001_addressing/l0_qwen_smoke.py     # Y 概念归纳冒烟（需先下 Qwen 3GB）
```
- 模型不入库：bge 首次自动下（90MB，huggingface_hub 可下）；**Qwen 3GB 必须用 `scripts/download_qwen15_chunked.ps1`**（分块+校验，见 env/SETUP §5.1）——`snapshot_download` 会卡死、`curl -C -` 会截断重来，两者均勿用。
- 数据自动保存纪律：每次实验落盘 `data/eval/` + 记 `EXPERIMENT_LOG.md` + `git push`。

## 🏗 结构
```
src/tms/            源码包（EMO 待实现）
experiments/001_addressing/   实验脚本（实际逻辑所在）
data/               语料 + 结果（论文素材）
models/             模型权重（不入库）
docs/               交接/会话/规格/环境/报告/研究分支/讨论点
```
