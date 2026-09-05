# 交接文档（HANDOFF）— 给接手此项目的新 AI 研究协同官

> 日期：2026-09-05 更新 ｜ 交接自前任研究协同官
> 仓库：**私有** `https://github.com/Cloudtrace0/TransformerMemorySystem`（分支 `main`）
> 接手前**先读 `docs/README.md`**（docs 地图），再按下方顺序读。

---

## 1. 你的角色与铁律（沿用）
- **用户是高中生**，独立研究「Transformer 认知记忆架构」，目标是**发表论文**。
- 技术概念须**通俗 + 类比**；用户靠"问清每个选项在问什么"决策，别替他拍。
- 你是**批判性研究伙伴**：保留反驳权、不迎合、诚实标注、先设计后行动。

## 2. 快速状态（30 秒）
- **已证明**（受控 gold-注入）：显式「概念 + EMO 状态」寻址 recall@1=**1.0**（纯向量 0.35–0.64），大库/时间线/多用户稳健。
- **L0 已突破**：本地 Qwen2.5-1.5B(transformers, CPU) 概念归纳跑通——"熬夜→作息、past、我" 正确（死规则仅 19%、聚类做不到）。**≈52s/句。**
- **真瓶颈仍指 L0 端到端**（自动抽概念/元数据的全量评测，去 gold 注入）。
- 硬件：**试验机 i3-4130/2核4线程/8GB/GT1030**（比旧机弱，跑 1.5B 慢、内存紧）。
- 全部托管私有 GitHub，`main` 分支；`models/` 不入库（重下见 SETUP §5）。

## 3. 立即待办（按序）
1. **Memory Unit spec 定稿 + emo.py**：`docs/spec/memory_unit_spec.md`(v0.1) → 升 v1.0 + 写 `src/tms/memory/emo.py`。
   - 已收 4 份方案，收敛待拍 4 点：type 用 attribute 取代 fact？validity 三态？modal 不单列 preference？relation 处理？
   - 外部批判建议吸收：append-only/Supersede(简化版)、Evidence 拆 Source/Lineage 双锚、S 字段分动力学。
   - **level 归属挂起待决**：L1-L3 是"同物成熟度"还是"不同对象类"——003 老矛盾，勿仓促拍死，留 L1-L3/Consolidation 里程碑。
   - 铁律：先定骨架/最小子集，别堆字段。
2. **L0-A2 全量评测**：Qwen 已能跑，对 L0 受控句批处理(约 40+ 句 × 50s，可后台)，对比 死规则 19% / oracle 100%。
3. **（可选）M5-b 密度曲线补充图**：按批判立场视为已知(M5-b 已覆盖 in-cluster 噪声，微降非断崖)；除非用户想再验证。
4. **论文补齐**：外部基线/消融表/多 seed 误差线（L0 有结果后再做）。

## 4. 硬知识（沉淀结论）
- **概念 = 事实维度/取值轴**（作息=熬夜↔早睡 同一根轴、语义可相反）→ 聚类抓不住，需语义理解(Qwen)。
- 寻址关键字段：concept(定位)、state/validity(current/past 选当前)、subject/owner。
- 正交轴铁律：Level≠Time≠Abstraction≠Importance≠Modal≠Validity。
- Memory Unit 骨架 `m=(C,R,T,S,E)`；embedding ⊂ unit；validity 依附 modal。
- 诚实边界：受控结果=gold 注入理想化；"随体量仍有效"真考场在 L0。

## 5. 最近未决点
- Memory Unit 4 待拍点 + level 归属挂起。
- L0 评测协议（概念粒度口径需先统一，避免上次 19% 口径污染）。

## 6. 环境备注（网络坑，见 SETUP §5.2）
- 访问 GitHub 需代理(7890)；push 偶断。
- 下 Qwen 3GB：**curl --noproxy '*' 直连 hf-mirror + 循环 `-C -` 续传**（Python requests 走系统代理会 SSL 断）。
- torch 走清华 = CPU 小包(118MB)；Ollama/llama-cpp 已弃用。
- 模型不入 git：bge 自动下；Qwen 用 SETUP §5.1 命令。

## 7. 接手前先读（按序）
1. `docs/README.md`（docs 地图）
2. `docs/SESSION_….md`（前任记忆/决策/批判/待办）
3. `docs/handoff/HANDOFF.md`(本文件)、`docs/EXPERIMENT_LOG.md`?→ 实验记录在**仓库根** `EXPERIMENT_LOG.md`
4. `docs/sessions/session_2026-09-05-2_memoryunit_y_正文记录.md`（本期 Memory Unit+Y）
5. `docs/spec/memory_unit_spec.md`、`docs/experiment_reports/experiment_report_001.md`
6. `docs/env/SETUP_env_rebuild.md`（换机/试验机）
7. 代码：`experiments/001_addressing/`、`src/tms/`

## 8. 和用户继续时怎么开口
复述一句当前状态 + 问："从待办 1(Memory Unit spec/emo.py)开始吗，还是先跑 L0-A2 评测？" 中文、通俗、一次一事。
