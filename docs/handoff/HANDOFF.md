# 交接文档（HANDOFF）— 给接手此项目的新 AI 研究协同官

> 日期：2026-09-06 更新 ｜ 前任交接(09-05) + 本会话(09-06) Memory Unit 收敛 / 涌现 / 研究分支进展已并入
> 仓库：**私有** `https://github.com/Cloudtrace0/TransformerMemorySystem`（分支 `main`）
> 接手前**先读 `docs/README.md`**（docs 地图），再按下方顺序读。

---

## 1. 你的角色与铁律（沿用）
- **用户是高中生**，独立研究「Transformer 认知记忆架构」，目标是**发表论文**。
- 技术概念须**通俗 + 类比**；用户靠"问清每个选项在问什么"决策，别替他拍。
- 你是**批判性研究伙伴**：保留反驳权、不迎合、诚实标注、先设计后行动。

## 2. 快速状态（30 秒）
- **（09-06）Memory Unit 拍点已收敛**（A1-A4/B1-B3/B6，见 `discussions/memory_unit_convergence.md`）；relation/level 挂起待实验；新增 `research/`(5 分支)、`discussions/`(5 讨论点)、`spec/plan_emergence.md`(涌现路线)。
- **已证明**（受控 gold-注入）：显式「概念 + EMO 状态」寻址 recall@1=**1.0**（纯向量 0.35–0.64），大库/时间线/多用户稳健。
- **（09-06 换机后强机 i5-1340P/16GB）L0 大加速**：Qwen2.5-1.5B 概念归纳单句 ~9s（旧 i3 约 52s）、段落 ~28s。**L0-A2 已评测**：43 受控句 concept **语义(同轴人审)≈.49** vs 死规则 .186(约 2.6×)；state/subject 字面即 ~1.0。**L0-A3 已做**：段落级多 unit 提取，小样+26 段数据已产出(`report_002`、`data/eval/l0_scenarios_big.out.json`)。
- **真瓶颈更新**：L0 抽取可行性已证(>规则)；当前剩两难——**概念粒度**（Qwen 泛化大筐→轴不可分）与**隐式 unit 缺口**（1.5B 只抠字面、不做隐式推断，干净结论见 report_002）。
- **硬件**：当前工作机=**换机新机 i5-1340P/16GB/MX550(2GB 不用,CPU 推理)**，比旧试验机 i3 快 ~6×；用户即将搬到**低性能机(旧 i3/8GB)只做 L0-A3 数据分析**(不实验)。
- 全部托管私有 GitHub，`main` 分支；`models/` 不入库（重下见 SETUP §5）。

## 3. 立即待办（按序）
1. **落 spec v1.0 + 写 emo.py(最小子集)**：本会话(09-06)已收敛 Memory Unit 拍点——A1 id、A2 goal 统一三态、A3 C骨R肉、A4 type(relation 保留待实验)、B1 validity 留 S 且机制独立、B2 source 可空小参数、B3 modal 不单列 preference、B6 append+supersede。**把上述全部写进 `docs/spec/memory_unit_spec.md` 升 v1.0** → 写 `src/tms/memory/emo.py`(最小子集)。
   - relation 并入 attribute 否：v1.0 暂保留 type，**待实验**（见 `discussions/relation_type_pending.md`）。
   - level 归属：挂起待 L1-L3 里程碑；甲乙模型 + 裁定实验见 `discussions/l1_l3_level_definition.md`。
   - subject 厘清：顶层=寻址主锚(单值)，多端点写 content 三元组；owner/subject/source 三轴分离。
   - 铁律：先定骨架/最小子集，别堆字段。
