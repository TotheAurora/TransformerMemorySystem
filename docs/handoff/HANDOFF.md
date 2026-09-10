# 交接文档（HANDOFF）— 给接手此项目的新 AI 研究协同官

> 日期：**2026-09-10 更新**（含**同日复核**）｜ 前任交接(09-05) + (09-06) Memory Unit 收敛/涌现/研究分支 + (09-10) 文档一致性修复 + **(09-10 复核) 换机后机器角色重定义 / §0 阻塞降级 / 环境事实标注适用机器** 已并入
> 仓库：**私有** `https://github.com/Cloudtrace0/TransformerMemorySystem`（分支 `main`）
> 接手前**先读 `docs/README.md`**（docs 地图），再按下方顺序读。

---

## 0. 🔴 当前最高优先级（2026-09-10 **复核后降级**）

> ⚠️ **本节原有三条阻塞，复核后两条已消除。** 原因：**用户换了电脑并重新放置了项目**——旧结论属于**上一台机器**，不再适用。
> 复核方式：`uv run python scripts/migration_check.py`（已改为**运行时实测**，不再写死结论；旧版曾出现"同一次运行里 [1] 说有 `.git`、[7] 说无 `.git`"的自相矛盾）。

**先明确两台机器的角色**（🔴 2026-09-10 用户确认，**旧的"工作机/弱机"记法作废**）：

| | **固定机**（现在这台） | **试验机** |
|---|---|---|
| CPU / 内存 | **i3-4130**（2 核 4 线程）/ **8GB** | **i5-1340P**（12 核 16 线程）/ **16GB** |
| 路径 | `D:\Project\TransformerMemorySystem\Workplace\TransformerMemorySystem` | `git clone` 到任意目录，**用完即弃** |
| 身份 | **数据之家**（`data/` 只信这里） | **算力**（跑 Qwen 与重实验） |
| 代码 | 本地仓库（**有 `.git/`**） | **每次从 GitHub 克隆** |
| 不干什么 | ❌ 不跑 Qwen（**~52s/句**，内存紧） | ❌ 不当数据存放处 |

> ⚠️ **旧称换算**：旧文档的「工作机」= 本表的**试验机(i5)**；旧「试验机/弱机」= 本表的**固定机(i3)**。**两个词正好反了**，读 09-10 之前的记录务必换算。
> 📐 **命名规约全文（唯一权威源）**：`docs/env/SETUP_env_rebuild.md` **§0.2** —— 新记录一律写 `固定机(i3-4130)` / `试验机(i5-1340P)`，旧称禁用；历史文档只加术语注、不回改正文。

**三条阻塞的现状：**

| 原阻塞 | 现状 |
|---|---|
| ① 本机无 `.git`，无法 push | ✅ **已消除**：`.git` 存在，`main` 分支，HEAD = 远程 `main` **同一 SHA**（`a0d28ed`），历史完整 |
| ② 连不上 GitHub（SNI 阻断）| ✅ **已消除**：`git ls-remote origin main` → **exit=0**。**不需要代理、不需要 SSH**（旧结论属旧机/旧网络）|
| ③ 09-06 后改动未入库 | ✅ **已解决**（2026-09-10）：90 项产出已 `commit` + `push` 到 `main`，工作区干净、与远程同 SHA |

**→ ✅ 三条阻塞全部闭环。** 未提交产出已入库并推送（`git log --oneline -2` 可验）。
> ℹ️ 推送时实测 GitHub 连接**间歇抖动**：第 1 次 `Could not resolve host` / 超时，**重试即通**。→ **push 失败先重试 2–3 次**，别急着判定网络不通。

> 🔴 **为什么它是硬约束，而不只是"备份"**：**GitHub 是两台机器之间唯一的传输通道。**
> 固定机不 push → 试验机 clone 到的永远是 **09-06 的旧版本**；试验机不 push → 实验产出**回来就没了**。
> 回传优先级：**能 push 就 push；不通就用 U 盘**（拷回清单见 `docs/env/MIGRATION_CHECKLIST.md` §3.5）。

### 0.1 ~~重建 git 仓库并接回远程历史~~ ❌ **已作废，勿执行**

> 本流程是在"本机没有 `.git`"这个**错误前提**下写的。固定机现在有**完整仓库**，照做只会报错
> （`git remote add origin` → `remote origin already exists`），并可能诱导出 `git init` / `--force` 等**危险动作**。
> **保留在此仅作教训存档**：写"环境事实"时若不标注**核实时间 + 适用机器**，换机后就会变成陷阱。
> （同类教训已在 `scripts/migration_check.py` 里修掉：风险项改为运行时探测。）

