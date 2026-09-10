# TransformerMemorySystem — 实验工程计划（v0）

> ⚠️ **历史文档（2026-09-10 标注）**：这是 09-05 立项时的 v0 计划，**§7"下一步"步骤（Step 0–5）已全部完成**，§4 的 M0–M3 亦已完成并远超。
> **当前进度请看 `ROADMAP.md`（权威）**，运行记录看 `EXPERIMENT_LOG.md`。
> 本文保留价值：§1 反直觉规矩（不建全系统 / 消融次序 / 允许杀死假设）、§5 负例类别设计、§6 风险反制——这些原则仍然有效。

> 目标目录：`C:\TransformerMemorySystem`（空目录）
> 环境实测：Windows · Python 3.11.9 · uv 0.11.16 · git 2.54.0 ✅
> 计划日期：2026-09-05

---

## 0. 一句话目标

第一里程碑：在**受控合成中文长对话**上，验证整个体系的核心生死命题（003 的 P0-1）：

> **显式 Concept 组织层，相对"纯 embedding 检索"，是否带来可归因的寻址增益？**

先回答 Q2（gold 注入下的寻址归因），再回答 Q1（L0 抽取鲁棒性）。**消融次序：先证明机制，再测工程噪声。**

---

## 1. 核心策略与反直觉点（先立规矩）

1. **不建全系统。** 第一刀是最小寻址探针。EMO + L1-L3 + L4 + Router + Consolidation 全都不做。
   否则变量一多，赢了不知赢在哪，输了不知砍谁（这正是"结构堆叠"风险）。
2. **消融次序**：先假设"抽取完美"（人工/gold 注入 EMO，不经过 L0）测寻址上限，隔离 Q2；
   再叠加真实 L0 抽取测鲁棒性（Q1）。绝不让 L0 噪声污染寻址结论。
3. **语料刻意含"embedding 会系统性失败"的负例类**。朴素余弦已经很强，要找的不是平均提升，
   而是"概念寻址能成、embedding 稳定失败"的案例类别。
4. **实验允许杀死概念层假设**。若受控语料下概念寻址无系统性优势、也无法用稀疏性/解释性辩护，
   Concept Graph 就该砍——这反而是体系最需要的好消息。

---

## 2. 技术栈（默认 + 备选）

| 层 | 默认 | 备选 | 说明 |
|---|---|---|---|
| 运行 | Python 3.11 + uv（venv 虚拟环境） | — | uv 一把管依赖锁定 |
| 核心库 | numpy · networkx · pyyaml | — | 概念图、矩阵、配置 |
| Embedding | **本地 `sentence-transformers` + `BAAI/bge-m3`**（多语中文强、全离线免费） | bge-small（更快省流量）；或 OpenAI embeddings（需 key） | 首版可用 bge-small 减少下载 |
| 概念图 | networkx | — | 建 hop / 扩散 |
| LLM（L0 抽取 / Judge） | **首版不用**（gold 注入） | OpenAI 兼容 / 本地 vLLM | 二期启用；抽 provider 接口留位 |

**关键收益**：Q2 首版**完全不需要 LLM API**，空机 + 一个开源 embedding 模型即可当天出结果。

---

## 3. 目录结构

```
C:\TransformerMemorySystem\
├─ README.md
├─ PLAN.md                      ← 本文件
├─ pyproject.toml               # uv 管理，src 布局
├─ .venv\                       # uv 虚拟环境
├─ config\
│  └─ default.yaml              # embedding 后端 / (二期 LLM provider)
├─ data\
│  ├─ synthetic\                # 语料生成器产物（含 ground truth）
│  ├─ gold\                     # Q1 人工标注（二期）
│  └─ eval\                     # 结果、指标输出
├─ src\tms\
│  ├─ __init__.py
│  ├─ memory\
│  │  ├─ emo.py                 # EMO 数据类与 schema（含 state 字段）
│  │  ├─ concept_graph.py       # 概念图构建 / k-hop / 归一化占位
│  │  └─ indexing.py            # 三种寻址：纯emb / 概念hop / 混合
│  ├─ embedding\
│  │  └─ backend.py             # 可插拔 embedding 后端（本地 bge 优先）
│  ├─ perception\
│  │  └─ l0_extract.py          # L0 接口 stub（二期实现）
│  └─ eval\
│     ├─ metrics.py             # recall@K, MRR, 易混精确率, 稀疏性
│     └─ report.py              # 三寻址对比输出
├─ experiments\
│  └─ 001_addressing\
│     ├─ generate_corpus.py     # 受控合成语料生成
│     ├─ run_addressing.py      # 三种寻址对照 + 指标
│     └─ REPORT_001.md          # 结论（留/砍概念层）
└─ tests\
   └─ test_sanity.py            # 语料 sanity：易混负例确实难被余弦分开
```