2. ~~**L0-A2 全量评测**~~（本会话 09-06 已完成：Qwen 43 句 concept 语义≈.49，见 report_002 前身 / EXPERIMENT_LOG）。
3. **（09-06）L0-A3 数据分析（待搬机后弱机上做，纯分析不实验）**：对 `data/eval/l0_scenarios_big.out.json`(26 段) 比对 gold 算 unit 召回/精度；量化：①概念大筐占比(generic 漂移) ②隐式 unit 未被自发抽出的缺口 ③多从句时态误标率 ④琐碎/干扰被抓率。脚本 `l0_qwen_scenario.py`、语料 `data/synthetic/l0_scenarios_big.json`。
4. **（可选）L0 提示词迭代**：试压 Qwen"概念给具体可分辨轴、别用大筐"，看 concept 语义分能否从 .49 上抬（1.5B 未必听话，收益不定）。
5. **（可选）M5-b 密度曲线补充图**：按批判立场视为已知(M5-b 已覆盖 in-cluster 噪声，微降非断崖)；除非用户想再验证。
6. **论文补齐**：外部基线/消融表/多 seed 误差线（L0 有结果后再做）。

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
- **（09-06 L0-A3）弱模型行为**：Qwen1.5B **不做隐式 unit 推断**（只抠字面）、concept 泛化大筐(习惯/常做的事)、多从句时态易错、会抓琐碎；段落提取需 few-shot 防空返回。数据分析待弱机做（见待办 3）。

## 6. 环境备注（网络坑）
- 访问 GitHub 需代理(7890)；push 偶断。
- **（09-06 新机两个隐形坑，详见 SETUP §5.2.1）**：①IPv6 黑洞→python 对双栈主机先试 IPv6 挂到超时；②Windows 注册表系统代理 7890 使 httpx/urllib 误走不稳代理(SSL EOF)。**修**：venv 放 `sitecustomize.py`(强制 IPv4 + 屏蔽 getproxies)，脚本存档 `scripts/sitecustomize_net_fix.py`（venv 重建后 `copy scripts\sitecustomize_net_fix.py .venv\Lib\site-packages\sitecustomize.py`）。
- **下 Qwen 3GB**：装好 sitecustomize 后 huggingface_hub(hf-mirror)可自动下；若 mirror 把大文件 302 到国外 cas-bridge CDN(直连/代理都够不着)，**改用 ModelScope**：`curl --noproxy -C - https://modelscope.cn/models/Qwen/Qwen2.5-1.5B-Instruct/resolve/master/model.safetensors`。
- torch 走清华 = CPU 小包(118MB)；Ollama/llama-cpp 已弃用。
- 模型不入 git：bge 自动下；Qwen 下到 `models/qwen15/`。

## 7. 接手前先读（按序）
1. `docs/README.md`（docs 地图）
2. `docs/SESSION_….md`（前任记忆/决策/批判/待办）
3. `docs/handoff/HANDOFF.md`(本文件)、`docs/EXPERIMENT_LOG.md`?→ 实验记录在**仓库根** `EXPERIMENT_LOG.md`
4. `docs/sessions/2026-09-05_实验搭建MemoryUnit与Y/session_2026-09-05-2_memoryunit_y_正文记录.md`（Memory Unit+Y）
5. `docs/spec/memory_unit_spec.md`、`docs/experiment_reports/experiment_report_001.md`
6. `docs/env/SETUP_env_rebuild.md`（换机/试验机）
7. 代码：`experiments/001_addressing/`、`src/tms/`
8. 新增(09-06)：`docs/spec/plan_emergence.md`(涌现路线)、`docs/research/`(5 研究分支)、`docs/discussions/`(5 讨论点)；docs 地图已更新(`docs/README.md`)。
9. 本会话(09-06-2,换机+L0)：`docs/sessions/2026-09-06_MemoryUnit定稿与换机L0/session_2026-09-06-2_env_l0_正文记录.md`、`docs/experiment_reports/experiment_report_002.md`(L0-A3 小样现象)、`data/eval/l0_scenarios_big.out.json` + `data/synthetic/l0_scenarios_big.json`(待弱机分析)。

## 8. 和用户继续时怎么开口
复述一句当前状态 + 问："搬机后是先做 L0-A3 数据分析（待办 3），还是写 emo.py（待办 1），还是先试 L0 提示词压粒度（待办 4）？" 中文、通俗、一次一事。
