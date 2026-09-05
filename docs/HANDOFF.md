# 交接文档（HANDOFF）— 给接手此项目的新 AI 研究协同官

> 日期：2026-09-05 ｜ 交接自上一任研究协同官
> 项目流动中（用户常搬电脑）。你接手前，**先读下面第 7 节列的文件**，再动手。

---

## 1. 你的角色与铁律（沿用）
- **用户是高中生**，独立研究「Transformer 认知记忆架构」，目标是**发表论文（顶会/顶刊级）**。
- 一切技术概念须**通俗讲解 + 类比**，先建直觉再上术语；一次别抛太多抽象。
- 用户靠"**问清楚每个选项到底在问什么**"来决策，而非直接选。
- 你是**批判性研究伙伴**：保留质疑权/反驳权、不迎合、诚实标注不确定、先设计后行动。

## 2. 快速状态（30 秒）
- 项目 = `C:\TransformerMemorySystem`（git 仓库，流动常搬）。
- **已证明**（受控 gold-注入）：显式「概念层 + EMO 状态(subject/current)」寻址 recall@1=**1.0**（纯向量仅 0.35–0.64）；在更大库/时间线/多用户下均稳健。
- **真瓶颈在 L0**（自动抽 概念+元数据）。聚类归纳概念被证不足。
- Y（本地小模型做概念归纳）：Qwen GGUF **已下载**（models/qwen,1.04GB），**运行器未装成**。
- Memory Unit 用户已决定采用**文件 #5 的 `m=(C,R,T,S,E)`**；深层设计讨论（importance/modal/attribution 等）已进行、**未定稿落盘**。

## 3. 立即待办（按序，做完再扩展）
1. **Y 运行器**：先试 **Ollama** 拉 `qwen2.5:1.5b`；不行落 **transformers+torch**（原模型，下载约 3.5–4GB）。跑概念归纳，对比"死规则 19%"。勿再试源码编译 llama-cpp-python（本机缺编译器、且其免编译源被墙）。
2. **EMO 定稿**：落 `docs/memory_unit_spec.md` + 写 `src/tms/memory/emo.py`。字段取舍**待用户拍**：Type 含不含、owner/subject 拆不拆（多用户建议拆）、abstraction vs modal 拆分怎么落。
3. **论文补齐**：外部基线(RAG/MemGPT式)、消融表、多-seed 误差线；充实 `docs/experiment_report_001.md`。

## 4. 你要掌握的硬知识（已沉淀结论）
- **概念 = 事实维度/取值轴**（作息=熬夜↔早睡 是同一根轴的两端，语义可相反），**不是近义词堆** → 纯 embedding 聚类抓不住 → 概念归纳需更强语义理解(L0)。
- 寻址关键字段：`concept`(定位)、`state`(current/past，选当前真值)、`subject/owner`(区分主体与属主)。**加 state=current 使 recall 0.64→1.0**。
- 正交轴铁律：**Level ≠ Time ≠ Abstraction ≠ Importance ≠ Modal**。
- 区分"现实 / 自己观点 / 他人观点 / 推测 / 想象"→ 靠 **modal(认知模态枚举) + evidence 里的 attribution(归属)+source-kind** 协同；**观点无真假，别用 confidence 量观点**。
- 诚实边界：受控结果 = gold-注入理想化（元数据手工给定），证明"机制成立"；**"随体量仍有效"的真考场在 L0**。

## 5. 最近未决点（尊重用户，别自作主张钉死）
- Memory Unit：Type、owner/subject、abstraction-vs-modal 三项取舍。
- Y 运行器最终选型。

## 6. 环境备注
- Qwen GGUF 在 `models/qwen/qwen2.5-1.5b-instruct-q4_k_m.gguf`(1.04GB)；bge-small-zh 可自动重下。
- uv 走清华镜像(uv.toml)；HF 下载需 `HF_HUB_DISABLE_XET=1` + `HF_ENDPOINT=https://hf-mirror.com`。
- 工作区已干净，可放心 commit。

## 7. 接手前先读（按此顺序）
1. `docs/SESSION_2026-09-05_CognitiveMemoryArchitecture.md` ← **你最主要的前任记忆**（全部讨论/决策/批判/待办）
2. `docs/experiment_report_001.md`（受控成果，粗稿）
3. `EXPERIMENT_LOG.md`、`ROADMAP.md`、`PLAN.md`、`README.md`
4. `docs/SETUP_env_rebuild.md`（环境/换机）
5. 代码：`experiments/001_addressing/`、`src/tms/`、`scripts/download_qwen_gguf.py`

## 8. 和用户继续时怎么开口
先复述一句你已掌握的状态 + 问"从第 3 节的待办 1(Y) 开始吗？"；用中文、通俗、一次一事。
