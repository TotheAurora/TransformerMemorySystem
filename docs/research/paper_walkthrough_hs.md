# 三篇论文讲解（面向高中读者的版本）

> 状态：**教学文档**（非定稿，非结论）｜ 建立：2026-09-19
> 用途：把 SYNAPSE / Nemori / HeLa-Mem 三篇的机制**逐篇讲透**，供项目负责人（高一）理解与借鉴。
> 阅读前提：**高中学完**；微积分仅初步；**不需要高等数学**（三篇均**不训练模型**）。
> 术语体例：首次出现写 `English [中文]`；每个概念从"它是什么、为什么要有它"讲起；公式用 LaTeX。
> 关联：`../research/related_work_scan_2026-09.md`（文献位置与净差异点）· `../spec/architecture_cms.md`（C/M/S 定义）

---

## 通用术语表（三篇共用）

| 术语 | 中文 | 大白话 |
|---|---|---|
| **LLM** | 大语言模型 | 即 GPT / Qwen 这类模型 |
| **token** | 词元 | 模型处理文本的最小单位 |
| **embedding** | 嵌入向量 | **把一段文字变成一串数字**，如 $[0.2,-1.3,0.8,\dots]$（常 384～1536 个数）。意思相近 → 数字相近 |
| **cosine similarity** | 余弦相似度 | 两串数字"方向"有多接近，取值 $-1$ 到 $1$ |
| **retrieval** | 检索 | 从一大堆记忆里找相关的几条 |
| **sparse retrieval / BM25** | 稀疏检索 | **按关键词字面匹配**打分 |
| **dense retrieval** | 稠密检索 | 用 embedding 比意思 |
| **Top-K** | 取前 K 个 | 分数从高到低排，只留最高的 K 条 |
| **threshold / $\tau$** | 阈值 | 一条分数线，过了才算数 |
| **graph** | 图 | 一堆**节点 [node]** 加一堆**连线 [edge]** |
| **degree** | 度 | 一个节点连了几条线 |
| **hub** | 枢纽节点 | 度数特别高的节点 |
| **iteration** | 迭代 | 反复做同一套计算：第 1 遍结果喂给第 2 遍 |
| **decay** | 衰减 | 随时间变小 |
| **normalization** | 归一化 | 把数值统一缩放到固定范围，防止某个数太大压过别人 |
| **ablation** | 消融实验 | **把某个零件拆掉，看成绩掉多少** |
| **baseline** | 基线 / 对照组 | 用来比较的"别人家的方法" |
| **cold start** | 冷启动 | 系统刚建好、数据还很少的那段时间 |
| **LLM-as-a-judge** | 用大模型当裁判 | 让另一个 GPT 来打分 |
| **training-free** | 免训练 | 不训练权重，规则直接跑 |

### 两个基础数学工具

**① 余弦相似度**

$$\cos(\mathbf{a},\mathbf{b}) = \frac{\mathbf{a}\cdot\mathbf{b}}{\|\mathbf{a}\|\,\|\mathbf{b}\|}$$

$\mathbf{a}\cdot\mathbf{b}$ 是**点积**，$\|\mathbf{a}\|$ 是**向量长度**。直觉：**只看两个箭头"方向"像不像，不管长短。**

**② 指示函数 [indicator function]** —— 后面反复出现 $\mathbb{I}$

$$\mathbb{I}[\text{条件}] = \begin{cases} 1, & \text{条件成立} \\ 0, & \text{条件不成立} \end{cases}$$

就是个"**开关**"。

---

# 第一篇：SYNAPSE

> *Synergistic Associative Processing & Semantic Encoding* ｜ arXiv 2601.02744 ｜ **Findings of ACL 2026**

## 1. 它想解决什么

**一句话**：*"找记忆不该靠'像不像'，而该靠'能量在图里怎么流'。"*

它指出所有 RAG 都隐含假设：**旧记忆重不重要，取决于它与当前问题"字面上像不像"**（它命名为 **Search Assumption [搜索假设]**）。

**反例（原文）**：问 *"我今天为什么焦虑？"*。向量检索会捞回最近说过的"焦虑"，但**真根因是几周前那场日程冲突**——两者**一个字都不重合**，向量法永远找不到。

它把这个失败叫 **Contextual Isolation [上下文孤立]**。理论来源：**Spreading Activation [扩散激活]**（Collins & Loftus, 1975）与 **ACT-R**（Anderson, 1983）。

> **人脑回忆不是"搜索"，而是"能量的传播"。**

## 2. 第一步：把记忆建成一张图

| 节点类型 | 中文 | 装什么 | 数量 |
|---|---|---|---|
| **Episodic node** | 情节节点 | **一轮对话一个**：原文 $c_i$ + 嵌入 $\mathbf{h}_i$ + 时间戳 $\tau_i$ | = 对话轮数 |
| **Semantic node** | 语义节点 | **LLM 抽出的实体/概念**，**每 5 轮抽一次** | 少得多 |

**去重（EMA [指数移动平均]）**：新概念与已有概念余弦相似度 $>0.92$ 时视为同一个，按

