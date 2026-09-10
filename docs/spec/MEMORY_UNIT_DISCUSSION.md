# Memory Unit 讨论记录（本会话整理版）

> 性质：**整理版，非逐字对话**。记录本会话中"我(研究协同官)与用户"围绕 Memory Unit 的直接讨论。
> 正式定稿结构见 **`docs/spec/memory_unit_spec.md`(spec v1.0，拍点已收敛)**。本文是讨论过程与理由的沉淀，供回看、决策与论文引用（文中提及的 "spec v0.1" 为当时版本，属历史记录）。
> 日期：2026-09-05 ｜ 本会话。

---

## 0. 起点（承接前任会话的既定事实）

- 用户已拍板采用其文件 #5 的骨架：**`m = (C, R, T, S, E)`**。
- 定性：Memory Unit 不是"一个向量"也不是"一句话"，而是"有结构、有时间、有状态、有证据"的语义记忆对象；**embedding ⊂ Unit，而非 = Unit**。
- 前任会话中已埋下若干"讨论了但没归位"的新轴：`importance`、`abstraction`、`modal`、`type`、`validity(真值)`、以及 E 作将来关系锚。

**本会话的任务 = 把这几根"正交轴"分别归到 C/R/T/S/E 的正确槽位，并钉死各轴取值。**

---

## 1. 归位草案：先分清"本体"还是"状态"

用户觉得概念越来越多、有点复杂，我给的收敛原则一句话：

> 一条记忆里，有的字段"定了就不动"(它是谁/讲什么/哪类声明)，有的"一直变"(它活到什么程度)。归位按此分——这也正是 `Level≠Time≠Abstraction≠Importance≠Modal` 各正交轴不能被互相取代的原因。

草案（与 memory_unit_spec 一致）：
- 本体(identity，近不变)：`id, type, content, modal, subject, owner, concept(引用)`
- 表示 R：`text / structured / embedding`
- 时间 T：`created_at / event_at / updated_at`
- 状态 State(会变)：`level, confidence, activation, stability, importance, validity`
- 证据 E：`evidence`(含将来可指向来源 EMO/对话的引用，作关系锚)

---

## 2. 三组概念辨析（关键澄清）

### 2.1 validity 和 modal 会不会重复？——不会，是"母-子轴"

| | 管什么 | 与时间关系 |
|---|---|---|
| **modal** | 这条声明属于**哪类真值承诺**：事实/观点/推测/转述/想象 | 与时间无关 |
| **validity** | 一个**已被当作事实**的断言，此刻**还成不成立** | 随世界变化 |

关键：
- modal 回答"该把它当硬事实信、还是当主观说法"；
- validity 回答"在会变的事实里，当下该取哪条"；
- **validity 只在 modal 属于"可核实、会随时间变"的那类(fact/plan)才被激活**——preference/opinion/fiction 不谈 validity(观点没有"现在失效"，改主意是产生新的，不是旧的过期)。
- ⇒ 不是第二条真假轴，而是**嵌在 fact 类内部的"现行版本"开关**。

### 2.2 type 和 modal 区别在哪？——"内容是什么" vs "拿什么身份说"

- **type(内容本体类别)**：这条记忆描述的是世界里的**哪种东西**——fact/attribute、event、preference、goal、relation、state。决定 C 的形态、怎么抽象。
- **modal(认识论来源)**：这条陈述是**以什么身份/可信度说出来的**——客观事实、主观、推测、他人转述、想象。决定检索时信它到几成、evidence 怎么验证。

两者**可自由组合**：例「我朋友说这家店好吃」= **type=preference(内容是朋友的偏好) + modal=reported(因为是别人说的)**。type 管内容，modal 管陈述，互不决定 ⇒ 须两轴分开。

### 2.3 evidence 将来要链接各类逻辑关系 —— 认同

evidence 不能只是一串"文本+时间戳"，将来是 Memory Graph / 逻辑关系(支持、冲突、因果)的**锚点**。一条抽象规律的可信，靠它 evidence 指向的底层 EMO；做冲突与 consolidation 反哺也沿 evidence 追溯。
⇒ **每条 evidence 须能携带"指向来源 EMO/对话记录 的引用 id"**，使 evidence 既答"为什么信它"，又作 L4/inference 关系与巩固的可追溯凭据(无链不写入、可回滚)。

---

## 3. 各轴取值敲定

### 3.1 type —— 是否舍去 fact？
结论：**可舍"fact"之名，但把 fact 与 state 合并成一个 `attribute`(属性/状态属性)**，代表"某主体在参照时点上成立的一条属性"，正是**会随世界变、需要 validity 追踪**的那类。
更根本的：type 真正该区分的不是名词，而是**三种不同的"时间-真值行为"**：

