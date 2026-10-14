# docs 导航 + 命名规约（v4）

> 给**新 agent / 换机后的你**。仓库根 `README.md` 讲项目与接续；**本文件 = docs 地图 + 全局命名规约**。
> GitHub 私有仓库（分支 `main`）：`https://github.com/Cloudtrace0/TransformerMemorySystem`

---

## 🧭 接班顺序（从仓库根一路读）

> 🔴 **第 0 步（最高优先级，先于一切）：`principles/PRINCIPLES.md`**
> 项目最高约束：**结构服务于需求**；**实验前必须声明价值/意义/必要性/参考价值**。
> 附失误案例 `principles/failure_case_2026-09-10_concept_eval.md`（概念评估脱离需求）、
> `principles/failure_case_2026-09-13_experiment_drift.md`（实验体系性偏离）——**两份都勿重犯**。

1. 仓库根 `README.md`（项目/状态/接续清单）
2. **本文**（docs 地图 + 命名规约）
3. `handoff/HANDOFF.md` → `handoff/SESSION_….md`
4. `sessions/README.md`（存储/导出机制 + 索引）→ `sessions/<日期>_…/` 各天文件夹（按 日期 **倒序**，读最新）
5. `spec/` → 仓库根 `ROADMAP/PLAN/EXPERIMENT_LOG`
6. `env/SETUP_env_rebuild.md`

---

## 📁 目录结构 + 命名规约（全局，新建文件照此）

### 通用规约
- 目录名：小写、语义化。`docs/` 下按类别分：

  | 目录 | 放什么 | 目录内文件前缀 |
  |---|---|---|
  | 🔴 **`principles/`** | **项目最高约束（原则 + 失误案例）——先读这里** | `PRINCIPLES`、`failure_case_…` |
  | `handoff/` | 交接 + 历史记忆 | `HANDOFF`、`SESSION_…` |
  | `sessions/` | 会话记录（三件套） | `session_<日期>-<序号>_<主题>` |
  | `spec/` | 架构定稿 / 讨论 / 方案 | `memory_unit_spec`、`plan_<主题>` 等 |
  | `env/` | 环境重建 / 网络坑 | `SETUP_…` |
  | `experiment_reports/` | 实验报告 | `experiment_report_<编号>` |
  | `research/` | 研究分支种子（未拍板架构想法） | `<分支名>` |
  | `discussions/` | 开放讨论点/矛盾点归档（未闭环问题） | `<主题>` |
  | 🔴 **`Todolist/`** | **待办清单（可勾选）—— 每会话开工/收尾核对** | `README` |

- 文件名：小写 + `snake_case`（会话/短主题用短横/下划线均可）；跨目录引用写 `docs/<目录>/<文件>`。
- 🖥 **机器命名**（另一套全局规约，见 `env/SETUP_env_rebuild.md` **§0.2**）：一律写 `固定机(i3-4130)` / `试验机(i5-1340P)`；
  旧称~~工作机/弱机/强机~~**禁用**。⚠️ 旧文档的「试验机」实指 **i3**，与现行「试验机(i5)」**正好相反**。

> 🔴 **`principles/` 为最高优先级**：与任何文档冲突时以此为准。
> **做任何设计 / 实验 / 结论前，先读 `principles/PRINCIPLES.md`**：
> ① 结构服务于需求（说得出"适应什么、干什么、要达到什么效果"）；
> ② 实验前必须先声明**价值 / 意义 / 必要性 / 参考价值**并冻结口径。

### 🔴 `Material/` → `docs/` 回灌规则（2026-09-19 新增）

> **起因**：`Material/`（仓库上级，约 800KB 的 GPT/DeepSeek/Grok 对话记录）是用户思考过程的原文；`docs/` 是人工提炼。
> **已发生的事故**：`Material/Gpt 003 §10` 于 **2026-09-03** 就确立了 `Concept Graph ⊥ Memory Level`（正交），**但从未回灌 `docs/`**，导致 09-19 会话中研究协同官据 `docs/` 误判项目结构（见 `principles/rescan_2026-09-19.md §2、§5`）。