$$\mathbf{h} \leftarrow (1-\alpha)\,\mathbf{h}_{\text{old}} + \alpha\,\mathbf{h}_{\text{new}}$$

更新——"不完全推翻旧的，也不完全无视新的"。

| 边 | 连谁和谁 | 权重 |
|---|---|---|
| **Temporal [时序边]** | 上一轮 $\to$ 下一轮 | $w=1.0$ |
| **Abstraction [抽象边]** | 情节 $\leftrightarrow$ 概念（双向） | $w=0.8$ |
| **Association [关联边]** | 概念 $\leftrightarrow$ 概念 | $w=\cos(\mathbf{h}_i,\mathbf{h}_j)$，要求 $>0.92$ |

> 🔑 **Abstraction 边最巧**：两个概念只要**出现在同一个 5 轮窗口的同一段对话里**，就通过这段对话**间接连通**——**哪怕语义毫不相干**。它把这叫 **"Bridge Node [桥节点]"**。
> 通俗例子：**"滑雪"与"谈恋爱"本是两件事，但都出现在"跟 Mark 那次滑雪"里 → "Mark" 成了桥。**

**防图爆炸**：每节点只留 **Top-15 入边**；连续 **10** 窗口激活 $<0.01$ 的节点归档；活跃节点上限 **10,000**。

## 3. 第二步：一次查询进来，图里发生了什么

### ① 点火 [Initialization]

**Lexical Trigger [词汇触发]**（BM25 找专有名词）+ **Semantic Trigger [语义触发]**（embedding 找近义），并集为**锚点集** $\mathcal{T}$：

$$a_i^{(0)} = \begin{cases} \alpha \cdot \operatorname{sim}(\mathbf{h}_i, \mathbf{h}_q), & v_i \in \mathcal{T} \\[4pt] 0, & v_i \notin \mathcal{T} \end{cases}$$

$a$ = **activation [激活值]**（该节点此刻多"兴奋"）；$(0)$ 表示第 0 遍；$\alpha$ 论文**未给数值**。

### ② 传播 [Propagation] —— 藏着它最重要的一招

$$u_i^{(t+1)} \;=\; (1-\delta)\,a_i^{(t)} \;+\; \sum_{j \in \mathcal{N}(i)} \frac{S \cdot w_{ji} \cdot a_j^{(t)}}{\operatorname{fan}(j)}$$

| 符号 | 含义 |
|---|---|
| $u_i^{(t+1)}$ | 第 $i$ 个节点的 **potential [潜力]**（未最终定） |
| $(1-\delta)a_i^{(t)}$ | **保留自己**，$\delta=0.5$ → 保留一半 |
| $\mathcal{N}(i)$ | $i$ 的邻居集合；$\sum$ 逐个求和 |
| $S$ | **扩散因子**，$S=0.8$ |
| $w_{ji}$ | 边权 |
| $\operatorname{fan}(j)$ | 🔴 **邻居 $j$ 的出度** $\operatorname{fan}(j)=\deg_{\text{out}}(j)$ |

> 🔴 **$\operatorname{fan}(j)$（它叫 fan effect [扇形效应]）为什么关键**：
> **一个节点连得越多，它传给每个邻居的能量就被摊得越薄。**
> 比方：认识 100 个朋友的人，每周只能给**每个**朋友 $1/100$ 精力；只认识 2 个的能给每人 $1/2$。
> **所以"人缘好的大节点"不会因认识人多就垄断整张图。**
> 论文把这个病命名为 **Hub Explosion [枢纽爆炸]**——**正是本项目 `concept_edge_types.md` §2.2 担心的"边权不归一化则高频概念垄断"**。

**边权两种算法**：

$$w_{ji} = e^{-\rho\,|\tau_i-\tau_j|} \quad (\text{时序边}), \qquad w_{ji} = \operatorname{sim}(\mathbf{h}_i,\mathbf{h}_j) \quad (\text{语义边})$$

$e\approx2.718$；$\rho=0.01$。**时间差越大 → 权重越小**（差 100 时 $e^{-1}\approx0.37$）。

### ③ 侧抑制 [Lateral Inhibition]

$$\hat{u}_i^{(t+1)} = \max\!\Big(0,\;\; u_i^{(t+1)} - \beta\!\!\sum_{k \in \mathcal{T}_M}\!\!\big(u_k^{(t+1)} - u_i^{(t+1)}\big)\cdot \mathbb{I}\big[u_k^{(t+1)} > u_i^{(t+1)}\big]\Big)$$

**激活最高的几个节点主动"压制"比它们低的节点。** $\beta=0.15$；$\mathcal{T}_M$ = 势最高的 $M=7$ 个；$\mathbb{I}[\cdot]$ = 只被比我高的压制；$\max(0,\cdot)$ 防负数。

> **为什么要抑制**：只扩散不抑制，几轮后**整张图全亮**，等于没筛选。

### ④ 转成"放电率"

