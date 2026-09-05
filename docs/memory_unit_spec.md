# Memory Unit 定稿草案（Spec v0.1）

> 状态：**初稿，未最终拍板**。本文把散在 SESSION / 讨论里的 Memory Unit 定义收敛成一份可落盘的结构。
> 待确认项集中列在文末 §5。确认后据此写 `src/tms/memory/emo.py`。

---

## 1. 一句话定位

Memory Unit（EMO，可演化记忆对象）是体系的最小记忆原子：
> **不是"一个向量"、也不是"一句话"，而是"有结构、有时间、有状态、有证据"的语义记忆对象。**
> 向量（embedding）只是它的 Representation，不是它本身。

骨架缩写：**`m = (C, R, T, S, E)`**

- **C** 记住什么（内容本体）
- **R** 用什么表示（文本/向量）
- **T** 什么时候（时间）
- **S** 活到什么程度（记忆状态）
- **E** 为什么信它（证据）

---

## 2. 五元骨架图

```
MemoryUnit
├─ C  Content      —— 记住什么
├─ R  Representation —— 怎么表示 / 检索
├─ T  Time         —— 什么时候
├─ S  State        —— 现在活到什么程度（最会变的一块）
└─ E  Evidence     —— 为什么信它
```

---

## 3. 二级结构（每个元里装什么）

### C · 记住什么（本体，相对不变）
| 字段 | 说明 | 备注 |
|---|---|---|
| `content` | 记忆内容：自然语言原文 或 轻量结构化 | 形态由 `type` 决定 |
| `type` | 内容类别：`attribute / event / preference / goal / relation` | 决定 C 怎么写；fact 并入 attribute |
| `modal` | 陈述的认识论身份：`fact / belief / hypothesis / reported / fiction` | 决定"信它到几成"；与 type 正交 |
| `subject` | 句子**内在讲谁**（我/弟弟/朋友） | 寻址"分辨主体"用 |
| `owner` | 记忆**属主**（哪个用户） | 单用户="我"，多用户=用户名 |
| `concept` | 属于哪个概念（引用，不内嵌） | 概念本体放 Concept Graph，EMO 只挂引用 |

### R · 表示 / 检索
| 字段 | 说明 |
|---|---|
| `text` | 原文/摘要（内容的主要形式） |
| `embedding` | bge 语义向量（派生表示，可重算） |
| `structured` | 按 type 的结构化形态（可选） |

### T · 时间
| 字段 | 说明 |
|---|---|
| `created_at` | 何时写入（何时听到） |
| `event_at` | 事件**何时发生**（≠听到的时间） |
| `updated_at` | 最近何时更新 |

### S · 记忆状态（可变，随演化更新）
| 字段 | 说明 |
|---|---|
| `level` | 处在 L1/L2/L3 哪层（L1 最新鲜 → L3 最稳定） |
| `confidence` | 可信度（0~1）：证据强不强、来源可不可靠 |
| `activation` | 活跃度（0~1）：最近有没有被用 |
| `stability` | 稳定度（0~1）：说法一不一致 |
| `importance` | 重要度（0~1）：要不要升舱/优先检索 |
| `validity` | 相对现在是 `past / current / future` | 选"现在对不对"用；仅 modal 属"会变的真值类"才激活 |

### E · 证据（为什么信它 + 将来关系的锚）
| 字段 | 说明 |
|---|---|
| `evidence` | 证据链，每条含：来源时间 + 原话 + （将来可指向来源 EMO/对话 的引用 id） |

---

## 4. type / modal / validity 取值简表

### type（内容是哪种 → 决定 C 形态、怎么抽象）
| type | 例子 | C 形态 |
|---|---|---|
| attribute | 住上海 | SPO（主体-属性-值） |
| event | 去年参加竞赛 | 时间+地点+人物+经过 |
| preference | 喜欢安静咖啡馆 | 主体-倾向-对象 |
| goal | 想学会证明题 | 主体-目标-对象 |
| relation | 我和小A是同学 | 实体A-关系-实体B |

### modal（陈述拿什么身份说 → 决定信它到几成）
| modal | 它是什么 | 系统该怎么做 |
|---|---|---|
| fact | 客观可核实的世界状态 | 可当硬事实，能证伪 |
| belief | 主体自己的观点/偏好（无对错） | 不当真值，量"是不是真这么想" |
| hypothesis | 未证实推测 | 不当定论，记依据 |
| reported | 他人转述/他人观点 | 不当"我的事实"，必须记 attribution |
| fiction | 虚构/假设/角色扮演 | 绝不当事实 |

### validity（这条相对现在处于哪一档 → 选"现在"那条）
| validity | 意思 | 例子 |
|---|---|---|
| past（superseded） | 已过时/已成历史 | 以前住北京 |
| current | 现在现行/正在追 | 现在住上海 |
| future（upcoming/pending） | 已安排、还没发生 | 下周去东京 |

---

## 5. 待你拍板的点（定稿前）

1. **type 用 `attribute` 取代 `fact`**（fact 与 state 合并成一类）——已按此写，请确认。
2. **validity 含 future 档**——已按此写，请确认。
3. **modal 不给 preference 单列**：偏好由 `type=preference` 表达、其"无对错"由 `modal=belief` 涵盖，避免 type/modal 两处都出 preference。
   - 若你更想要 modal 里单列 `preference_own`，说一声即可改。
4. type 里 **relation 保留为独立一类**——已按此写（也可并入 attribute）。

> 未决大方向仍在 SESSION / ROADMAP，本文只锁 Memory Unit 数据层。