**规则（三条）**：
1. **影响架构的结论，必须在一个会话内回灌 `docs/`**（放 `spec/` 或 `discussions/`），不得只留在 `Material/`。
2. **回灌时必须标注来源**：`用户` / `GPT` / `DeepSeek` / `Grok`。⚠️ `Material/` 中**大量架构形式化来自模型建议**，不标注则外部判断会被当作作者设计。
3. **`docs/` 落后于 `Material/` 时，以「用户最新口述」为准**，两者都不作权威——权威是用户的当前定义（现为 `spec/architecture_cms.md`）。

### ① 会话命名（关键）——带当天序号
**为何带序号**：同一天可能多台机子各跑一个会话，光靠日期会撞名。
```
基名 = session_<YYYY-MM-DD>-<NN>_<短主题>
NN   = 当天第几场（从 1 开始；01、02… 或 1、2 均可，排序建议补零到 2 位）
```
例：`session_2026-09-05-1_lab_build`、`session_2026-09-05-2_memoryunit_y`

**取号规则（避免多机冲突）**：新建会话前，先 `git fetch` 看远程当天**已存在的最大 NN**，新会话取 **max+1**；不确定就先 pull 再写。

**存放（每天一文件夹）**：同一天所有会话三件套并排放进 `sessions/<YYYY-MM-DD>_<当日几词摘要>/`（如 `2026-09-06_MemoryUnit定稿与换机L0`）；文件名保留完整基名，靠 `-<NN>` 区分场次。

**三件套**（同基名，放同一天文件夹）：
```
<基名>_正文记录.md   # agent 整理：user/assistant 实质往来 + 决策（快读）
<基名>_readable.md   # 从 raw.jsonl 抽的可读全文
<基名>_raw.jsonl     # 宿主逐字（仅 Cherry 能导出）
```
> 📌 完整导出/存储流程（取号 → 宿主 raw → 脚本 readable → 写正文 → 更新索引 → 提交）见 **`sessions/README.md`**。

### ② 实验报告
`experiment_report_<编号>.md`（001 起补零 3 位）→ `experiment_reports/`。编号取已有最大 +1。

### ③ 架构 / 方案 / 交接 / 环境
- spec：`memory_unit_spec.md`、`plan_<主题>.md`、`<主题>_DISCUSSION.md`
- handoff：`HANDOFF.md`（常驻，唯一，随时更新）
- env：`SETUP_env_rebuild.md`（常驻，唯一）

---

## 各目录速查

### handoff/
- `HANDOFF.md` — 交接（立即待办 / 硬知识 / 未决点）——**每次会话后更新**
- `SESSION_2026-09-05_CognitiveMemoryArchitecture.md` — 前任完整记忆（09-05）
- `SESSION_2026-09-06_MemoryUnitSpecResearch.md` — Memory Unit 拍点收敛期记忆（09-06）

### sessions/（每天一文件夹；按 日期 倒序，读最新）
> 存储/导出机制与完整索引见 `sessions/README.md`。
- `2026-09-18_换机复核与架构层大讨论/`
  - `session_2026-09-18-1_env_recheck_arch_discussion_*` — **最新**：换机复核 + 机器角色 + git 闭环 + **实验偏离根因 + 原则五~九 + `L1-L3` 重定义**（三件套齐）
    ⚠️ **本会话跨 09-10 → 09-18**（单一 transcript 不可切分，用户裁定不拆，以存档日归档）
- `2026-09-10_L0端到端与体系覆盖缺口/`
  - `session_2026-09-10-1_l0_e2e_addressing_*` — **最新**：L0-A3 分析 + 提示词迭代 + **L0 端到端（受控 1.0 → 0.444）** + 体系覆盖缺口（三件套齐）