---

## 4. 里程碑与验收

| 里程碑 | 内容 | 验收标准 |
|---|---|---|
| **M0** | 环境就绪 + 冒烟 | `uv run` 下能加载 embedding 模型，1 次编码返回向量 |
| **M1** | 语料生成器 001 | 产出含 ground truth；sanity 断言通过："语义相似事实相异"对余弦>阈值却事实不同 |
| **M2** | Q2 gold-注入三寻址 | 得到三方案指标表（recall@K / MRR / 易混精确率 / 激活数） |
| **M3** | 判定 | 概念寻址在易混负例精确率上有显著优势 → 留并推进 Q1；否则砍并如实记录 |

每步产出可运行命令 + 一份可读结论。**M3 之前不碰 L1-L3 / L4 / Consolidation。**

---

## 5. 实验 001 规格（细化）

**数据**：受控合成中文长对话（脚本按模板生成，非真实日志）。
每段注入 1 个"叙事线" + 显式 ground truth（每条期望被记住的 EMO：主体/关系/值/时间/状态）。

**负例类别（构造目标）**：
- 语义相似、事实相异：住北京 → 后来住上海（余弦近，须取最新）
- 同主题、不同主体/时间："我学数论" vs "我弟学数论"
- 偏好反转 / 概念漂移序列：喜甜 → 渐少 → 戒糖
- 冲突证据对：两条都真、需版本化而非合并
- 主题混淆：苹果(水果) vs 苹果(公司) 之类

每个 Query 配 gold 期望召回集。

**对照**：① 纯 embedding top-k　② 概念图 k-hop 扩散　③ embedding+概念 混合。
**共享同一批 EMO 与 embedding，只切换索引** —— 变量唯一化。

**指标**：recall@K · MRR · **易混负例精确率（核心）** · 激活记忆数（稀疏性）· 解释路径有无。

**防偏**：首版 ground truth 为构造即真值；二期加 LLM-as-judge 双模型交叉 + 人工抽查子集。

---

## 6. 风险与反制

- embedding 本身强 → 不预设巨大差距，去找**系统性失败类**；
- L0 噪声污染寻址 → 先 gold 隔离；
- 合成语料高估 → 留 P4 上公开基准（LongMemEval 类），M3 前不对外下结论；
- 概念/关系爆炸 → 二期用归一化 + 稀疏约束，见 003 解读第四节。

---

## 7. 下一步（确认后逐条执行）

- **Step 0**（已完成）环境探测。
- **Step 1** `uv init` 生成骨架 + `pyproject.toml`，建目录与 README。
- **Step 2** 写 `src/tms` 最小包：`emo.py`、embedding 后端抽象；冒烟（M0）。
- **Step 3** 语料生成器 + sanity（M1）。
- **Step 4** 三种寻址 run + 指标表 + `REPORT_001.md`（M2）。
- **Step 5** 依据结果判定概念层去留（M3），决定是否接 L0（Q1）。

---

## 8. 待你确认的默认（影响初始化）

1. **embedding 后端**：本地 `bge-m3`（全离线、约 1GB）？还是更省的 `bge-small`？还是 API？
2. **是否允许联网下载模型权重**？**有无 NVIDIA GPU**（无则按 CPU 小样本优化）？
3. **二期 LLM**：首版先完全不用 LLM（推荐，最快出 Q2）？还是你已有 OpenAI 兼容 key？
4. **语料语言**：中文（默认）。