$$a_i^{(t+1)} = \sigma\big(\hat{u}_i^{(t+1)}\big) = \frac{1}{1 + e^{-\gamma(\hat{u}_i^{(t+1)} - \theta)}}$$

$\sigma$ 是 **sigmoid [S 形函数]**：**把任何数压缩到 $0\sim1$**。$\gamma=5.0$、$\theta=0.5$。

**严格顺序**：**传播 → 侧抑制 → sigmoid**，重复 $T=3$ 次收敛。

> 💡 **$T=3$ 对本项目有用**：`l0_l3_activation_layers.md §2.6` 担心"in&out 频繁、延迟高"——**它证明 3 次迭代就够**。

## 4. 第三步：怎么挑要返回的记忆

$$S(v_i) = \lambda_1 \operatorname{sim}(\mathbf{h}_i, \mathbf{h}_q) \;+\; \lambda_2\, a_i^{(T)} \;+\; \lambda_3 \operatorname{PageRank}(v_i)$$

$$\lambda_1=0.5,\qquad \lambda_2=0.3,\qquad \lambda_3=0.2$$

**PageRank**：Google 最早的核心算法——**"被很多人链接的网页就重要"**。这里同理：**被很多概念连的概念，是枢纽性的、公共的。**

> 三路 = **字面像不像（0.5）+ 此刻激活多高（0.3）+ 全局地位多重要（0.2）**。
> 🔑 **这正是 `l0_l3_activation_layers.md §5.2`「方法1（每条记忆自己的联想）vs 方法2（这批记忆共同的联想）」的现成实现**：激活项 = 局部，PageRank 项 = 共识。

**拒答门控 [Uncertainty-Aware Rejection]**：$C_{\text{ret}}$ = 激活最高节点的能量，

$$C_{\text{ret}} < \tau_{\text{gate}} = 0.12 \;\Longrightarrow\; \text{直接回答"我不知道"}$$

## 5. 它的失败案例（对本项目最有价值）

> 问 *"John 的夹克是什么颜色？"* → Top-1 "机场之旅"（0.85，**是 hub**）、Top-2 "出租车"（0.72）
> **正确答案"绿夹克"只有 0.11 → 被侧抑制剪掉**

**自我诊断**：高度数 hub 积累过多激活，**侧抑制把弱连接的正确细节压死**。

> 🔴 **含义**：**fan effect 解决了"扩散太广"，但没解决"hub 掩盖细节"。这是它留给本项目的一条真缝。**

## 6. 结果

**LoCoMo**：1540 题，分 **Single-Hop [单跳]** / **Temporal [时序]** / **Multi-Hop [多跳]** / **Open-Domain [开放域]** / **Adversarial [对抗]**。

| 系统 | 多跳 | 时序 | 开放 | 单跳 | 对抗 | **平均\*** |
|---|---|---|---|---|---|---|
| **Synapse** | **35.7** | **50.1** | **25.9** | **48.9** | **96.6** | **40.5** |
| Zep | 35.5 | 48.5 | 23.1 | 48.0 | 65.4 | 39.7 |
| MemGPT | 26.7 | 25.5 | 9.2 | 41.0 | 43.3 | 28.0 |
| GraphRAG | 16.5 | 22.4 | 10.1 | 24.5 | 15.2 | 18.3 |

> ⚠️ **平均\* = 排除对抗类**。换口径数字就变。

**消融**：

| 拆掉 | 平均 | 掉幅 | 哪栏崩最狠 |
|---|---|---|---|
| 完整版 | 40.5 | — | — |
| 拒答门控 | 40.3 | $-0.2$ | 对抗 $96.6\to67.2$ |
| 侧抑制 | 39.4 | $-1.1$ | 开放 $25.9\to22.4$ |
| fan effect | 36.1 | $\mathbf{-4.4}$ | 开放 $\to\mathbf{16.8}$ |
| 图结构 | 32.9 | $\mathbf{-7.6}$ | 时序 $\to25.4$ |
| 时间衰减 | 30.7 | $\mathbf{-9.8}$ | 时序 $\to\mathbf{14.2}$ |
| 全部激活动力学 | 30.5 | $\mathbf{-10.0}$ | 全线 |
| **只用向量** | **25.2** | $\mathbf{-15.3}$ | 全线 |

> 🔑 **最后一行是核心证据**：**"只用向量"掉 15.3 分** → 图 + 动力学值 15 分。
> ⚠️ 对比 Mem0 自报"加图只提升约 2%"。**所以有价值的不是"图"，是"图 + 动力学"。**

## 7. 对本项目有什么用

1. $\operatorname{fan}(j)$ **除以出度** → 直接搬来解"高频概念垄断 / Hub Explosion"
2. **消融方法论** → 回答 GPT 的「**删掉哪个，整个系统就失去灵魂？**」
3. **它的失败（Cognitive Tunneling）** → 改进入口：**抑制只作用于同类节点**，或**对 hub 额外惩罚**

---

# 第二篇：Nemori

