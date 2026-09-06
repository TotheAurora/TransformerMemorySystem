# Memory Unit 定稿（Spec v1.0）

> 状态：**v1.0（拍点已收敛，可据此写 `src/tms/memory/emo.py` 最小子集）**。
> 收敛史与正交轴纪律：`docs/discussions/memory_unit_convergence.md`。
> 挂起/待研（本 spec 不锁）：relation 并入 attribute 否=待实验（`docs/discussions/relation_type_pending.md`）；level 语义=挂起（`docs/discussions/l1_l3_level_definition.md`）。

---

## 1. 一句话定位

Memory Unit（EMO，可演化记忆对象）是体系的最小记忆原子：
> **不是"一个向量"、也不是"一句话"，而是"有结构、有时间、有状态、有证据"的语义记忆对象。**
> 向量（embedding）只是它的 Representation，不是它本身。

骨架缩写：**`m = (C, R, T, S, E)`**
- **C** 记住什么（内容本体）· **R** 用什么表示（文本/向量）· **T** 什么时候 · **S** 活到什么程度（记忆状态）· **E** 为什么信它（证据）

---

## 2. 五元骨架图

```
MemoryUnit
├─ C  Content        记住什么（语义骨，相对不变）
├─ R  Representation 怎么表示 / 检索
├─ T  Time           什么时候
├─ S  State          现在活到什么程度（最会变）
└─ E  Evidence       为什么信它（含关系/血缘锚）
```

---

## 3. 二级结构（每元里装什么）

### C · Content —— 记住什么（本体，近不变）
| 字段 | 说明 | 备注 |
|---|---|---|
| `id` | **全局唯一** | 可引用/回滚/Supersede/evidence 指向的**基石** |
| `content` | **语义骨**：concept 引用 + subject 主锚 + SPO 三元组断言集（每断言 主语-谓词-对象，**对象可为值 或 实体引用**） | 形态由 `type` 定 |
| `type` | 内容类别：`attribute/event/preference/goal/relation` | fact 并入 attribute；relation 保留**待实验** |
| `modal` | 陈述认识论身份：`fact/belief/hypothesis/reported/fiction` | **不单列 preference**；与 type 正交 |
| `subject` | **寻址主锚**（单值，常=叙述者我） | 寻址"分辨主体"用；多实体写 content 三元组 |
| `owner` | 记忆**属主**（哪个库/用户/分支） | 单用户=我 |
| `source` | **来源**（可空小参数） | 默认空=自述(来源=subject)；转述/跨库/分支才填 |
| `concept` | 属于哪个概念（引用，不内嵌） | 本体放 Concept Graph，EMO 只挂引用 |

### R · Representation —— 怎么表示 / 检索（"肉"）
| 字段 | 说明 |
|---|---|
| `text` | 原文/可读（内容的主要表示） |
| `embedding` | bge 语义向量（派生表示，可重算） |

> C 管"语义骨"、R 管"表示肉"——原文在 R.text，不重复存进 C。向量只检索，不担真值/时间/版本。

### T · Time —— 什么时候
| 字段 | 说明 |
|---|---|
| `created_at` | 何时写入（何时听到） |
| `event_at` | 事件**何时发生**（≠听到时间） |
| `updated_at` | 最近何时更新 |

### S · State —— 活到什么程度（会变，随演化更新）
| 字段 | 含义 | 范围 | 由谁驱动 |
|---|---|---|---|
| `level` | L1/L2/L3 哪层 | L1/L2/L3 | 语义挂起，见 §6 |
| `confidence` | 可不可信 | 0~1 | 证据：证据强、来源可靠→高 |
| `stability` | 说法稳不稳/矛不矛盾 | 0~1 | 复现：反复一致→稳 |
| `activation` | 最近热不热 | 0~1 | 被使用→涨；久不用衰减（负反馈）|
| `importance` | 整体值不值钱（升舱/优先）| 0~1 | 长期价值，静态 |
| `validity` | 相对现在还成不立 | past/current/future | **证据写动作：current→past（跳变）** |

> **S 参数绝不并成一个分。** `validity` 机制**独立**于其余强度字段——它不是巩固渐变算出的，只由"新证据写入、把旧记忆 supersede"这一动作设置。`importance` 是静态长期值；上下文相关度（salience）是**检索层运行时现算**，不存 S。

