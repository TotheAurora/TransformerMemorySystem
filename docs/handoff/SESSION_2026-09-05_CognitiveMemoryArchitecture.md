# 会话/研究记录 · 2026-09-05 · Cognitive Memory Architecture

> 目的：**项目流动（常搬电脑）用**。这份把当天所有讨论、决策、实验、待办写全，
> 让任何新会话/新电脑能凭此无缝接续。配套：`SETUP_env_rebuild.md`(环境重建)、
> `experiment_report_001.md`、`EXPERIMENT_LOG.md`、`PLAN.md`、`ROADMAP.md`。
> 环境已按 git 管理于 `C:\TransformerMemorySystem`（拷目录即带走）。
> ⚠️ **本文是 2026-09-05 会话结束时的历史快照**（其中"待办"多已在 09-06 推进：spec v1.0 已落盘、L0-A2/A3 已跑）。**当前状态一律以 `docs/handoff/HANDOFF.md` 为准。**
> ⚠️ **机器术语**：本文写于 2026-09-05。文中「工作机 / 新机 i5」＝现行「**试验机(i5-1340P)**」；「弱机 / 旧机 i3」＝现行「**固定机(i3-4130)**」。规约见 `docs/env/SETUP_env_rebuild.md` §0.2。

---

## 0. 角色与背景
- 用户：**高中生**，独立研究「Transformer 认知记忆架构」。讲解需**通俗+类比**，勿默认术语。
- 本会话我是其**研究协同官**：保留质疑权、不迎合、诚实标注不确定、先设计后行动。
- 用户长期目标：本体系作 **论文（顶会/顶刊级追求）** 发表。

## 1. 理论起点：读了《Gpt 体系定位分析003》(13484行/14节)
该文件是体系定位的多轮讨论记录（含吸收 DeepSeek×2、Grok×2 质疑）。**关键收敛判断**：
- 体系定位演进：RAG → Hierarchical Continual Memory → `L4 Agent Core ⟂ L1→L2→L3 Memory State` → Concept-centered Evolvable Memory → **Cognitive Memory Architecture**。
- 关键正交解耦：**Level ≠ Time ≠ Abstraction ≠ Importance ≠（新）Modal**。
- EMO(可演化记忆对象) = 记忆原子；Embedding ⊂ EMO 只是表示，不是本体。
- 大方向：冻结主模型 + 外部分层演化记忆；L1-L3=同一记忆的不同状态区间；Concept Graph 管寻址、L1-L3 管演化。
- 悬而未决/留观：L1-L3 语义曾漂移；层级↔计算深度映射仅是假设；六项有效性论证未做；与 RMT/Infini/Titans/Hopfield 等边界未对照；真实瓶颈在 L0。

## 2. 实验工程成果（M0→M5 + L0）
目录 `C:\TransformerMemorySystem`，git 全记录，`uv.lock` 锁依赖，语料带种子可复现。三语料寻址横评：

| 语料 | 规模 | 纯向量 recall@1 | 显式(概念+EMO状态) |
|---|---|---|---|
| corpus_001 | 24记忆/14q | 0.643 | **1.0** |
| corpus_personal(时间线) | 32/18 | 0.611(陷阱0.5) | **1.0** |
| corpus_multi(6用户) | 48/30 | 0.633(陷阱0.389) | **1.0** |
| corpus_scale(100记忆含80干扰) | 100/20 | 0.2(反转query主导) | **1.0** |
| scale_study(相关混淆 46→176) | — | 0.385→0.346 | **1.0**(各档) |

**核心结论（三段式，M2→M3）**：
1) 纯向量败于需分辨"状态/主体/义项"的题；
2) 概念层负责定位/稀疏召回（候选 24→~1.6，gold 全中）；
3) **候选内"选当前/正确主体"相似度做不到，必须靠 EMO 的 state(current/past)/subject** → 结合后稳定 recall@1=1.0。
→ **显式结构带来纯 embedding 无法提供的可归因寻址增益；在更大库、时间线、多租户下均稳健。**

**方法诚实边界（写论文必用）**：以上是 gold-注入理想化（概念/元数据由语料给定），证明"机制成立"非端到端。
**规模教训(M5-b)**：无关噪声不改变纯向量排序；话题清晰的可读 query 下纯向量本就稳健；裸 query 与"概念定位"结构冲突 → 硬造纯向量崩易自欺 → 受控寻址已充分，"随体量仍有效"真考场在 **L0**。

## 3. L0（去 gold-注入）进展
- **L0-A1 规则抽取**：state .953 / subject 1.0 / **concept .186**。
  → 教训：state(subject)靠句法信号强；concept 靠词典覆盖不足；**概念评测粒度口径须统一**(上次 gold细/预测粗 污染指标)。