| type | 时间上怎么变 | 是否被 validity 管 |
|---|---|---|
| attribute(含原 fact/state) | 随世界变、有当前值 | ✅ past/current/future |
| event | 发生即成历史 | 基本不管 |
| goal | 有达成周期 | ✅ pending/achieved |
| preference | 会变、变了是新 preference | 松散 |
| relation(可选) | 同 attribute | ✅ |

### 3.2 validity —— 加"未来"档
从两态扩展到**时间三态**：
| validity | 意思 | 例子 |
|---|---|---|
| past(superseded) | 已过时 / 已成历史 | 以前住北京 |
| current | 现在现行 / 正在追 | 现在住上海 |
| future(upcoming/pending) | 已安排、还没发生 | 下周去东京 / 明年想考研 |

边界：validity 管"相对当前世界的达成/现行程度"，**event_at 管"发生在哪个日历时间"**——两者不冲突("明天面试" = validity=future + event_at=明天)。

### 3.3 modal —— 有哪些种类(收敛 6 类)
| modal | 是什么 | 系统该怎么做 |
|---|---|---|
| fact | 客观可核实 | 当硬事实、能证伪 |
| belief | 主体自己的观点(无对错) | 不当真值 |
| hypothesis | 未证实推测 | 不当定论、记依据 |
| reported | 他人转述/他人观点 | 不当"我的事实"、记 attribution |
| fiction | 虚构/假设/角色扮演 | 绝不当事实 |

两个"想塞但该挪走"的：**plan** 不放 modal(是 type=goal + validity=pending 的组合)；**state_own** 归 type=attribute，不是 modal。

---

## 4. 结构梳理(用户要求"别复杂")

给用户的一图记法：

> 一条记忆 = 记住什么(C) · 用什么表示(R) · 什么时候(T) · 活到什么程度(S) · 为什么信(E)

并澄清：实验真正用到的只是其中一小块 `id + content + concept + subject + state`；理论里 level/importance/evidence 等**先定结构留位、逻辑以后补**，不必全实现(呼应 003"别一上来堆模块")。

---

## 5. 落盘 memory_unit_spec.md(spec v0.1)

经上述讨论收敛，创建 `docs/spec/memory_unit_spec.md`：
- 五元骨架 C/R/T/S/E 一图 + 每元二级字段表；
- type / modal / validity 取值简表；
- 文末 §5 列待拍点。

---

## 6. 完整结构图(每个参数给可能取值)

本会话末给出带"每字段可能内容"的完整树，与 spec 一致，可作为绘图/实现对照。核心取值速查：
- **type**：attribute / event / preference / goal / relation
- **modal**：fact / belief / hypothesis / reported / fiction
- **validity**：past / current / future
- **level**：L1 / L2 / L3
- 数值类(0~1)：confidence / activation / stability / importance
- **evidence**：`[ {来源引用, 时间, 原话}, … ]`

---

## 7. 尚未拍板 / 待确认项(指向 spec §5)

> 🏁 **后续（2026-09-06 第 1 场已拍，本节保留为当时快照）**：四点均已收敛 —— ① type 以 attribute 取代 fact（C 骨 R 肉）；② validity 保留三态含 future；③ modal **不**单列 preference；④ relation 暂保留为独立 type 类，**留待实验裁定**。另 A1 id 全局唯一、A2 goal 统一三态、B1 validity 机制独立于 S、B2 source 可空、B6 append+supersede。详见 `docs/discussions/memory_unit_convergence.md` 与 **spec v1.0**。

1. **type 用 attribute 取代 fact**(fact∪state 合并)——草案已按此写，待确认。
2. **validity 含 future 档**——草案已按此写，待确认。
3. **modal 是否单列 preference**：草案目前**不单列**(偏好由 type=preference 表达、无对错由 modal=belief 涵盖)；若要 `preference_own` 需改。
4. **type 里 relation 保留为独立类**——草案已按此写；也可并入 attribute。

> 确认后据此写 `src/tms/memory/emo.py`，把 spec 落到代码。

---

## 8. 边界与前后衔接

- 本文只锁 **Memory Unit 数据层**；寻址实验用到的临时字段(subject/user/concept/state)与理论 EMO 的衔接、以及 L1-L3/L4/关系图等大方向，仍在 `SESSION_2026-09-05_…`、`ROADMAP.md`。
- 一条贯穿原则（多次重申）：**不要过度工程**——先定骨架、留空位，做哪个里程碑才填哪个，避免"结构堆叠"。