- `2026-09-06_MemoryUnit定稿与换机L0/`
  - `session_2026-09-06-2_env_l0_*` — **最新**：换机环境重建 + L0-A2/A3（三件套齐）
  - `session_2026-09-06-1_memoryunit_spec_*` — Memory Unit spec 拍点收敛 v1.0 + 涌现/研究分支（三件套齐）
- `2026-09-05_实验搭建MemoryUnit与Y/`
  - `session_2026-09-05-2_memoryunit_y_*` — Memory Unit + Y/Qwen + 环境（三件套齐）
  - `session_2026-09-05-1_lab_build_*` — 从空目录搭实验 M0–M5

### spec/
- 🔴 **`architecture_cms.md`（09-19 新增）** — **架构权威定义：C / M / S 三层**（用户口述逐字留档 + 术语换算 + 未定项 U1-U6 + 待澄清点）。**接班必读。**
- `memory_unit_spec.md`（**v1.0**，拍点已收敛；可据此写 `src/tms/memory/emo.py`）
- `MEMORY_UNIT_DISCUSSION.md` — Memory Unit 讨论记录
- `plan_L0_local_llm.md` — L0 本地小模型方案
- `plan_emergence.md` — 涌现路线（09-06 新增）
  > ⚠️ **术语注**：本文件写于 09-06，用旧的 `L1-L3` / `Concept Graph` 命名；**以 `architecture_cms.md` 为准**（`L1-L3` → `M1-M3`）。其 §2 的**涌现判据三条仍然有效**，且是当前"涌现"目标的唯一验收线。

### env/
- `SETUP_env_rebuild.md` — 环境重建 + Qwen 下载 + 网络坑
- **`MIGRATION_CHECKLIST.md`** — 🖥 **换机专用**：带走什么/重建什么/验证清单/风险（自动核对 `scripts/migration_check.py`）

### research/
- `README.md` — 分支索引 + 如何新增
- 🔴 **`related_work_scan_2026-09.md`（09-19 新增）** — **文献锚（本项目首次）**：赛道体量（989 篇/40 产品/23 benchmark）、SYNAPSE / InMind / Nemori / StructMemEval / MemDelta / Zep / Mem0 的位置、**§6 净差异点**、**§7 两次错误推理留档**、§8 待读清单
- 🔴 **`paper_walkthrough_hs.md`（09-19 新增）** — **三篇论文讲解（面向高中读者）**：SYNAPSE / Nemori / HeLa-Mem 逐篇讲透；术语体例 `English [中文]`、公式用 LaTeX、概念逐个讲解；末附**数学要求评估**（够读主干，缺**统计推断**）
- `emergence.md` / `graph_unit.md` / `epistemic_views.md` / `multi_user_branch.md` / `param_dynamics.md` — 待研架构想法

### Todolist/（🔴 待办清单 —— 每会话开工/收尾核对）
- **`README.md`** — **可勾选待办清单**：按"什么解锁什么"分 **6 层**（0 立即可做 / 1 协同官可推进 / 2 待用户拍板 / 3 架构设计 / 4 能力补齐 / 5 实验 / 6 流程与目标）+ **解锁关系图**。
  来源：`principles/OPEN_ISSUES.md`（A–H 段）+ 未定项 U1–U6。**新增问题先入 `OPEN_ISSUES`，再在此处引用编号。**

### principles/（🔴 最高优先级——先读这里）
- `PRINCIPLES.md` — **九原则**：① 结构服务于需求 ② 实验前声明价值/意义/必要性/参考价值 ③ 结论回指需求 ④ 诚实优先
  **⑤ 任务定义不得由度量方式决定 ⑥ 必须审计"不产生指标的结构" ⑦ 错误口径会自我繁殖（须回扫） ⑧ 漂亮结果比难看结果更危险 ⑨ 实验结果三性审查（真实性/必要性/后效性）**