✅ **现在该做的（固定机）：**
```bash
cd D:\Project\TransformerMemorySystem\Workplace\TransformerMemorySystem
git status && git log --oneline -3     # 确认：main 分支、HEAD=a0d28ed、90 项待提交
git add -A
git commit -m "feat(L0): 09-10 产出入库（report_003/004、principles/、端到端与提示词迭代脚本、数据）"
git push origin main
```
> ⚠️ **推之前确认 PAT 已撤销**：本项目会把会话 `*_raw.jsonl` 导出并入库（见 §0.2）。**撤销后再导出**。
> ✅ `.gitignore` 已含 `.venv/`、`models/`、`*.7z`，不会误传大文件（本机 `models/` **确实存在**且含 Qwen 3GB，已被正确忽略）。
> ✅ `git user.name/email` **本机已配**（TMS Researcher / tms@local）——旧记"未配"已过期。
> 🔴 **绝对不要 `--force`**：会抹掉远程全部实验历史。

### 0.2 🔐 安全：用户曾在本会话**明文贴出 GitHub PAT**
- 该 token **已视作泄露**，用户须**立即到 GitHub → Settings → Developer settings → Personal access tokens 撤销/重置**。
- **切勿**把 token 写进任何文件、remote URL（`https://<token>@github.com/...`）、或提交历史。
- 优先改用 **SSH key** 或 git credential manager。
- ⚠️ **本项目会话会导出成 `docs/sessions/**/session_*_raw.jsonl` 并 push** —— 若在撤销前导出，token 会随仓库历史永久留存。**撤销后再导出**；若已导出，须清理该文件且视 token 作废。
- **2026-09-10 复核**：仓库内 **5 份 `*_raw.jsonl` 扫描 `ghp_` / `github_pat_` 计数均为 0**（当前干净）。
  但含完整 PAT 的 transcript 备份在 `D:\TMS_cherry_sessions_20260910\`——**该目录在固定机上不存在**（留在旧盘/试验机），**token 是否已撤销仍待用户确认**（`principles/OPEN_ISSUES.md` E2）。

---

## 1. 你的角色与铁律（沿用）
- **用户是高中生**，独立研究「Transformer 认知记忆架构」，目标是**发表论文**。
- 技术概念须**通俗 + 类比**；用户靠"问清每个选项在问什么"决策，别替他拍。
- 你是**批判性研究伙伴**：保留反驳权、不迎合、诚实标注、先设计后行动。

## 2. 快速状态（30 秒）
- **（09-06）Memory Unit 拍点已收敛且 spec v1.0 已落盘**（`spec/memory_unit_spec.md`；拍点 A1-A4/B1-B3/B6 见 `discussions/memory_unit_convergence.md`）；剩 `emo.py` 未写；relation/level 挂起待实验；新增 `research/`(5 分支)、`discussions/`(5 讨论点)、`spec/plan_emergence.md`(涌现路线)。
- **已证明**（受控 gold-注入）：显式「概念 + EMO 状态」寻址 recall@1=**1.0**（纯向量 0.35–0.64），大库/时间线/多用户稳健。
- **（09-06 换机后，试验机(i5-1340P)/16GB）L0 大加速**：Qwen2.5-1.5B 概念归纳单句 ~9s（固定机(i3-4130) 约 52s）、段落 ~28s。**L0-A2 已评测**：43 受控句 concept **语义(同轴人审)≈.49** vs 死规则 .186(约 2.6×)；state/subject 字面即 ~1.0。**L0-A3 已做**：段落级多 unit 提取，小样+26 段数据已产出(`report_002`、`data/eval/l0_scenarios_big.out.json`)。（→ 09-10 已补完全 40 段并分析，见下方本日条目）
- **真瓶颈更新**：L0 抽取可行性已证(>规则)；当前剩两难——**概念粒度**（Qwen 泛化大筐→轴不可分）与**隐式 unit 缺口**（1.5B 只抠字面、不做隐式推断，干净结论见 report_002）。
- **（09-10 第二场）L0-A3 分析完成 + 提示词迭代完成**（`experiment_report_003.md`）：40 段/61 gold 单元全量。概念 **严格 .164 / 可定位轴 .295 / 大筐率 .705**；`常做的事` 单标签吞 **12 根轴**。提示词三变体：v1 有害(.115)、v2 schema约束**有效**(.230, 包含匹配 .377)、v3 **骗过指标实际更坏**（`常做的事`→`作息` 张冠李戴）。**结论：概念坍塌是 1.5B 固有属性，提示词改不掉；Concept 层必须外置（schema 驱动）。**
- **硬件（2026-09-10 复核更正）**：**固定机(i3-4130/8GB)= 现在这台**，是**数据之家**，**不跑 Qwen**（~52s/句、内存紧），只做分析/文档/代码；**试验机(i5-1340P/16GB/MX550 不用)** 跑全部重实验（单句 ~9s、段落 ~23s），**每次从 GitHub clone、用完即弃**。⚠️ 旧称"工作机/弱机"**已作废**，见 **§0** 角色表。
- **（09-10）文档一致性修复已做**（根 README/HANDOFF/SETUP/ROADMAP/report_002/MEMORY_UNIT_DISCUSSION + 两份 SESSION 加"快照声明"），**但未入库**（见 §0 git 阻塞）。
- **（09-10 第二场）环境已完整重建**：`uv sync`(torch 2.14.0+cpu/transformers 5.16.1，无 nvidia 包) + `sitecustomize` 已装并验证(IPv4-only/getproxies={}) + bge 90MB + **Qwen 权重 2,944.4MB 已下并校验**(字节精确)。实测单句 ~9s、段落 ~23s（与 09-06 一致）。
- **（09-10 第二场）L0 端到端完成**（`experiment_report_004.md`）：**受控 1.0 → 真实 A 0.444 / C 0.222**（加候选空回退后 **A 0.722 / C 0.556**；纯向量基线 0.611）。2×2 噪声分解：概念 −0.389、状态 −0.111。**排序错 0 条**，失败 78–86% 是「候选空」。**代码/数据已对齐**（重跑实测=离线预演）。
  - ⚠️ **"概念层负收益"这一结论已被推翻**——见下方"重大失误"条目。
- **🔴（09-10 第二场）体系 vs 实验的覆盖缺口**（`discussions/architecture_vs_experiments.md`）：用户设想"L0 记忆→向上爬 L1 概念→向下找其他记忆"。实测：**①"活跃 L1"机制全仓库零实现**（grep `activation/active/confidence/stability` 零命中）；**② 层级建了但从未走到**——所有实验写死 `hop=1`（只向下、不向上），且 **18 条 query 无一使用父类概念** → 实际测的是**平铺单层标签匹配，不是树**；**③ 入口是问句不是记忆**。层级展开可救回 **A 2/9、C 0/14**。→ **论文主贡献需拍板：(a) 概念当寻址键[现有实验足够] / (b) 联想式激活网络[需全新实验] / (c) 两者都写。**
- **🔴🔴（09-10 第二场，最重要）用户指出重大失误 → 已建 `principles/`（最高约束）**：
  - **失误**：`report_004` 用「concept == gold 标签」判"概念对错"，但**概念是服务检索的工具**，非需匹配标准答案 → 违反"结构服务于需求"。`作息→生活习惯` 被误判错（实为同轴可用）；gold 按分类学设计（`谷物`）反而惩罚了更贴近检索需求的输出（`小米粥`）。
  - **新数据（口径修正后）**：A 档 **两侧自洽时 recall@1 = 0.889**、C 档 **1.000** → **系统本身能工作，损失全来自"两侧用词对不上"**。9 条不一致中**仅 3 条是真语义错**。
  - **作废**：`report_004` 的"概念抽取准确率 .562"与"概念层负收益(0.444<0.611)"**口径污染，不可用于论文**（报告头部已加更正声明）。
  - **⚠️ 污染范围不止 004**：`report_003` 的「严格 .164 / **大筐率 .705**」同源受影响（头部已加声明）。其中**"大筐"从未被定义即被测量**——按用户批评，"筐"未必是错（若问"我有什么习惯"，`生活习惯` 反而对）。已登记 `principles/OPEN_ISSUES.md` **A1/A2**，**待按新口径重算**。
  - **完整遗留问题清单**：`principles/OPEN_ISSUES.md`（A 口径 5 项 / B 覆盖 3 / C 统计 1 / D 工程 6(已处理) / E 文档 4 / F 待补 3）。
  - **新增最高原则**（`principles/PRINCIPLES.md`，优先级高于所有文档）：
    ① **所有结构设计都是为了适应需求**——必须说得出"适应什么、干什么、要达到什么效果"；
    ② **每次实验前必须先声明价值/意义/必要性/参考价值**并冻结口径，写不出就不许跑；
    ③ 结论必须回指需求（数字+需求=结论）；④ 诚实优先于好看。
  - **接班第 0 步改为读 `principles/`**（根 README / docs README 已同步）。
- 全部托管私有 GitHub，`main` 分支；`models/` 不入库（重下见 SETUP §5）。

## 3. 立即待办（按序）

**🔴 0. （09-10，先于一切）恢复 git 并 push**：本机非 git 仓库 + GitHub 网络不通 → 按 **§0** 处理（token 已泄露须**先撤销**）。**在恢复入库前，本地所有改动随时可能丢**（解压副本，无版本历史）。

1. **写 `src/tms/memory/emo.py`(最小子集)**：Memory Unit 拍点已收敛——A1 id、A2 goal 统一三态、A3 C骨R肉、A4 type(relation 保留待实验)、B1 validity 留 S 且机制独立、B2 source 可空小参数、B3 modal 不单列 preference、B6 append+supersede。**spec v1.0 已落盘**（`docs/spec/memory_unit_spec.md`，标题即 v1.0）→ 下一步照 spec 写 `emo.py`。
   - relation 并入 attribute 否：v1.0 暂保留 type，**待实验**（见 `discussions/relation_type_pending.md`）。
   - level 归属：挂起待 L1-L3 里程碑；甲乙模型 + 裁定实验见 `discussions/l1_l3_level_definition.md`。
   - subject 厘清：顶层=寻址主锚(单值)，多端点写 content 三元组；owner/subject/source 三轴分离。
   - 铁律：先定骨架/最小子集，别堆字段。
2. ~~**L0-A2 全量评测**~~（09-06 已完成：Qwen 43 句 concept 语义≈.49，见 EXPERIMENT_LOG）。
3. ~~**L0-A3 数据分析**~~（**09-10 已完成**：全 40 段/61 单元。严格 .164 / 可定位轴 .295 / 大筐率 .705；主体 .623；干扰 9 处；重复 3 处。脚本 `l0_a3_analyze.py`，配对表 `data/eval/l0_a3_pairing_big.json`，见 `report_003`）。
4. ~~**（可选）L0 提示词迭代**~~（**09-10 已完成**：v1 有害 / **v2 schema 约束有效** / v3 骗过指标实际更坏。见 `report_003`）。
   - **遗留**：v2 的 .230 是"严格字面"口径，**未做人工配对**，不能直接与基线"可定位 .295"比；若要写进论文消融表，需对 v2 再补一轮人工配对（约 1 轮）。
5. ~~**L0 端到端（去 gold 注入）**~~（**09-10 已完成**，见 `report_004`）：受控 1.0 → 真实 A 0.444 / C 0.222（回退后 0.722 / 0.556）。**代码/数据已对齐**（重跑实测 = 离线预演）。
   - ⚠️ **但核心结论口径污染待重述**（`OPEN_ISSUES` A1/A2）——"概念层负收益"已推翻。
6. 🔴 **（新，先于一切）拍板概念正确性三口径**（`OPEN_ISSUES` **A5**）：① 两侧**一致性**算不算达标？② **多标签**是否启用？③ **gold 是否重设**为"用户会怎么问"？
   → 未拍板前**不得开始**依赖"概念正确性"的实验（原则二）。**它阻塞重算 + 扩样本。**
7. 🔴 **（最紧的科学性问题）扩评测集**：现仅 32 记忆 / 18 query，**每题值 5.6 个百分点** → 所有结论**统计上不显著**，扩到 100+ 题是下结论的前提。
8. 🔴 **按新口径重算** `report_003` / `report_004`（消除已发布结论的污染）。
9. 🔴 **拍板论文主贡献**：(a) 概念当寻址键[现有实验足够] / (b) 联想式激活网络[需全新实验：记忆驱动入口+层级遍历+activation 机制] / (c) 两者都写。见 `discussions/architecture_vs_experiments.md`。
10. **（可选）M5-b 密度曲线补充图**：按批判立场视为已知；除非用户想再验证。
11. **论文补齐**：外部基线/消融表/多 seed 误差线。

> 📋 **完整问题清单见 `principles/OPEN_ISSUES.md`**（20+ 项，按优先级排序）。

## 4. 硬知识（沉淀结论）
- **概念 = 事实维度/取值轴**（作息=熬夜↔早睡 同一根轴、语义可相反）→ 聚类抓不住，需语义理解(Qwen)。
- 寻址关键字段：concept(定位)、state/validity(current/past 选当前)、subject/owner。
- 正交轴铁律：Level≠Time≠Abstraction≠Importance≠Modal≠Validity。
- Memory Unit 骨架 `m=(C,R,T,S,E)`；embedding ⊂ unit；validity 依附 modal。
- 诚实边界：受控结果=gold 注入理想化；"随体量仍有效"真考场在 L0。

## 5. 最近未决点
- Memory Unit：拍点已收敛（见 `discussions/memory_unit_convergence.md`），剩 **relation 并入否 待实验**、**level 甲乙模型 挂起**。
- 涌现 / 研究分支种子：`spec/plan_emergence.md` + `research/`(5 分支) 已登记待研。
- **（09-06 L0-A2 关键方法结论）concept 不能按字面打分**：字面 .186=死规则平手是假象，按"是否同一轴(语义/人审)"才是 .49。判"对"应比**话中重点/同轴**，非字符串相等。
- **（09-06 用户洞察）概念粒度依赖检索需求**：'运动'够不够细，取决于这套记忆里有无需区分的 跑步/球类 子轴；粒度由概念图分层与区分需求定，非固定 gold。→ L0 抽取应"尽量保留可分辨细轴"，由 Concept Graph 分层归类。
- **（09-06 L0-A3）弱模型行为**：Qwen1.5B **不做隐式 unit 推断**（只抠字面）、concept 泛化大筐(习惯/常做的事)、多从句时态易错、会抓琐碎；段落提取需 few-shot 防空返回。
- **🔴（09-10 修正）"多从句时态误标"归因错误 → 实为系统性偏向 past**：19 处时态错**全部 current→past，零反向**（past 召回 **1.0**、current **.587**）。按从句数分组反而不解释（多从句 .717 / 单从句 .600，单从句更差）。**真因**：模型记**字面事件**（"去年学会了滑雪"）而非**当前状态**（"现在会滑雪"）——与隐式缺口**同源**。
  → **实操含义**：按 F4 去教模型"数从句"方向是错的；该教「事件→当前状态」，而那是 1.5B 做不到的。**瓶颈是模型能力，不是提示词。**
- **★（09-10 提示词迭代，度量教训）概念坍塌是 1.5B 固有属性，提示词改不掉**：被要求具体化时只有两条路——**碎片化**（v1：造 `常喝的饮品`，命中反降 .164→.115）或**换一个新筐**（v3：`常做的事`→`作息`，而 `作息` 被用在驾驶/宠物/篮球/烹饪上，**具体但错误**）。唯一有效=v2 把**开放生成改为约束分类**（严格 .230，包含匹配 .377 vs 基线 .180）。
  → **度量教训**：v3 在**可刷分**指标（筐类后缀率/禁用词占比）上全部★最优，在**不可刷分**指标（top1 集中度 .329，最差）上垫底。**只看单一指标会得出"v3 最好"的反向结论**——凡变体提示词里含禁令，禁用词类指标即失效。
- **★（09-10 架构含义）Concept 层必须外置**：若 L0 交给 ~1.5B 级模型，不能指望自由归纳概念。**Concept Graph 不只是存储结构，还是抽取时的约束源**（schema/清单驱动）。可与"粒度依赖检索需求"合并写进论文。

## 6. 环境备注（网络坑）
- **（09-10 复核更正）GitHub 直连可用**：在**固定机**上 `git ls-remote origin main` → **exit=0**，**不需要代理、不需要 SSH**。旧记录"不通 / SNI 阻断 / 需代理 7890"**属上一台机器 + 旧网络**，勿再照搬。判断方法：直接跑 `uv run python scripts/migration_check.py`（会实时探测）。
- 访问 GitHub（代理开启时）需代理(7890)；push 偶断。
- **（09-06 新机两个隐形坑，详见 SETUP §5.2.1）**：①IPv6 黑洞→python 对双栈主机先试 IPv6 挂到超时；②Windows 注册表系统代理 7890 使 httpx/urllib 误走不稳代理(SSL EOF)。**修**：venv 放 `sitecustomize.py`(强制 IPv4 + 屏蔽 getproxies)，脚本存档 `scripts/sitecustomize_net_fix.py`（venv 重建后 `copy scripts\sitecustomize_net_fix.py .venv\Lib\site-packages\sitecustomize.py`）。
- **下 Qwen 3GB（09-10 实测更正，务必用新法）**：`huggingface_hub.snapshot_download` **在本机会卡死**（`.incomplete` 恒 0 字节、进程 CPU 不动）；`curl -C -` 续传**同样不可靠**（实测第二轮把已下的 2.2GB **截断重来**）。
  - ✅ **正确做法**：`powershell -ExecutionPolicy Bypass -File scripts\download_qwen15_chunked.ps1`——按 Range 分块 + **逐块校验字节数** + 追加写入，可反复中断重跑，已存在文件视为有效前缀。
  - 该脚本已**钉死可用 IP** `160.16.86.14`：`hf-mirror.com` DNS 会混入坏 A 记录（`192.42.93.30`/`192.26.92.30` 实测不可达）。
  - 当前实测带宽 **8.9 MB/s**（3GB 约 6 分钟）；`huggingface.co` 仍不通（DNS 无解析 + TLS 阻断），必须走 hf-mirror。
- torch 走清华 = CPU 小包(118MB)；Ollama/llama-cpp 已弃用。
- 模型不入 git：bge 自动下；Qwen 下到 `models/qwen15/`。

## 7. 接手前先读（按序）
0. **本文 §0**（**机器角色** + 未提交产出 + token 安全 —— 当前最高优先级）
1. `docs/README.md`（docs 地图）
2. `docs/SESSION_….md`（前任记忆/决策/批判/待办）
3. `docs/handoff/HANDOFF.md`(本文件)、实验记录在**仓库根** `EXPERIMENT_LOG.md`
4. `docs/sessions/2026-09-05_实验搭建MemoryUnit与Y/session_2026-09-05-2_memoryunit_y_正文记录.md`（Memory Unit+Y）
5. `docs/spec/memory_unit_spec.md`、`docs/experiment_reports/experiment_report_001.md`
6. `docs/env/SETUP_env_rebuild.md`（换机/试验机）
7. 代码：`experiments/001_addressing/`、`src/tms/`
8. 新增(09-06)：`docs/spec/plan_emergence.md`(涌现路线)、`docs/research/`(5 研究分支)、`docs/discussions/`(5 讨论点)；docs 地图已更新(`docs/README.md`)。
9. 本会话(09-06-2,换机+L0)：`docs/sessions/2026-09-06_MemoryUnit定稿与换机L0/session_2026-09-06-2_env_l0_正文记录.md`、`docs/experiment_reports/experiment_report_002.md`(L0-A3 小样现象)、`data/eval/l0_scenarios_big.out.json` + `data/synthetic/l0_scenarios_big.json`(待**固定机(i3-4130)**分析)。

## 8. 和用户继续时怎么开口
**先处理 §0**——**90 项产出未提交**（本机是**固定机**＝数据之家，不 push 试验机就拿不到最新代码）；且用户贴出的 PAT 必须**确认已撤销**。
之后再复述状态并问："接下来是**写 emo.py（待办 1，唯一未做的核心待办）**，还是先更新/导出会话记录（今天产出多且未入库，风险敞口大）？" 中文、通俗、一次一事。
> 注：待办 3/4（L0-A3 分析、提示词迭代）已于 09-10 完成，见 `report_003`。

## 9. 本会话（2026-09-10 **第一场**）做了什么
> ⚠️ 以下是**第一场**的历史记录（当时 L0-A3 分析尚未做）。**当前状态见 §2 / §10。**
- **文档一致性修复**（起因：新 agent 会被过期状态误导）：
  - 根 `README.md`：状态由"L0-A2 未跑/试验机 i3"→**L0-A2 已评测(语义.49)、L0-A3 已跑 26 段待分析、工作机 i5+弱机 i3 双机**；接续清单改为"emo.py 待写 / L0-A3 分析待做"。
  - `docs/README.md`：补 `experiment_report_002`、spec v0.1→v1.0、补登 09-06 会话记忆与 `plan_emergence.md`。
  - `docs/handoff/HANDOFF.md`：修 §7 路径笔误；§0 新增(本日)。
  - `docs/env/SETUP_env_rebuild.md`：机器信息改**双机对照表**；§5.2.1 标题更正为"工作机 i5-1340P"；补 L0 运行命令。
  - `docs/experiment_reports/experiment_report_002.md`：补 §4 阶段二执行现状（26/40 段、空返回 0、分析待做）。
  - `ROADMAP.md`：M5 标 ✅、M7 标 🔶 进行中（原表过期）。
  - `spec/MEMORY_UNIT_DISCUSSION.md`、两份 `SESSION_*.md`：加"历史快照"声明 + 拍点已定标注（历史正文不回改）。
- **git push 受阻排查**：确认非 git 仓库 + GitHub SNI 阻断 + 代理未开（见 §0）。**未做任何 git 操作，未 push**。
- 用户在本会话明文提供 GitHub PAT → 已提示撤销（§0.2）。

## 10. 本会话（2026-09-10 第二场）做了什么
- **环境完整重建**（换网后）：`uv sync`（torch 2.14.0+cpu，无 nvidia 包）/ `sitecustomize` 装好并验证 / bge 90MB / **Qwen 2,944.4MB 下载并字节校验**。实测单句 ~9s、段落 ~23s。
- **L0-A3 补跑**：给 `l0_qwen_scenario.py` 加 **`--resume`**（跳过已跑段，不重做），补完 S27–S40 → 全 40 段。
- **L0-A3 全量分析**（待办 3 完成）：新建 `l0_a3_analyze.py` + 人工配对表 `l0_a3_pairing_big.json`（40 段 61 项**附判据，可逐条审计**）。
- **提示词迭代**（待办 4 完成）：新建 `l0_prompt_variants.py`（v1/v2/v3）+ `l0_variant_compare.py`（**主指标选不可刷分者**）。
- **产出**：`docs/experiment_reports/experiment_report_003.md`、`EXPERIMENT_LOG.md` 追加 3 行 + 观察段、`data/eval/` 新增 5 个数据文件、`scripts/download_qwen15_chunked.ps1`。
- **修正既有记载**：① report_002 F4「多从句时态误标」→ 实为系统性偏向 past（见 §5）；② `EXPERIMENT_LOG` 中 L0-A3 的 26 段口径 → 全 40 段。
- **物理备份已做**：`D:\TransformerMemorySystem_20260910.7z`（1.26 MB，排除 `.venv`/`models`；**SHA256 逐文件核对 100/100 一致**）。⚠️ D: 是 **U 盘**（29.3GB FAT32，剩 17.2GB），非本地第二块盘——备份介质本身也会丢，仅作临时保险。
- **git 仍未恢复**（用户两次选择暂缓）→ **本次全部产出无版本保护**，见 §0。
  > ⚠️ **（2026-09-10 复核更正）本条已过期**：当时是在**旧机器**上判断的。换机后固定机的 `.git` **存在且与远程同 SHA**，GitHub 也**直连可用**——唯一遗留是这 90 项**未提交**。见 **§0 / §11**。

---

## 11. 本会话（2026-09-10 **第三场**：换机后复核）做了什么

**起因**：用户告知「**我换过电脑了**」→ 触发对 §0 全部"环境事实"的重新核实。

### 11.1 核实结果（全部为实测）

| 项 | 旧记（上一台机器） | 实测（固定机 i3-4130） |
|---|---|---|
| `.git` | ❌ 无，无法 push | ✅ **有**，`main`，HEAD `a0d28ed` = 远程同 SHA |
| GitHub | ❌ TLS 被重置（SNI 阻断）| ✅ **直连可达**（`git ls-remote` exit=0）|
| 未提交产出 | 09-06 后全部 | 🔴 **90 项**（唯一遗留）|
| `.venv` | 需 `uv sync` 重建 | ✅ **可直接用**（torch 2.14.0+cpu / transformers 5.16.1）|
| Python | 3.11 | **3.14.6**（`D:\Apps\Python`）|
| Qwen 权重 | 需重下 | ✅ 3,087,467,144 字节，**精确匹配** |
| `sitecustomize.py` | 必须重装 | ❌ 未装，**当前也不需要**（未复现旧症状）|
| `models/qwen/` | — | 🗑 **2.10 GB 死重，整目录可删**（llama-cpp 已弃用；`.gguf` 1.12GB + `.incomplete` 残档 0.99GB）|

### 11.2 机器角色重定义（用户确认）

- **固定机 = 本机 i3-4130/8GB**：**数据之家**，`data/` 只信这里；做分析/文档/代码；**不跑 Qwen**。
- **试验机 = i5-1340P/16GB**：**每次从 GitHub clone**，跑 Qwen 与全部重实验，**用完即弃**。
- 🔴 **GitHub = 两机唯一传输通道** → 「实验落盘 + 记 LOG + **push**」是**管线**，不是备份习惯。
- **回传优先级**：能 push 就 push；不通则 **U 盘**拷回（`MIGRATION_CHECKLIST.md` §3.5）。
- ⚠️ **旧称作废**：旧「工作机」= 新**试验机(i5)**；旧「试验机/弱机」= 新**固定机(i3)**。**两词正好反了。**

### 11.3 改动清单

| 文件 | 改了什么 |
|---|---|
| `docs/env/SETUP_env_rebuild.md` | §0 重写为**角色分工**（含 GitHub 通道硬约束）；§1 Python 版本改实测；§5.1/§5.2 标注适用机器；§5.2.1 加"**先判适用性，别默认要修**"；§7 拆成**试验机 clone / 固定机 pull**两份；§9 补 push |
| `docs/env/MIGRATION_CHECKLIST.md` | 全文按角色重写；§1 改为**搬运纪律**（第 1 项＝开工前先 `git log` 核对版本）；§3.5 新增 **U 盘回传清单**；§5 实测记录换固定机；**风险表 R1/R3 标"已消除"、新增 R8（试验机可能拿到旧代码）** |
| `docs/handoff/HANDOFF.md` | §0 从"三条阻塞"降级为"**只剩未提交**"+ 角色表 + 旧称换算；§0.1 重建流程**标注作废**（保留作教训）；§0.2 补 PAT 扫描结果；§2 硬件行、§6 网络坑、§7/§8 同步 |
| `scripts/migration_check.py` | ① **修 GBK 崩溃**（`sys.stdout.reconfigure`）；② **[7] 风险项改为运行时探测**（`.git`/remote/未提交数/领先落后/GitHub 可达性/transcript/残留死重），**不再写死**；③ [6] 拆两机步骤；④ 新增 `--no-net` |

### 11.6 机器命名规约（用户要求「规定好以后的命名方式」）

**规约全文＝唯一权威源**：`docs/env/SETUP_env_rebuild.md` **§0.2**。要点：

1. **只允许两个角色名**：`固定机(i3-4130)`（数据之家）、`试验机(i5-1340P)`（算力）。**角色名 + 硬件代号两个都写**——角色稳定、硬件会换。
2. **旧称禁用**：~~工作机~~、~~弱机~~、~~强机~~、~~新机/旧机~~。⚠️ 最危险的坑：**旧「试验机」指的是 i3，与现行「试验机(i5)」正好相反**。
3. **换机时**：只改 §0.2 的"当前机器"列 + 追加一行**变更记录**，角色名不动。
4. **历史文档不回改正文**，但**必须加术语换算注**。
5. **新记录表头模板**：`> 日期 ｜ 机器：试验机(i5-1340P) ｜ 角色：算力 ｜ 推理：CPU`。

**已按规约改名的文件**：`report_002/003/004`（工作机 → 试验机(i5-1340P)）、`EXPERIMENT_LOG.md`（2 处）。
**已加术语注（正文不动）**：`docs/handoff/SESSION_2026-09-05_*.md`、`SESSION_2026-09-06_*.md`、`docs/sessions/README.md`（覆盖全目录）。

### 11.4 教训（已写入文档，防再犯）

> **"环境事实"会腐烂，且会腐烂进代码。**
> `migration_check.py` 旧版在**同一次运行**里 [1] 实测输出"`.git` 存在: 是"、[7] 又硬编码"🔴 无 `.git`"——自己打自己脸。
> → 对策：**环境事实必须标注「核实时间 + 适用机器」，能探测的绝不写死。**

### 11.5 仍未做

- ✅ ~~90 项产出仍未提交~~ → **已完成**：已 `commit` + `push` 到 `main`，工作区干净、与远程同 SHA（见 §0）。
- 🔴 **PAT 是否已撤销仍待用户确认**（§0.2）。
- ⚠️ 固定机 **5 个会话 transcript 未导出**到 `docs/sessions/`。
- ✅ **~~`git status` 里 `data/` 多个 JSON 显示为 modified~~ —— 已核实，是行尾噪声，非损坏。**
  **结论**：`core.autocrlf=true`（本机全局配置）。`git status` 里 **90 项**中，**真正有内容差异的只有 18 个文件**（`git diff --numstat` 可验），其余是 **CRLF/LF 行尾差异**——`git diff` 对它们**输出为空**。
  18 个有实质改动的文件全部可解释为 09-10 的工作（含 `data/eval/l0_scenarios_big.out.json` +239 行＝L0-A3 补跑 S27–S40，与 §10 一致）。
  **→ 换机拷贝未造成静默损坏。**
  ⚠️ 提交时 git 会把行尾统一（commit 会显得很大），**属正常**；`.jsonl` 转 CRLF 不影响 JSON 解析。
