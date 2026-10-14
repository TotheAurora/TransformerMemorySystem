# 文献扫描 · 本项目的实际位置（2026-09-19）

> 状态：**首次文献锚定**（此前全仓库零文献引用）
> 起因：2026-09-19 讨论中确认——`docs/` 与 `Material/` **800KB 内没有任何一篇真实论文引用**；「与已有方向的关系」均为凭印象书写。
> 方法：网络检索（web_search / advanced_search / platform_search）+ 抓取 arXiv 摘要与部分全文。**未做系统性综述。**
> 关联：`docs/spec/architecture_cms.md`（C/M/S 定义）· `docs/principles/rescan_2026-09-19.md`（回扫）· `docs/principles/OPEN_ISSUES.md` H 段

---

## 0. 一句话结论

> **本项目的 C（概念图）与 M（记忆图 + 激活式爬取）已被 2026 年的论文高度覆盖；S（Soul Graph）与「注入强度分层」目前未找到先占者；而项目自认的核心差异点「涌现」尚无实现，也无先占者可比。**

---

## 1. 赛道的真实体量（先看尺度）

| 项 | 数量 | 来源 |
|---|---|---|
| 论文 | **989 篇**（2026-05 抓取基线，另加人工雷达） | [`Snseam/awesome-agent-memory`](https://github.com/Snseam/awesome-agent-memory) |
| memory 产品 | **40 个**（Mem0 / Letta / Zep / Graphiti / EverOS / MemOS / Supermemory …） | 同上 |
| benchmark | **23 个** | 同上 `benchmarks/index.md` |
| 元综述 | 6 份 | 同上 |
| 主流 taxonomy | **3 套并存**（arXiv 2512.13564 / arXiv 2603.07670 / TsinghuaC3I） | 同上 `docs/taxonomy.md` |

> ⚠️ **该仓库为单一维护者抓取（关联 Ymem 项目），非同行评审来源**；仅用于判断赛道拥挤程度，**不可作为论文引用**。另有至少 4 个平行 awesome 榜单（TeleAI-UAGI / IAAR-Shanghai / LikeACloud7 / mpjivdc），本身即拥挤度的旁证。

---

## 2. 直接覆盖 C / M 的工作（威胁最高）

### 2.1 SYNAPSE —— arXiv [2601.02744](https://arxiv.org/abs/2601.02744)，**Findings of ACL 2026**

**机制（与 C/M 逐项对应）**：

| 它的部件 | 参数 | 对应本项目 |
|---|---|---|
| Episodic Node `(c_i, h_i, τ_i)` | 一轮交互一个 | **memory unit（EMO 结构的点）** |
| Semantic Node（LLM 抽取实体/概念） | 每 **N=5** 轮触发 | **concept** |
| **Abstraction Edge**（episode ↔ concept 双向） | `w = 0.8`，同 N=5 窗口内 | **unit↔concept 连接 → concept 间联通（投影）** |
| **Temporal Edge** | `w = 1.0` | ❌ 本项目缺 |
| **Association Edge**（concept↔concept 直连，由 embedding 相似度建） | `w = sim`，`>0.92` 且 ∈ Top-15 | ❌ 本项目缺（且按其纪律**不该这样做**） |
| 边剪枝 / 节点 GC | Top-**15** 入边；激活 `< ε=0.01` 连续 **W=10** 窗口归档；`\|V\| ≤ 10,000` | ❌ 未设计 |
| 激活 | `u_i(t+1) = (1-δ)a_i(t) + Σ_j S·w_ji·a_j(t)/fan(j)`；`S=0.8`、`δ=0.5`、`fan(j)=`出度 | 本项目"联通爬取" |
| 侧抑制 | `û_i = max(0, u_i − β·Σ_{k∈𝒯_M}(u_k−u_i)·I[u_k>u_i])`；`β=0.15`、`M=7` | 本项目"抑制"（仅有概念，无形式） |
| 激活函数 | `σ(γ(û−θ))`；`γ=5.0`、`θ=0.5`；迭代 **T=3** 收敛 | — |
| 排序 | `S(v_i)=λ1·sim+λ2·a_i(T)+λ3·PageRank(v_i)`；`λ={0.5,0.3,0.2}`，`k=30` | — |
| 拒答门控 | `C_ret < τ_gate=0.12` → 预拒答 | 可借鉴：**M2 是否注入的判据** |

**结果**：LoCoMo，`N_total=1540`。`Avg*=40.5`（第 1 名），Multi-Hop **35.7** / Temporal **50.1** / Open 25.9 / Single 48.9 / Adversarial **96.6**。对比：Zep 39.7、MemoryOS 38.0、LangMem 34.3、A-Mem 33.3、MemGPT 28.0、GraphRAG 18.3、MemoryBank 6.3。token ≈ **814** vs full-context ≈ **16,910**（−95%）。

**消融**：`(−)Activation Dynamics` **−10.0**｜`(−)Node Decay` **−9.8**（Temporal 50.1→**14.2**）｜`(−)Graph Structure` −7.6｜`(−)Fan Effect` −4.4｜`(−)Lateral Inhibition` −1.1｜**Vectors Only −15.3**。

**🔴 它自己承认的失败模式（附录 E.2）**：查询 *"What color was John's jacket?"* → Top-1 为 hub 节点（0.85），**目标 0.11 被侧抑制剪掉**；诊断：**高度数 hub 过度激活压死弱连接细节**。

**→ 对项目的三点含义**：
1. **C/M 与它高度同构**（含"unit 作边使 concept 联通"的投影思想）。
2. **它的入口仍是 query 触发**（Dual Trigger 从 query 出 anchor）→ **本项目"入口是记忆/子问题"是真实分歧**（见 §4.1）。
3. **它的 Association 边用"相似度>0.92"当语义关联** → 按本项目 `003 §八` 的纪律这是**无依据的边**，本项目路线在这一点上更严格，但必须自己回答"边从哪来"。

### 2.2 其他覆盖 C/M 的工作

| 工作 | 位置 | 关系 |
|---|---|---|
| **Mem0** arXiv [2504.19413](https://arxiv.org/abs/2504.19413) | 生产级记忆层 + graph 变体；LOCOMO 上对 **6 类基线**横评 | 🔴 **其 graph memory 仅比 base 高 ~2%** ← 对"概念图有多大价值"的间接反证 |
| **Zep** arXiv [2501.13956](https://arxiv.org/abs/2501.13956) | **时序知识图谱**（Graphiti）；DMR 94.8% vs MemGPT 93.4%；LongMemEval 最多 **+18.5%**、延迟 −90% | 🔴 抢占"取当前事实 / 时间线 / validity" |
| **MAGMA** arXiv 2601.03236 | 多图 agentic memory（9 榜中 6 榜，榜首） | 图记忆已"多图化" |
| **H-MEM** / **G-Memory** | 层级记忆 | 抢占"分层" |
| **AriGraph**（Anokhin 2025） | KG 世界模型 + 情节记忆 | 抢占"概念图+记忆"二部结构 |

---

## 3. 直接覆盖 evidence / 关系 / 记忆动力学的工作

> **2026-09-19 更新**：Nemori 与 HeLa-Mem 已**全文精读**（见 §3.1/§3.2）。以下为逐条结论。

| 工作 | 时间 | 关系 |
|---|---|---|
| **Nemori** arXiv [2508.03341](https://arxiv.org/abs/2508.03341) | 2025-08（v4 2026-04） | 写路径守门人：预测误差 = 值得记住的信号。**摘要第一段直接批判本项目的方法论立场**（见 §5.2）。全文见 **§3.1** |
| **HeLa-Mem** ACL 2026 Long (pp.13757–13769) | 2026 | **Hebbian 学习 + 联想记忆 + 扩散激活**。**与本项目 M 层最接近**。全文见 **§3.2** |
| **LifeFuse-Mem** arXiv 2609.12436 | **2026-09** | lifecycle-aware state fusion，**防"临时覆盖"** ← 本项目 `append + supersede` |
| **A-TMA** arXiv 2607.01935 | 2026-07 | **解耦 state-aware memory 失败** ← 本项目"失败拆侧" |
| **MemoryBank** | 2023 | 艾宾浩斯遗忘曲线 |

### 3.1 Nemori 精读结论（全文，含附录 A–D）

**两条接口**：`Evoke(·)`（读侧）/ `Consolidate(·)`（写侧）→ **management-agnostic**，可接第三方（附录 A 给三种接法：扁平总结 / Naive RAG / **截获宿主 context buffer**）。

**模块一 Episodic Memory Integration**：
- `Local Message Partitioning`：缓冲满 `w` 条触发；`𝒫_par` 判据 = topic change（最高优先）/ intent transition / **间隔 >30 分钟** / 结构信号 / relevance <30%；原则"**When in doubt, split**"；单 episode 典型 **2–15 条**
- `Narrative Episode Generation`：`(N_j,c_j)←LLM`，**`v_j ← f_emb(c_j‖N_j)`（嵌入叙事而非原文）**；消融证明叙事嵌入优于原文
- `Associative Memory Integration`：cosine Top-**`K_e=5`** → `𝒫_sel`（角色："episodic memory merge decision expert"）判 merge/new；**merge 判定**：同一 event/session ∧ 时间接近 ∧ 主题延续 ∧ 不混事件；**`>1 hour` 不合并**；merge 后 **supersede**，叙事**重嵌入**、原文只拼接

**模块二 Semantic Knowledge Distillation（灵魂）**：
```
𝒮_in ← Top-K_s{ S_r | sim(v_in,u_r) > τ },  τ=0.70
P̂_in ← f_LLM(𝒫_ant ‖ c_in ‖ 𝒮_in)        # 🔑 只给 cue + 已唤起上下文，不给原始情节
𝒦_in ← f_LLM(𝒫_dis ‖ P_in ‖ P̂_in)        # 抽"偏离或超出预测"的知识
(δ,idxs,k_μ) ← f_LLM(𝒫_con ‖ k_q ‖ {k_h}),  δ ∈ {new, merge, conflict}
```
> 🔴 **关键**：**"预测误差"不是标量**——全文**无数值公式、无蒸馏阈值**；`d`（蒸出几条）由 LLM 自定、**无上限**。唯一阈值 `τ=0.70` 属 `Evoke`。
> 作者未在 `𝒫_ant` 中给原始情节，**这是防泄漏的关键设计**（否则"预测"退化为"抄写"，误差恒零）。

**结果（LoCoMo，LLM-judge）**：gpt-4.1-mini **80.8** / gpt-4o-mini **73.0**；Full Context **80.6 / 72.3** → 原文自述 *"**slightly exceeds** Full Context"*。
🔴 **它赢在成本不在准确率**：LLM 调用 920.6→**373.2（−59.5%）**；总 token 1010.2→**322.9（−38.7%）**；检索期 token **−88%**。
**LongMemEval_S**：55.0→**64.2** / 65.6→**74.6**；token 少 95–96%。

**消融与⚠️问题**：
- `w/o semantic`：4o-mini **−25.1%** vs 4.1-mini **−4.8%** → 🔴 **跨 backbone 极不一致**
- `w/o episodic`：−11.0% / −7.3%｜预测误差 vs 直接蒸馏：+25.0% / +14.4%｜**原生管理开关："minimal impact"**（64.6 vs 65.0）
- ⚠️ **同文口径不一**：LoCoMo 24K vs 9K vs 101K；⚠️ **`w/o p` 无定义**；⚠️ **`w` 默认值未给**（只给 5–40 消融）

**Limitations（原文两条）**：① **只管蒸馏，管理与检索用 naive**，*"should be understood as reflecting this design scope rather than the ceiling"*；② 接口目前**概念性**，集成需 case-by-case。附录 B.2 承认 **Open Domain 低于 baseline**（差 6.8%/3.8%，归因依赖 backbone 世界知识）。

### 3.2 HeLa-Mem 精读结论（全文 13 页，含附录 A–E）

**记忆单元双层**：
- **情节图**：节点 = 原文 + embedding + 时间戳 + 抽取关键词 + 说话人角色；边 = associative connections（权重=关联强度）；**初始"连续轮次以小权重相连"**；**粒度 = 单 turn**
- **语义存储（三类）**：**User Model**（含 **confidence + 证据**）｜ **Factual Memory**（绝对时间戳）｜ **Agent Knowledge**（**persona / preferences / behavioral patterns**）；每条带 **traceable evidence links 指回源轮次**

🔴 **HeLa-Mem 的 Hebbian 更新（对本项目最直接可用）**：
```
w_ij^(t+1) = (1−λ)·w_ij^(t) + η·I( v_i, v_j ∈ K_t )
λ = 0.995（synaptic decay）,  η = 0.02（active reinforcement）
```
→ **强化只发生在"检索共激活"时，非编码时**；衰减由 `(1−λ)` 承担。
⚠️ **两个时间尺度混用**：`λ` 按**检索次数**衰减，而 `γ(v)=exp(−Δt/τ)`（`τ=60 days`）按**墙上时钟**；**未给权重上限/归一化/裁剪**。

**Reflective Agent 二职**：
- **Hub Detection**：`D(v_i)=Σ_{j∈N(i)} w_ij > δ_hub` → 触发 **Hebbian Distillation**（hub + 强连接邻居交 LLM 合成 declarative semantic entries）
- **Adaptive Forgetting**：**合取**三条件（总边权 `<δ_prune` ∧ 静默 `>δ_age` ∧ 近期零访问）

**检索三阶段（仍 query 触发）**：
```
S_base(v_i) = ( sim(q,e_i) + α·keyword_match ) · exp(−Δt/τ)
S(v_j)      = S_base(v_j) + β·Σ_{i∈N(j)} S_base(v_i)·w_ij     β=0.1
R_final     = Top-k(S_base) ∪ Top-m( S | v ∉ Top-k )          # "flip path", m=3
```
→ 🔑 **"flip path" 专捞"基础激活低、靠扩散才浮上来"的节点**，**功能上直指 InMind 的隐式关联盲区**。

**结果**：LoCoMo（1,986 QA）GPT-4o-mini 多跳 **40.14** / 时序 47.29 / 开放 **29.70** / 单跳 **51.89**，token **1,010**；Avg Rank 三 backbone **1.25 vs MemoryOS 2.25**；LongMemEval-S 总 ACC **65.40**（> A-MEM 62.60 > NaiveRAG 61.00）。
⚠️ **非每格最优**：Qwen2.5-14b 多跳 36.59<MemoryOS 38.19；Qwen2.5-3b 开放 12.24<MemoryOS 13.57；LongMemEval-S 单跳 78.85<NaiveRAG 85.90。

**消融（GPT-4o-mini，F1 均值）**：Full **34.74** → **w/o Forgetting 34.28（"minimal impact"，归因 ~300 轮未饱和）** → w/o Spreading 32.19 → **w/o Reflective Agent 29.87（掉最多）**。
> 🔴 **`w/o Forgetting` 几乎无影响——这是它自己交出的、对"遗忘/降舱/分层"最不利的证据。**

**Limitations（原文两条）**：① **cold start**（Hebbian 权重需历史累积，早期收益弱；未来用语义相似度初始化）；② **质量依赖底层 LLM**，蒸馏幻觉会**传播进长期存储**。
⚠️ **超参不完整**：`α`、`δ_hub`、`δ_prune`、`δ_age` **正文未给数值**；**`θ` 未出现在任何正文公式中** → **复现性问题**。⚠️ GitHub 仓库抓取失败，**未核实**。

### 3.3 🔴 三方对照：同一个问题，三种解法

| | **SYNAPSE** | **Nemori** | **HeLa-Mem** |
|---|---|---|---|
| 路径 | **读**（检索/排序） | **写**（什么值得记） | **读写都做** |
| 核心算子 | 扩散 + 侧抑制 + fan effect | **预测误差**（实际 vs 预期图式） | **Hebbian 共激活 + 扩散** |
| 高层是什么 | **concept 节点**（无分级） | **自然语言 knowledge 记录** | **自然语言 declarative entries** |
| 高层怎么来 | LLM 每 5 轮抽 | 预测误差蒸馏 | **Hub 超阈值 → LLM 蒸馏** |
| **concept 间爬取** | ✅ Abstraction/Association 边 | ❌ | ❌（扩散在 **unit↔unit 直接边**） |
| **可累积概念节点** | 🟡 有节点、无分级 | ❌ 记录不可攀爬 | ❌ 记录不可攀爬 |
| 遗忘 | `δ=0.5` + GC | 无（管理 naive） | `λ=0.995` + 三条件剪枝 |
| 入口 | query | query | query |
| LoCoMo 口径 | **`Avg*`（排除对抗）** | **LLM-judge** | **4 类 F1** |

> 🔴 **方法学警告**：**三篇都在 LoCoMo 上，却用了三套口径（40.5 / 80.8 / 40.14 不可横比）。**
> 这是 **MemDelta** 核心警告的现场实例。→ 本项目做实验时**口径必须先冻结并写明**（`PRINCIPLES` 推论 2.2）。

**三句话总结**：SYNAPSE =「不是找相似，而是让能量在图上流」；Nemori =「能被预测的就是冗余的」；HeLa-Mem =「一起被用到的，就连得更紧」。

---

## 4. 覆盖「无 query / 联想」的工作（对本项目 (b) 命题的威胁）

| 工作 | 时间 | 关键内容 |
|---|---|---|
| **Keep It InMind (InMind)** arXiv [2607.24368](https://arxiv.org/abs/2607.24368) | 2026-07 | 🔴🔴 **把"隐式关联盲区"做成了 benchmark**：`125` 任务、专家验证、10 个生活领域、113 项有可引来源。点破「**一条被需要的记忆会与需要它的 query 相似**」这一隐含假设；举例：**坚果过敏 → 马卡龙（杏仁粉）**，两段文本"**没有任何 retriever 能看见的共享线索**"。**数字**：记忆在上下文中 → **84.0%**；必须检索 → 6 个 vector/graph/agentic 系统**最多 14.4%**（尽管按需召回同样事实可达 100%）；embedding 维度 ×8 **gap 基本不变**。**结论：失败在 query-conditioned 接口本身**。**留下的 open problem：routing——决定哪些事实必须保持可见** |
| **SYNAPSE** | 2026-01 | 扩散激活（query 触发） |
| **RippleMem** arXiv 2608.13334 | 2026-08 | "从孤立检索到**联想回忆**" |
| **TriggerBench** arXiv 2606.23459 | 2026-06 | **前瞻记忆（prospective memory）**——无 query 触发 |
| **T-Mem** arXiv 2606.15405 | 2026-06 | "记忆应**预判**，而非归档" |
| **Locomo-Plus** ACL 2026 (long 1150) | 2026 | "**超越事实**的认知记忆评测"——"记忆常常**约束行为**而非回答显式事实查询" |
| **Spontaneous Retrieval from Long-Term Memory for a Cognitive Architecture** | **AAAI 2015** | "**自发、无线索检索**"的首次功能评测 ← **该概念 2015 年即存在** |

**→ 「无 query 联想」不是空白：实现（SYNAPSE）、尺子（InMind）、概念源头（2015）均已有人占位。**

---

## 5. 评估 / 方法论：本项目最自豪的洞察已被系统化

### 5.1 MemDelta —— arXiv [2606.29914](https://arxiv.org/abs/2606.29914)（2026-06）

**"Controlled Baselines and Hidden Confounds in Agent Memory Evaluation"**：问"报告的记忆增益**究竟是架构造成的，还是混杂造成的**"（混杂 = LLM / embedding / 检索管线 / 写路径成本）。协议：LongMemEval-S 上**一次只改一个组件**、跨模型家族；建议**固定 embedding 模型**、**按模型家族分层**、**先报告写路径成本**，然后才谈"归因给记忆架构"。

> 🔴 **本项目 `failure_case_2026-09-10`（"concept == gold"口径污染）是它的一个特例。**
> 即：**"口径污染"本身不再是本项目可宣称的贡献**；但 MemDelta 提供了现成的**评估纪律**，可直接用于本项目未来的口径冻结。

### 5.2 Nemori 对本项目方法论的直接批判

Nemori 摘要原文（逐字）：

> *"Existing approaches rely on predefined heuristics such as **importance scores, emotional tags, or factual templates**, encoding **designer intuition** rather than learning from the data itself."*

**→ 本项目的人工 concept schema、人工 EMO 字段、手写 `parent` 树、人工 gold，全部落在它批判的范围内。** 这是**方法论立场层面**的对抗，不是撞车。

### 5.3 StructMemEval —— arXiv [2602.11243](https://arxiv.org/abs/2602.11243)（v3 2026-09-10）

HSE / Yandex / YSDA / NES。测 **memory structure organization**：能力轴 `memory_structure_selection` / `structured_state_tracking` / `task_specific_organization`；任务族 = 事务流水账 / 树（家谱、公司层级）/ 状态跟踪 / 推荐；**51 scenarios + ≥200 tasks**，代码 [yandex-research/StructMemEval](https://github.com/yandex-research/StructMemEval)。

**两条关键结论（原文）**：
1. **"memory agents can reliably solve them if prompted how to organize their memory"**；
2. **"modern LLMs often do not recognize the memory structure unless prompted to do so"** —— *"LLMs that can solve abstract algorithmic tasks often fail to recognize the same structure patterns in the wild."*
3. 并引 **EMem（Zhou & Han 2025）**：**简单检索基线在 LOCOMO 与 LongMemEval 上均优于更复杂的记忆架构**。

**→ 含义**：
- 本项目 `report_003` 独立得出的「**Concept 层必须外置 / 概念图是抽取时的约束源**」，**与它的结论 2 同向**（用户直觉得到外部印证）；
- 但"结构化记忆组织有没有用"**已被 benchmark 化**，本项目不再是第一个；
- 而结论 3 是对本项目 (a) 命题前提的**根本性反证**。

---

## 6. 🔴 本项目相对文献的**净差异点**（截至 2026-09-19，**三篇已全文精读**）

| 本项目 | 文献状况（精读后） | 判定 |
|---|---|---|
| 🔴 **由 unit 投影出 concept↔concept 的边**（而非用 embedding 相似度建边） | SYNAPSE 有 concept 节点，但其 **Association 边是 `sim>0.92`**——按本项目 `003 §八` 纪律属"**无依据的边**"；HeLa-Mem / Nemori 的扩散/检索**都在 unit↔unit 直接边上，无 concept 中介** | 🟢 **差异点**（且本路线**更严格**） |
| **concept 可分级（C0-Cn）且可累积攀爬** | SYNAPSE 有 concept 节点但**无分级**；HeLa-Mem / Nemori 的"高层"都是 **LLM 当场蒸馏出的自然语言记录，不可攀爬** | 🟢 **差异点**（三篇**无一同时具备**） |
| **注入强度分层**（S 常驻 / M1 直注 / M2 待定 / M3 不注） | 三篇均**统一 Top-k 拼接**，未按层定注入强度 | 🟢 **差异点**（但**尚未试验**） |
| **S = Soul Graph**（思索/输出/询问方式，独立成层、常驻注入） | ⚠️ **不能再说"未找到先占者"**：**HeLa-Mem 的语义存储已含 `User Model`（带 confidence + 证据）与 `Agent Knowledge`（persona / preferences / behavioral patterns）** | 🔴 **待核实**（见 §8 第 1 项）——**这可能是 S 层的先占** |
| **evidence：事实逻辑 vs 关联逻辑二分 + 不许混** | 未找到同构者（SYNAPSE 只有 Abstraction/Association；HeLa-Mem 只有 associative weight；文献多以 supports/contradicts/derived_from 计） | 🟢 **差异点**（但用户自述"未详细设计"） |
| **涌现（目标 + 判据三条）** | **HeLa-Mem 的 `Hub → LLM Distillation` 是最近邻机制**；但按本项目 `plan_emergence.md §2` 判据②（非直接规则输出）与红线（借主模型归纳 ≠ 自组织），**它不算涌现** | 🟡 **潜在差异点**——**这既是它的弱点，也是本项目的切入口**；但 `plan_emergence.md §4` 自陈**零实现** |
| **C / M / 激活式爬取 / 时序 / 图结构** | SYNAPSE（ACL 2026 Findings）+ HeLa-Mem（ACL 2026）已系统覆盖 | 🔴 **已覆盖** |

> ⚠️ **表述纪律**（教训见 §7 错误 1）：以上一律只能表述为「**在三篇已读文献中未找到同时具备者**」，**不得表述为"空白"**。要做成论文主张，必须先做一次真正的系统检索。

---

## 7. ⚠️ 本扫描自身的方法学记录（两次错误，留档防重犯）

### 错误 1：用不完整的列表推断"全领域空白"

- **做法**：核对某 awesome 仓库的 23 个 benchmark 能力栏，未见 `associative / query-free / spontaneous recall`，遂结论「(b) 是空白」。
- **错在哪**：用**一个仓库的编目**推断**整个领域**，且该编目为 seed 状态、收录不全。**样本不代表总体**——正是 `PRINCIPLES` 原则九「数据真实性」与原则七「错误口径自我繁殖」要防的推理。
- **纠正**：改用学术引擎检索后，**立即命中** SYNAPSE / InMind / RippleMem / TriggerBench / HeLa-Mem 等直接占位的工作。
- **教训**：**"证据缺失"不能推出结论；"正面命中"才可以。** 两者不对称。

### 错误 2：只读 `docs/` 就断言项目结构

- **做法**：读 `docs/` 后断言"概念图与 L1-L3 是两个隐喻在打架"。
- **错在哪**：用户已在 `Material/Gpt 体系定位分析003 §10` 解决了该问题（`Concept Graph ⊥ Memory Level`），**但该结论从未回灌进 `docs/`**。我把**有损摘要**当成了设计本身。
- **教训**：`docs/` 落后于 `Material/` —— **设计事实也会腐烂**（同 `HANDOFF §11.5` 的"环境事实会腐烂"，但更严重）。→ 已登记 `rescan_2026-09-19.md §5`。

### 本扫描的残余局限（必须同时声明）

- 仅读**摘要 + 部分全文**，未通读任何一篇；
- **未做系统性检索**（无 PRISMA 式流程、无检索式留档、无查全率估计）；
- 上述"未找到先占者"**不等于不存在**——按本文 §7 错误 1 的教训，此类判断**只能标为"未找到"，不得表述为"空白"**。

---

## 8. 待读清单（按对本项目的威胁排序）

| # | 文献 | 为什么必须读 | 状态 |
|---|---|---|---|
| **0** | 🔴 **HeLa-Mem 的「User Model / Agent Knowledge」字段定义**（§3.2 语义存储三类） | **它决定 S 层还剩多少差异点**——已含 confidence + 证据 + persona / preferences / behavioral patterns | 🔴 **最高优先，未做** |
| **0.5** | 🔴 **HeLa-Mem 的 GitHub 仓库** `github.com/ReinerBRO/HeLa-Mem` | 抓取失败（fetch failed），**实现未核实**；可用于对齐 Hebbian / Hub 阈值 | 🔴 未做 |
| 1 | **SYNAPSE** 全文 | C/M 同构度最高，消融表可直接借用；尤其**附录 E.2 的 Cognitive Tunneling 失败案例** | ⚠️ 仅读方法+实验+局限+附录 A.1（子代理） |
| 2 | **InMind** 全文 | 决定"入口不是 query"这条路还剩多少；其 **`routing` open problem** 是最大未占位 | ❌ 仅摘要 |
| 3 | ~~**Nemori** 全文~~ | ✅ **2026-09-19 已完成**（含附录 A–D 提示词） | ✅ 见 §3.1 |
| 4 | ~~**HeLa-Mem** 全文~~ | ✅ **2026-09-19 已完成**（13 页含附录 A–E，非猜测） | ✅ 见 §3.2 |
| 5 | **StructMemEval** 全文 | (a) 命题的尺子已存在；其"**需被提示才会组织记忆**"的结论与本项目 `report_003` 同向 | ❌ 仅 seed note |
| 6 | **MemDelta** 全文 | 评估纪律的现成来源（口径冻结 / 混杂因素清单） | ❌ 仅 seed note |
| 7 | **Zep** 全文 | "取当前事实"的先占者（temporal KG） | ❌ 仅摘要 |

> 🔴 **另需系统性检索的问题（不得用"未找到"结案）**：是否存在已有工作**由 unit 投影出 concept 图**（即"concept 之间的连接是 unit 的参与"）？本扫描未检索到，但**未检索到 ≠ 不存在**。

---

*记录：研究协同官，2026-09-19。｜ 本文所有论文均给出 arXiv/ACL 编号，引用前须回到原文核对。*