> *What Deserves Memory: Adaptive Memory Distillation for LLM Agents* ｜ arXiv 2508.03341 ｜ 复旦 / 上财 / 北航 / 盛大 ｜ **免训练**

## 1. 它想解决什么

**一句话**：*"什么值得记住？答案是：预测不到的。"*

它把系统分两段：**distillation [蒸馏]**（进来时变成什么样）与 **management [管理]**（进来后怎么维护）。

**它点名批评现有做法（原文）**：

> 现有方法依赖 **predefined heuristics [预设的启发式规则]**——**importance scores [重要性打分]**、**emotional tags [情绪标签]**、**factual templates [事实模板]**，**编码的是设计者直觉**，而非从数据里学。

🔴 **这段话直接冲着本项目的方法论**：人工 concept schema、人工 EMO 字段、手写 `parent` 树、人工 gold——**全部落在它批评范围内**。

**理论来源**：**Predictive Coding Theory [预测编码理论]**、**Free Energy Principle [自由能原理]**（Friston 2010）、"**大脑是预测机器**"（Clark 2013）。

> 推论：**能被预测的 = 冗余的 → 不值得记。**

## 2. 三条先验 [priors]

| prior | 中文 | 大白话 |
|---|---|---|
| **Structure Prior** | 结构先验 | **对话天然有"段落感"**，别硬切成等长块 |
| **Representation Prior** | 表示先验 | **原始对话是"我视角"且啰嗦的**，要改写成叙事 |
| **Distillation Prior** | 蒸馏先验 | **只记预测不到的** |

## 3. 模块一：情节记忆整合

### ① Local Message Partitioning [局部消息切分]

缓冲区攒满 $w$ 条时触发：

$$\mathbf{O} \leftarrow f_{\text{LLM}}\big(\mathcal{P}_{\text{par}} \parallel \mathcal{B}_t\big)$$

$\mathcal{B}_t$ = 消息缓冲队列；$\parallel$ = "拼在一起喂给 LLM"；$\mathbf{O}$ = LLM 给出的**划分**。
判据：**话题变化（最高优先）/ 意图转变 / 时间间隔 $>30$ 分钟 / 结构信号 / 内容相关度 $<30\%$**；原则"**拿不准就切**"；一个情节通常 **2~15 条**。

### ② Narrative Episode Generation [叙事情节生成]

$$(N_j,\, c_j) \leftarrow f_{\text{LLM}}\big(\mathcal{P}_{\text{nar}} \parallel P_j\big)$$

$$\mathbf{v}_j \leftarrow f_{\text{emb}}\big(c_j \parallel N_j\big)$$

$$M_j = \big(c_j,\; N_j,\; P_j,\; \mathbf{v}_j\big)$$

$N_j$ = **叙事 [narrative]**；$c_j$ = **线索 [cue]**（概括性提示）；$P_j$ = **原始消息**（保留）。

> 🔑 **关键工程选择**：**嵌入的是"线索+叙事"，不是原始对话。** 消融证明这样检索**比原文更好**；同时**保留原文**，检索到后可返回原文——**即本项目所说的"双模式"。**

### ③ Associative Memory Integration [联想记忆整合]

**问题**：上一步按窗口切，**完整事件可能被窗口边界切断**。此步负责**粘回去**。

1. 余弦相似度取 $K_e=5$ 个候选
2. **让 LLM 判断该不该合并**（提示词角色："情节记忆合并决策专家"）
3. **合并判据（原文）**：**该合并** = 同一件事／同一次会话 ∧ 时间接近或重叠 ∧ 主题延续或不同视角 ∧ 合起来更完整；**不该合并** = 不同事件（哪怕主题像）∧ **间隔 $>1$ 小时** ∧ 上下文或参与者不同
4. 合并后：

$$M_\nu = \big(c_\nu,\; N_\nu,\; P_k \| P_j,\; f_{\text{emb}}(c_\nu \| N_\nu)\big)$$

**即用新叙事重算嵌入，原文直接拼接不重算**——术语叫 **supersede [取代]**。

## 4. 模块二：语义知识蒸馏（它的灵魂）

### ① 先"预测"

$$\mathcal{S}_{\text{in}} \leftarrow \operatorname{Evoke}\big(\mathcal{M}_{\text{in}},\, \mathcal{M}\big) \;=\; \operatorname{Top\text{-}}K_s\Big\{\, S_r \in \mathcal{D}_s \;\Big|\; \operatorname{sim}(\mathbf{v}_{\text{in}}, \mathbf{u}_r) > \tau \,\Big\}$$

$$\tau = 0.70$$

$$\hat{P}_{\text{in}} \leftarrow f_{\text{LLM}}\big(\mathcal{P}_{\text{ant}} \parallel c_{\text{in}} \parallel \mathcal{S}_{\text{in}}\big)$$

$\operatorname{Evoke}$ = 从语义库 $\mathcal{D}_s$ **唤起**相关旧知识；$\hat{P}_{\text{in}}$ = **预测出的情节**。
**schema [图式]** = 心理学词，"脑子里已有的预期框架"（看到"咖啡厅"自动补出咖啡、桌子、人声）。