- **L0-X 聚类**：bge+层次聚类 40句/20概念 → NMI .89 但同概念异词配对仅 60% 同簇。
  → **关键洞察：你的"概念"是"事实维度/取值轴"(作息=熬夜↔早睡)，不是近义词堆；同概念异值语义可相反，embedding 距离给不了 → 纯聚类不足以单独归纳概念。**
- **Y(本地 LLM 概念归纳)**：已下载 Qwen2.5-1.5B GGUF 到 `models/qwen/qwen2.5-1.5b-instruct-q4_k_m.gguf`(1.04GB)。**运行器未装成**：llama-cpp-python 需编译(缺编译器)；免编译 CPU 源在 GitHub、被墙。→ 计划走 **Ollama(乙) 先试，失败落 transformers(甲)**(用户已选"先乙后甲")。尚未执行。

## 4. Memory Unit 结构设计（本日重点，多轮演进）
- 我在工程里实际用到的字段：id/text(→content)/concept/state(current·past)/subject(/user 混用)/t。
- 我一度自创"三层(本体/检索/扩展槽)"结构 → **被用户否**：应忠于文件里的定义。
- 用户决定采用 **文件 #5 的结构 `m=(C,R,T,S,E)`**。其二级（文件 4054-4233）：
  - C Content：建议结构化 `(Subject,Relation,Object)`；勿只存文本/向量。⚠️C 勿写死 SPO(事件/情景不适合) → 形态应随 Type。
  - R Representation：`{text, embedding, structured}`；向量只管检索，不担真值/时间/否定/冲突/版本。
  - T Temporal：`(t_create, t_last_confirm, t_event)`；区分"何时听到"≠"事情何时发生"。
  - S Memory State：`(level, stability, confidence, activation)`；**四者绝不并成一个分**。
  - E Evidence：证据表 `[(时间, 原始陈述)]`；支撑冲突/修正/降级/回滚/审计。
  - (文件最终是 6 元含 Type：fact/event/preference/goal/relation/state。Type 待定是否纳入。)
- **我(批判伙伴)建议的修改点**（用户已部分接受）：
  ① S 缺"当前/过去真值"维(current/past 或 valid)——实验证明这是 recall 0.64→1.0 关键。
  ② m 缺稳定 `id`（可演化/修改/回滚基石）。
  ③ S 缺 **importance(重要性)**（稳定≠重要；升舱/优先检索需要）→ **用户已同意添加**。
  ④ C 不应默认 SPO 写死（配 Type 变化）。
  ⑤ 归属(concept/owner)与 Concept Graph 定位的接口要写明。
  ⑥ T 补 t_updated。
- **新方向（本日最后讨论）**：
  - **加 importance** ✅。
  - **加 abstraction 并用于"区分 信息/想法/推测 属于哪类"** —— 我指出其坑：把"抽象/概括度"与"认知模态(事实vs观点vs他人观点)"混成一把尺。建议拆成**正交两轴**：
    - `abstraction` = 概括度（保留原义 L0原始→L1总结→L2知识）
    - `modal` = 认知模态（枚举：fact / belief_own / preference_own / hypothesis / reported(他人观点,必带attribution) / plan / fiction / state_own）
  - **区分"现实/自己观点/他人观点"的正确办法**：不是靠单一标量，而是靠 **modal + evidence 里的 attribution(归属谁)+source-kind(自述/转述/推断)** 协同。观点无真假，别用 confidence(真不真)去量观点；他人观点 = 归属到某人，不是你的世界状态。

## 5. 待办 / 未决（下次接续从这开始）
1. **[Y 执行]** 装运行器：先试 Ollama 拉 qwen2.5:1.5b；失败落 transformers+torch(原模型,下载更大约3.5-4GB)。跑概念归纳 vs 规则19%。
2. **[EMO 定稿]** 把最新决定落 `docs/spec/memory_unit_spec.md` + 写 `src/tms/memory/emo.py`。字段取舍待用户拍：Type 含不含；abstraction vs modal 拆分；owner/subject 拆不拆（为多用户建议拆）。
3. **[写论文]** 补正式外部基线(RAG/MemGPT式)、消融表、多-seed误差线；把 M0-M5 写进 experiment_report_001(已有粗稿)。
4. **[迁移]** 见 SETUP_env_rebuild.md；搬到新电脑。

## 6. 关键文件索引
- 理论：用户原文件 Data\Files\01a06fd1…(Gpt体系定位分析003)；解读已生成 Gpt体系定位分析003_详细解读_260905.md
- 工程：PLAN.md / ROADMAP.md / EXPERIMENT_LOG.md / README.md / uv.toml / uv.lock
- 实验：experiments/001_addressing/（generate_corpus*.py, scale_generate.py, run_eval_generic.py, scale_study.py, l0_rule.py, concept_cluster.py, run_addressing*.py, sanity_embedding.py）
- 数据：data/synthetic/*.json；data/eval/*.json
- 报告/规划：docs/experiment_reports/experiment_report_001.md；docs/spec/plan_L0_local_llm.md
