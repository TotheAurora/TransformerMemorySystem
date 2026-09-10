# 会话/研究记录 · 2026-09-06 · Memory Unit spec 收敛 + 涌现 / 研究分支探索

> 目的：**项目流动用**。本文件写全 2026-09-06 本会话的讨论、决策、理由、产出与待办，使任何新会话/新电脑凭此无缝接续。配套：`docs/spec/memory_unit_spec.md`(v1.0)、`docs/spec/plan_emergence.md`、`docs/research/`、`docs/discussions/`、`docs/README.md`、`docs/handoff/HANDOFF.md`。
> 关联前任：`docs/handoff/SESSION_2026-09-05_CognitiveMemoryArchitecture.md`。
> ⚠️ **本文是 09-06 会话（当天第 1 场）结束时的快照**；其列出的待办（如"L0-A2 全量评测未跑"）已被**当天第 2 场**（`docs/sessions/2026-09-06_MemoryUnit定稿与换机L0/session_2026-09-06-2_env_l0_正文记录.md`）推进。**当前状态一律以 `docs/handoff/HANDOFF.md` 为准。**
> ⚠️ **机器术语**：本文写于 2026-09-06。文中「工作机 / 新机 i5」＝现行「**试验机(i5-1340P)**」；「弱机 / 旧机 i3」＝现行「**固定机(i3-4130)**」。规约见 `docs/env/SETUP_env_rebuild.md` §0.2。

---

## 0. 角色与背景
- 用户：高中生，独立研究「Transformer 认知记忆架构」，目标顶会/顶刊。讲解需通俗+类比。
- 我是其研究协同官：保留反驳权、不迎合、诚实标不确定、先设计后行动。
- 本会话无代码主线；核心 = ① Memory Unit 拍点收敛落 spec v1.0 ② 涌现/架构脑暴 → 登记研究分支 ③ 文档/交接归档。

## 1. 接续起点
读了交接链：根 `README` → `docs/README` → `HANDOFF` → 前任 `SESSION_2026-09-05` → 最新会话记录。卡点是 HANDOFF 待办 1「Memory Unit spec 拍 4 点 + emo.py」。

## 2. Memory Unit 深度设计（主线，本会话重心）

### 2.1 收敛拍点（B 序列）——全部定稿，写进 spec v1.0
| 点 | 结论 | 关键理由 |
|---|---|---|
| A1 id | 本体加全局唯一 `id` | 可引用/回滚/Supersede/evidence 指向的基石（原 spec 漏了它，evidence 却要指 EMO id，自相矛盾）|
| A2 goal 档位 | 并入**统一三态** past/current/future | 不开 achieved 小灶；达成=从 current 翻 past |
| A3 C骨/R肉 | C=语义骨(concept+subject+SPO断言)；R=text原文+embedding；**去冗余 structured** | 让"结构记忆>向量"的论文卖点有落点 |
| A4 type | attribute(fact∪state)/event/preference/goal/relation | fact 之名舍去；relation 保留**待实验** |
| B1 validity | **留 S，机制独立**（由证据写入翻面，非巩固渐变）| S=记忆此刻全貌；真正防的是"机制混淆"，不是"位置"——用承诺兜住，不挪字段 |
| B2 source | **独立可空小参数**(放 C 本体) | 默认空=自述；转述/多用户/分支才填。多用户/分支是确定方向，owner/subject/source 会真分离 |
| B3 modal | **不单列 preference** | type=preference 扛内容、modal=belief 扛无对错，两轴正交分工，杜绝重复 |
| B6 写模式 | **append + supersede** | 旧不删只翻面 → 可演化+可审计（靠 id 指得到）|

> B5(level) 挂起、relation(并入否) 待实验——都进 discussions 留里程碑。

### 2.2 subject 厘清（relation 别扭的真根，重要）
relation 难缠不是 type 多寡，是**"主体"定义不清**：单值 subject 塞不下"实体A-实体B"双端点。
- **顶层 `subject` = 寻址主锚**（单值，常=叙述者我），只管 recall 分辨主体，不装全部实体；
- **多实体/完整断言写进 `content` 的 SPO 三元组**（对象可为值 或 实体引用）→ attribute 与 relation 归一为同一种三元组；
- 三轴分离：`owner`(存谁的库)/`subject`(内容讲谁)/`source`(话谁说的)。根治方案(=unit 概念边)留 research/graph_unit(v2)。