> 🔴 **整篇最巧的一行**：
> **合成预测时，只给 LLM「新情节的线索 $c_{\text{in}}$ + 已唤起的旧知识 $\mathcal{S}_{\text{in}}$」，绝不给原始情节 $P_{\text{in}}$！**
> **为什么**：给了原文，"预测"就退化成"抄写"，误差恒为 0，机制失效。**这是防作弊设计。**
> **本项目以后做"联想 / 涌现"评测，可信度就取决于有没有堵住这个漏洞。**
> 提示词还强调：要预测 *"实际发生的**内容与知识**，**不是写作风格和格式**"*，并显式列出要忽略的项（文风、格式、具体措辞、有无时间戳、正式程度）。

### ② 再"比差"

$$\mathcal{K}_{\text{in}} = \{k_1,\, k_2,\, \dots,\, k_d\} \leftarrow f_{\text{LLM}}\big(\mathcal{P}_{\text{dis}} \parallel P_{\text{in}} \parallel \hat{P}_{\text{in}}\big)$$

只抽**"存在于原文、但预测里缺失或说错了"**的知识。准则（原文）：
**要** = 事实且**长期为真** / 具体（人名、书名、偏好、理由）/ **对将来有用** / 预测没覆盖；
**不要** = 临时状态或情绪 / 对话流程和风格 / 预测已说到的 / 寒暄废话。

> 🔴 **必须知道的事实**：**它的"预测误差"根本不是一个数字。**
> 论文全文**没有误差公式，也没有蒸馏阈值**；条目数 $d$ **由 LLM 自定、无上限**；唯一的 $\tau=0.70$ 是 $\operatorname{Evoke}$ 的相似度门槛。
> **即："预测误差"只是"LLM 当场写出来的一堆句子"，不是可计算的量。**
> → 这既是它的弱点（不严谨、难复现），**也是本项目的机会**：**把"什么值得记"变成真正可算的量，就赢它一手。**

### ③ 再入库

$$\mathbf{u}_q \leftarrow f_{\text{emb}}(k_q)$$

$$\tilde{S}_q = \{(k_h, \mathbf{u}_h)\}_{h=1}^{K_m} \leftarrow \operatorname{Search}\big(\mathcal{D}_s,\, \mathbf{u}_q,\, K_m\big), \qquad K_m = 5$$

$$(\delta,\ \text{idxs},\ k_\mu) \leftarrow f_{\text{LLM}}\big(\mathcal{P}_{\text{con}} \parallel k_q \parallel \{k_h\}\big)$$

$$\delta \in \{\,\text{new [新建]},\ \ \text{merge [合并]},\ \ \text{conflict [冲突]}\,\}$$

$\text{new}$ → 插入；$\text{merge}$ → 用统一表述 $k_\mu$ **取代**原有几条（$\le 100$ 词）；$\text{conflict}$ → **删过时的、换新的**。

### 它的两个接口

$$\operatorname{Evoke}(\cdot) = \text{读侧（唤起)}, \qquad \operatorname{Consolidate}(\cdot) = \text{写侧（巩固）}$$

只有两个口子 → 自称 **management-agnostic [对管理方式无耦合]**，可接任意记忆系统。

> 🔑 **这两个接口就是本项目 C/M/S 三层之间该用什么接口的现成范例。**

## 5. 结果——**必须看清它赢在哪**

| 系统 | GPT-4.1-mini | GPT-4o-mini |
|---|---|---|
| **Nemori** | **80.8** | **73.0** |
| **Full Context**（全部对话塞进上下文） | **80.6** | **72.3** |
| LangMem | 73.4 | 51.3 |
| Mem0 | 66.3 | 61.3 |
| Zep | 61.6 | 58.5 |

> 🔴 **它只比"全上下文"高 0.2 / 0.7 分。** 论文原文自己写的是 *"**slightly exceeds** Full Context"*（**略微**超过）。
> **准确率上它几乎没赢。它赢在成本：**
>
> $$\text{LLM 调用次数}:\ 920.6 \to 373.2 \quad (\text{省 } 59.5\%)$$
> $$\text{总 token}:\ 1010.2 \to 322.9 \quad (\text{省 } 38.7\%)$$
> $$\text{检索阶段 token 省 } 88\%,\qquad \text{总延迟省 } 47\%$$

**LongMemEval_S**：平均 $55.0\to64.2$（4o-mini）/ $65.6\to74.6$（4.1-mini）；token 省 95~96%；"单会话偏好" $6.7\to46.7$ 最猛。

| 消融 | 4o-mini | 4.1-mini |
|---|---|---|
| 语义蒸馏 | $73.0\to54.7$（$\mathbf{-25.1\%}$） | $80.8\to76.9$（$\mathbf{-4.8\%}$） |
| 情节层 | $73.0\to65.0$（$-11.0\%$） | $80.8\to74.9$（$-7.3\%$） |
| 预测误差 vs 直接蒸馏 | $65.0$ vs $52.0$（$\mathbf{+25.0\%}$） | $74.9$ vs $65.5$（$+14.4\%$） |
| 它自带的管理 | $64.6$ vs $65.0$（**"几乎无影响"**） | $74.7$ vs $74.9$ |