- `OPEN_ISSUES.md` — **全部遗留问题清单**（A 口径 / B 覆盖 / C 统计 / D 工程 / E 文档 / F 待补 / **G 架构待拍板** / 🔴 **H 架构·口径回扫类（09-19 新增，H1-H14）**）
- 🔴 **`rescan_2026-09-19.md`（09-19 新增）** — **原则七的强制留档**：C/M/S 口径变更的全库回扫（R1-R4 四项发现 + `Material/` 100+ 质疑未登记 + 两次错误推理留档 + 未完成清单）
- `failure_case_2026-09-10_concept_eval.md` — 失误案例：概念评估脱离需求（含用户原话）
- **`failure_case_2026-09-13_experiment_drift.md`**（09-12 分析 / 09-13 定稿）— 失误案例：**实验体系性偏离**（起点错位 + 四机制 A/B/C/D + 「漂亮结果更危险」+ **实验结果三性审查**）；四机制已上收为原则五~九

### discussions/（开放讨论点/矛盾点，未闭环）
- `README.md` — 讨论点索引
- `l1_l3_level_definition.md` — L1-L3 level 定位（甲乙模型 + 裁定实验）
- `relation_type_pending.md` — relation 并入 attribute 否（待实验）
- `memory_unit_convergence.md` — Memory Unit 取舍史（B1-B6 + 正交轴纪律）
- `positioning_003.md` — 003 体系定位矛盾（正交 vs 分层）
- **`architecture_vs_experiments.md`** — **体系设想 vs 实验覆盖**（"活跃 L1/向上爬/向下找"追问；层级从未走到、激活机制空白；论文主贡献 (a)/(b)/(c) 待拍）
- **`l0_l3_activation_layers.md`**（09-10 新增）— **L0–L3 分层的用户新定义**（逐字留档）+ 结构化读解 + **问题列表 Q1–Q31**（三轮维护，只增不删）
- **`concept_edge_types.md`**（09-10 新增）— **概念边的类型**：纵向层级 vs 横向共现，利弊分析与可判定实验
- **`b_associative_activation_understanding.md`**（09-10 新增）— 对 **(b) 联想式激活网络**的完整理解（草稿，用户未细看；§2 前提已因 L1 重定义而失效）
- （现有 `spec/MEMORY_UNIT_DISCUSSION.md` 不搬动，此处登记+链接）

### experiment_reports/
- `experiment_report_001.md` — 受控寻址机制成果
- `experiment_report_002.md` — L0-A3 段落级多-unit 提取（阶段一小样：空返回/无隐式推断/大筐/时态误标等现象）
- `experiment_report_003.md` — L0-A3 全量定量分析（40 段）+ 提示词迭代。⚠️ **核心指标口径污染**（头部已加更正声明）：严格/大筐率**不可用**；「可定位轴 .295」(人工同轴)相对可靠。仍有效：提示词三变体、时态归因修正、度量陷阱方法论
- `experiment_report_004.md` — **L0 端到端（去 gold 注入）**：① gold 1.000 / ② 仅state AI .889/.833 / ③ 仅concept AI .611/.389 / ④ **全端到端 .444/.222** / ⑤ **④+回退 .722/.556**（纯向量 .611）。⚠️ **"概念层负收益"已推翻**（头部 + §2.3 均有更正）：**两侧自洽时 recall = A 0.889 / C 1.000** → 系统能工作，损失来自两侧用词不一致

---

## 换机 / 试验机三步

1. `git clone https://github.com/Cloudtrace0/TransformerMemorySystem`（私有需登录）或物理拷贝。
2. 装 **uv + git** → `uv sync`（清华源）。
   ⚠️ **Python 版本以 `uv.lock` 实际解出为准，不要钉 3.11**：固定机实测 `.venv` = **3.14.6**；试验机旧记 = 3.11.9，**两者都跑通**（详见 `env/SETUP_env_rebuild.md` §1）。
3. 新 agent 按本页"接班顺序"读 → 从仓库根 README "接续清单" 待办 1 继续。