### 2.3 初始化与参数时标（设计，指引非 spec 定死）
- **初始化 = 设先验区间，非定真值**：先给"固定范围"，具体内容在范围内按上下文取值；真值靠之后的巩固/使用/证据**演化收敛**。
- 起步值用"写入时免费可得"信息：modal×source→confidence；内容时态→validity；上下文→activation/importance 种子。
- **参数三时标**（防混淆）：`importance`(静态存unit,长期) / `salience`(检索层运行时现算,**不存**) / `activation`(观测,"被用"结果，别被 importance 直接指派)。用户曾误解"是否有 salience 参数"→ 澄清：无此字段，且不该加进 S，属调用时。
- 详见 `docs/research/param_dynamics.md`。

## 3. 涌现对话（灵感线）→ plan_emergence + research/emergence
用户愿景：项目最大特点=**自演化性**，想做出**类似涌现**的效果。
- **涌现判据**(防自欺)：P ①不预设在单条 ②非单一规则直出 ③由局部交互稳定整体出现。
- 反例雷：预定义词表=归类；借冻结主模型(Qwen)=非自组织(现 L0 只是归纳可行，非真涌现)。
- 用户贴复杂系统科学定义(自组织/非线性/协同/反馈/临界) → 我映射出**设计硬要求**：非线性不白来(要注入阈值+反馈放大)；涌现发动机=正/负**反馈对**(缺一不可)；"质变≠量多"要过滤；临界/相变 = "规模门槛"最可写论文。
- 候选涌现物分级：A 概念轴自长出⭐ / B 隐含规律 / C 回忆连贯 / D 重要性热区(最玄)。
- 待办：把这段涌现对话单独导出成"思想原稿"(详见 §7 待办)。

## 4. 方向2/方向3 + 判别设计（架构脑暴）
- **方向2**：memory unit = 概念间**边**(实体升节点,根治主体病) → research/graph_unit(v2 候选,含"把/被"双视角子议题、relation 双主体双热)。
- **方向3**：无事实只有观点、置信连续+证据权衡 → research/epistemic_views(与涌现共识绑定;守"可核实分层"防时间线崩)。
- 多用户/分支语义 → research/multi_user_branch(已并入 spec 的 source)。

## 5. 产出/归档文件
- `docs/spec/memory_unit_spec.md` → **v1.0 定稿**(§3 字段表、§4 取值、§5 主体三轴、§6 正交轴、§7 append+supersede、§8 初始化)。
- `docs/spec/plan_emergence.md` → 涌现路线+方法论(判据/候选/里程碑M1-M5/评测协议)。
- `docs/research/`(5 分支) + `docs/discussions/`(5 讨论点) 新建并登记进 `docs/README.md`。
- discussions 内容：l1_l3_level_definition(甲乙模型+裁定实验)、relation_type_pending、memory_unit_convergence(B1-B6)、positioning_003。
- `docs/README.md`(目录地图加 research/discussions)、根 `README.md`(接续清单同步)、`HANDOFF.md`(更新至 09-06)。

## 6. 网络：push 经验（记入 SETUP 建议）
- 访问 GitHub 需代理 `127.0.0.1:7890`(系统 ProxyEnable=1)；代理**能通但极慢**(~12s 边缘)。
- **成功 push 命令**：`git -c http.proxy=http://127.0.0.1:7890 -c https.proxy=http://127.0.0.1:7890 -c http.lowSpeedLimit=1 -c http.lowSpeedTime=60 push origin main`
- (建议补进 HANDOFF/§SETUP 网络坑)

## 7. 待办 / 未决（下次接续）
1. **写 `src/tms/memory/emo.py` 最小子集**（按 spec v1.0：id/concept/subject/state/validity 等实验真正用到的一小块）。
2. **涌现"思想原稿"导出**：把 09-06 涌现对话单独导出成原稿(emergence 相关讨论:科学定义映射/机制源泉/判据/待改 plan_emergence 三处)。
3. relation 并入 attribute 否 → **待实验裁定**(relation_type_pending)。
4. level(L1-L3)甲乙模型 → L1-L3/Consolidation 里程碑裁定实验(l1_l3_level_definition)。
5. L0-A2 全量评测未跑(前任遗留,可后台)。
6. 仓库未提交的 L0 实验产物(data/*、experiments/l0_scenario*)待用户确认是否提交。

## 8. 关键文件索引
- spec：`memory_unit_spec.md`(v1.0)、`plan_emergence.md`、`MEMORY_UNIT_DISCUSSION.md`
- 研究分支：`docs/research/` 5 文件
- 讨论点：`docs/discussions/` 5 文件
- 交接/会话：`docs/handoff/HANDOFF.md`(09-06)、本文件、前任 `SESSION_2026-09-05_…`
- git：`main == origin/main`(b9f2120)，push 带放宽慢速命令

*整理：研究协同官，2026-09-06。*