> 🔴 **两个问题**：① **"拆掉语义蒸馏"在两个模型上掉幅差 5 倍**（$-25.1\%$ vs $-4.8\%$）——同一零件换模型后重要性完全不同；② **它自带的"管理"几乎没用**，作者归因"LoCoMo 里少有知识更新"。

## 6. 它的局限（原文两条，很诚实）

1. **只管蒸馏，管理与检索用朴素 [naive] 策略**。原话：*"我们报告的性能应当被理解为反映了这个设计范围，而不是一个完整记忆系统能达到的上限。"*
2. 接口目前是**概念性的**，集成需 case-by-case。
3. 附录承认 **Open-Domain 低于最强基线**（差 6.8% / 3.8%），归因"依赖 backbone 世界知识"——例子很妙：**对话里从头到尾没出现过 "UNO" 这个词，记忆再怎么组织也变不出这个词。**

## 7. 对本项目有什么用

1. $\operatorname{Evoke}/\operatorname{Consolidate}$ **两个接口** → C/M/S 之间接口的设计范式
2. **"合成预测时不给原始情节"** → 做评测时必须堵的漏洞
3. **它明确批评"预设启发式 = 设计者直觉"** → **必须准备好辩护**
4. 🔴 **它的"预测误差"不是数字** → **这是本项目的机会**

---

# 第三篇：HeLa-Mem

> *Hebbian Learning and Associative Memory for LLM Agents* ｜ **ACL 2026 长文**（pp.13757–13769）｜ HKUST-GZ / 吉大 / 港中文

## 1. 它想解决什么

**一句话**：*"一起被用到的，就连得更紧。"*

**它的批评（原文）**：现有系统把历史编码成 embedding、**只按语义相似度检索**，*"无法捕捉人类记忆的**联想结构 [associative structure]**"*。

它把现有工作分三类并批评其**各自孤立发展**：**知识组织**（A-Mem、Think-in-Memory）/ **检索机制**（MemoryBank、RAG、Generative Agents）/ **架构驱动**（MemGPT、SCM、Mem0、MemoryOS）。更根本的批评：**忽略记忆结构的"动态演化 [dynamic evolution]"**。

**它从生物学借三个机制**：**association [联想] / consolidation [巩固] / spreading activation [扩散激活]**。

## 2. 记忆怎么存：**两层**

**第一层：情节图 [Episodic Graph]**
- **节点** = 一轮对话一个：**原文 + 嵌入 + 时间戳 + 抽取的关键词 + 说话人角色**
- **边** = associative connections [联想连接]，权重 = 关联强度
- **初始**："**连续轮次之间用小权重连起来**"
- **粒度 [granularity]** = **单轮对话**

**第二层：语义存储 [Semantic Storage] —— 三类**

| 类型 | 中文 | 装什么 | 特别之处 |
|---|---|---|---|
| **User Model** | 用户模型 | 对用户的理解 | 🔴 **带 confidence scores [置信度分数] 与证据** |
| **Factual Memory** | 事实记忆 | 客观事实 | 带**绝对时间戳** |
| **Agent Knowledge** | 智能体知识 | | 🔴 **persona [人格] / preferences [偏好] / behavioral patterns [行为模式]** |

每条语义记录带 **traceable evidence links [可追溯证据链]**，**指回来自哪几轮对话**。

> 🔴 **这是本项目最需要立刻核实的地方**：`User Model` + `Agent Knowledge` **与 S = Soul Graph 非常接近**，**可能是 S 层的先占者**（`OPEN_ISSUES` H13）。

## 3. Hebbian 学习 —— 它的核心，也是对本项目最有用的一条

**Hebbian learning [赫布学习]** 来自神经科学（Hebb, 1949）：

> **"Neurons that fire together, wire together."**
> **一起激发的神经元，会连在一起。**

**翻译**：两条记忆**每次被一起检索到** → 连接**变强**；长期不一起出现 → **变弱**。

$$w_{ij}^{(t+1)} \;=\; (1-\lambda)\, w_{ij}^{(t)} \;+\; \eta \cdot \mathbb{I}\big[\,v_i,\, v_j \in K_t\,\big]$$

$$\lambda = 0.995, \qquad \eta = 0.02$$

| 符号 | 含义 | 数值 |
|---|---|---|
| $w_{ij}$ | 节点 $i$ 与 $j$ 之间边的**权重** | 初始很小 |
| $(1-\lambda)$ | **"保留多少旧值"** → **synaptic decay [突触衰减]** | 保留 $99.5\%$，每次掉 $0.5\%$ |
| $\eta$ | **强化力度** | $0.02$ |
| $\mathbb{I}[\cdot]$ | $i,j$ 本次被一起检索到 = 1，否则 = 0 | — |
| $K_t$ | 第 $t$ 次检索返回的集合 | — |