### E · Evidence —— 为什么信它（+ 关系/血缘锚）
| 字段 | 说明 |
|---|---|
| `evidence` | 证据链，每条含：来源引用（指向来源 EMO `id` 或对话）+ 时间 + 原话 +（可选 `source`/attribution） | 支撑冲突/修正/降级/回滚/审计；抽象 EMO 靠它指向底层，作 **血缘锚** |

---

## 4. 取值表

### type（内容是什么 → 决定 C 形态）
| type | 例子 | C 形态 |
|---|---|---|
| attribute | 住上海 | SPO（主语-谓词-值 或 -实体引用）|
| event | 去年参赛 | 论元：时间+地点+施事/受事 |
| preference | 喜欢安静咖啡馆 | 主语-倾向-对象 |
| goal | 想学会证明题 | 主语-目标-对象 |
| relation ⚠️ | 我和小A是同学 | 实体A-关系-实体B（并入否=待实验）|

### modal（以何身份说 → 决定信到几成）
| modal | 它是什么 | 系统怎么做 |
|---|---|---|
| fact | 客观可核实 | 当硬事实、能证伪 |
| belief | 主体观点/无对错 | 不当真值（偏好=type=preference + modal=belief）|
| hypothesis | 未证实推测 | 不当定论、记依据 |
| reported | 他人转述/观点 | 不当"我的事实"，**记 source** |
| fiction | 虚构/假设 | 绝不当事实 |

### validity（相对现在处于哪档 → 选"现在"那条；目标也并入此三态）
| validity | 意思 | 例子 |
|---|---|---|
| past（superseded）| 已过时/已成历史 | 以前住北京 |
| current | 现在现行/正在追 | 现在住上海 |
| future（upcoming/pending）| 已安排未发生 | 下周去东京 |

> 统一三态供所有 type 用（goal 不开 achieved 小灶：达成=从 current 翻 past）。`validity` 只管相对现行，`event_at` 管发生在哪个日历时间（"明天面试"= validity=future + event_at=明天）。

---

## 5. 主体维度厘清（owner / subject / source 三轴分离）

| 轴 | 管什么 | 锚 |
|---|---|---|
| `owner` | 记忆存谁的库/属主 | 跟"库"走 |
| `subject` | 内容在讲谁（寻址主锚，单值）| 跟"内容"走 |
| `source` | 话谁说的/从哪来（可空）| 跟"原话来源"走（不跟库走）|

- `subject` 单值 = **寻址主锚**（recall 分辨主体用），不试图装所有实体；内容涉及的多实体写进 `content` 三元组（O 可为实体引用）。
- `source` 默认空 = 自述（此时来源=subject）；仅在转述（`modal=reported`）或跨库/分支派生时填。
- 例子："小明说他讨厌香菜" = subject=?（被评价对象，或取叙述视角）+ owner=我 + source=小明（modal=reported 时 source 必填）。

---

## 6. 正交轴铁律与开放项

**Level ≠ Time ≠ Abstraction ≠ Importance ≠ Modal ≠ Validity ≠ 主体(owner/subject/source)。** 任何两根塌成一根，都丢"自由错开表达"的能力。

**开放项（本 spec 只登记，不锁语义）：**
- `level` 语义（成熟度档位 vs 抽象对象类）→ **挂起**，甲乙模型 + 裁定实验：`docs/discussions/l1_l3_level_definition.md`。
- relation 并入 attribute 否 → **待实验**：`docs/discussions/relation_type_pending.md`。
- 记忆演化 / 涌现 / 认识论深化 / 参数定值等研究分支：`docs/research/`。

---

## 7. 写模式（可演化 + 可审计的地基）

**append + supersede**：
- 新记忆**追加**，旧记忆**不删除**；
- 当新证据使旧陈述失效，旧记忆 `validity: current → past`（标记 superseded），再追加新的 current；
- 由此可回滚、可审计"一条记忆如何被现实一次次改写"（靠 `id` 指得到）。

## 8. 初始化原则（指引，细节见 research/param_dynamics）
- 初始化 = 设**先验区间**，不追求精确——真值由之后的巩固/使用/证据**演化收敛**。
- 起步值用"写入时免费可得"的信息：`modal × source` → confidence；内容时态 → validity；上下文相关度 → activation/importance 种子。
- 顶层 `subject`/`type` 由抽取内容时一并决定。

---

*定稿：研究协同官，2026-09-06。*