**用人话**：**每检索一次，旧连接强度 $\times0.995$；如果这次它俩被一起选中，就额外 $+0.02$。**

> 🔑 **这就是本项目 evidence「还没详细设计」的现成起点**：
> `l0_l3_activation_layers.md §5.4` 写过——**"evidence 是在被一起使用中长出来的"**；**这篇把它写成了公式，且把"强化"与"衰减"合在一行。**

> ⚠️ **两个问题**：① **两个时间尺度混用**——$\lambda=0.995$ 按**"检索了多少次"**衰减，而另一处 $\tau=60\ \text{days}$ 按**真实日历时间**；② **没有权重上限 / 归一化 / 裁剪**，理论上可无限增长。

## 4. Reflective Agent [反思代理]：**枢纽检测 → 蒸馏**

### ① Hub Detection [枢纽检测]

$$D(v_i) \;=\; \sum_{j \in \mathcal{N}(i)} w_{ij} \;>\; \delta_{\text{hub}}$$

**把某节点所有邻边权重加起来**，超过 $\delta_{\text{hub}}$ 说明成了"枢纽" → 触发下一步（$\delta_{\text{hub}}$ 论文**未给数值**）。

### ② Hebbian Distillation [赫布蒸馏]

> **把「枢纽节点 + 连接很强的邻居」打包交给 LLM，合成一条"陈述性语义条目 [declarative semantic entry]"**。

> 🔴 **这是"从大量局部交互里让高层知识自己长出来"的一个已发表机制。**
> **但按本项目 `plan_emergence.md §2` 的判据，它不算"涌现"**：
> - 判据②「**非直接规则输出**」——它是 **"过阈值 → 调一次 LLM 合成"**，**一条固定规则 + 一次 LLM 调用**
> - 判据①「**不可归因**」——合成的话是 **LLM 当场写的**，正是本项目自划的红线：**"借主模型的归纳能力 ≠ 记忆系统的自组织"**
> **这既是它的弱点，也正是本项目的切入口。**（标为判断。）

### ③ Adaptive Forgetting [自适应遗忘]

**必须同时满足三个条件**（是"且"，很保守）：

$$\text{forget}(v_i) \iff \underbrace{\Big(\sum_{j} w_{ij} < \delta_{\text{prune}}\Big)}_{\text{总边权很小}} \;\wedge\; \underbrace{\big(\Delta t_{\text{silent}} > \delta_{\text{age}}\big)}_{\text{静默很久}} \;\wedge\; \underbrace{\big(\text{recent access} = 0\big)}_{\text{近期零访问}}$$

（$\wedge$ 读作"且"；$\delta_{\text{prune}}$、$\delta_{\text{age}}$ 论文**也未给数值**。）

## 5. 检索：三个阶段

$$\textbf{① Base Activation [基础激活]}$$

$$S_{\text{base}}(v_i) = \underbrace{\Big(\operatorname{sim}(\mathbf{q}, \mathbf{e}_i) + \alpha \cdot \operatorname{keyword\text{-}match}(\mathbf{q}, v_i)\Big)}_{\text{语义相似} \;+\; \text{关键词命中}} \cdot \underbrace{e^{-\Delta t / \tau}}_{\text{时间衰减}}, \qquad \tau = 60\ \text{days}$$

$$\textbf{② Spreading Activation [扩散激活]}$$

$$S(v_j) = S_{\text{base}}(v_j) \;+\; \beta \sum_{i \in \mathcal{N}(j)} S_{\text{base}}(v_i)\cdot w_{ij}, \qquad \beta = 0.1$$

$$\textbf{③ Dual-Path Ranking [双路排序]}$$

$$R_{\text{final}} = \underbrace{\operatorname{Top\text{-}}k\big(S_{\text{base}}\big)}_{\text{路 1}} \;\cup\; \underbrace{\operatorname{Top\text{-}}m\Big(S \;\Big|\; v \notin \operatorname{Top\text{-}}k(S_{\text{base}})\Big)}_{\text{路 2：flip path [翻转路径]}}$$

- **①** 先算"基础分"：**语义像不像 + 关键词中没中 + 时间新不新**
- **②** 再**沿边扩散**：邻居基础分高、连接又强，我也跟着高
- **③** 最聪明的一手：**路 1** = 基础分最高的 $k$ 个；**路 2** = **基础分不高、但扩散后才浮上来的**，取 $m$ 个

> 🔑 **"路 2"为什么重要**：它专门捞**"字面不像、但通过联想找得到"**的记忆。
> **而 InMind 那篇恰好证明：这类"隐式关联"正是 query 检索的结构性盲区。**
> **HeLa-Mem 相当于给这个盲区开了一条专用通道，且几乎不花额外成本。**

**超参数**：$\tau=60$ 天；情节层 $k=10$、语义层 $k=5$；$\eta=0.02$、$\lambda=0.995$、$\beta=0.1$、扩散阈值 $\theta=0.6$。

## 6. 结果

| 系统（GPT-4o-mini） | 多跳 | 时序 | 开放 | 单跳 | token 消耗 |
|---|---|---|---|---|---|
| **HeLa-Mem** | **40.14** | 47.29 | **29.70** | **51.89** | **1,010** |
| MemoryOS | 38.39 | 29.52 | 23.75 | 45.86 | 2,000 |
| A-Mem | 27.02 | 45.85 | 12.14 | 44.65 | 2,520 |
| MemGPT | 26.65 | 25.52 | 9.15 | 41.04 | **16,977** |

**LongMemEval-S 总准确率**：$65.40$ > A-MEM $62.60$ > NaiveRAG $61.00$ > Mem0 $53.61$ > MemoryOS $44.80$。

> ⚠️ **但它不是每格第一**（论文自报）：Qwen2.5-14b 多跳 $36.59<38.19$（MemoryOS）；Qwen2.5-3b 开放域 $12.24<13.57$；LongMemEval-S 单跳 $78.85<85.90$（NaiveRAG）。

| 消融 | 平均分 | 评价 |
|---|---|---|
| 完整版 | **34.74** | — |
| **遗忘机制** | **34.28** | 🔴 **"几乎没有影响"**——归因：对话仅约 300 轮，**"还没把记忆容量撑满"** |
| 扩散激活 | 32.19 | $-2.55$ |
| **反思代理** | **29.87** | $\mathbf{-4.87}$（掉最多） |

> 🔴 **"拆掉遗忘几乎没影响"——要牢牢记住。**
> 本项目要做 **M1/M2/M3 分区 + 降舱**，而这篇的消融说：**在这个规模上"遗忘"没有可测价值**。
> 同时 **SYNAPSE 根本没有分层**（只有连续激活 + 阈值），却拿了 LoCoMo 第一。
> → **要论证"分层有必要"，必须选一个"会撑满"的规模**，否则会重复它这个结果。

## 7. 它的局限（原文两条）

1. **cold start [冷启动]**：Hebbian 权重需**足够长的交互历史**累积，**早期会话收益弱**；未来拟用"语义相似度"作初始权重。
2. **质量依赖底层 LLM**：蒸馏时的幻觉／推理错误会**传播进长期存储**。

> ⚠️ **可复现性问题**（核对所得）：$\alpha$、$\delta_{\text{hub}}$、$\delta_{\text{prune}}$、$\delta_{\text{age}}$ **正文一个数值都没给**；$\theta$ **根本不在任何正文公式里出现**。GitHub 仓库抓取失败，**实现未核实**。

## 8. 对本项目有什么用

1. ⭐ **Hebbian 公式** → evidence「还没详细设计」的**现成起点**
2. ⭐ **Dual-Path Ranking 的 flip path** → **直击 InMind 的隐式关联盲区**，且便宜
3. **Hub 检测 → 蒸馏** → "涌现"目标的**最近邻**，而**按本项目判据它不算涌现**
4. ⚠️ **"拆掉遗忘无影响"** → 对 M 分层的一记警告

---

# 三篇放在一起

| 论文 | 一句话 |
|---|---|
| **SYNAPSE** | *"不是去找相似，而是让能量在图上流。"* |
| **Nemori** | *"能被预测的就是冗余的，记住预测不到的。"* |
| **HeLa-Mem** | *"一起被用到的，就连得更紧。"* |

| | SYNAPSE | Nemori | HeLa-Mem |
|---|---|---|---|
| 管哪一段 | **找**（读） | **存**（写） | **存 + 找** |
| 核心算子 | 扩散 + 侧抑制 | 预测误差 | 赫布共激活 + 扩散 |
| 高层是什么 | **概念节点** | 自然语言知识条目 | 自然语言陈述条目 |
| 有"概念之间爬" | ✅ | ❌ | ❌ |
| 入口 | 问题 | 问题 | 问题 |
| 需要训练吗 | ❌ | ❌ | ❌ |

## 数学够不够？——**够读主干，缺两块**

**够用的**（高中已会）：向量与点积 → 余弦相似度；指数函数 $e^x$ → 时间衰减；求和 $\sum$ → 传播公式；概率与平均 → 大部分指标。

| 要补的 | 为什么必须 | 难度 |
|---|---|---|
| **图论一点点**：节点、边、度、邻居、路径 | 否则读不懂"扩散""hub""Top-15 入边" | **很低**，一两小时 |
| 🔴 **统计推断**：方差／标准差、置信区间、显著性检验（$t$ 检验） | **做实验的硬需求**——现 18 题，每题值 5.6pp；审稿人必问"你的提升是真实的还是噪声" | **中等**，但**必须先补** |

**暂时不需要的**：
- **微积分**（求导、积分）——**三篇都不用**，**因为它们全都不训练模型**；"冻结主模型"路线**天然避开了高等数学最硬的坎**。
- **线性代数**（矩阵、特征值）——只有想改 attention 内部结构时才需要。

> 💡 **判断**：**数学不会挡住读懂这三篇、也不会挡住复现它们的机制。真正会挡住的是统计——因为必须证明"我的提升不是运气"。**
