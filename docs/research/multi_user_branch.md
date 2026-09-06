# 研究分支 · 多用户 / 分支语义

> 状态：**吸收**（owner/source 已并入 memory unit spec；本分支记扩展语义）
> 来源：2026-09-06 对话——source 该不该独立为字段。

## 一句话本质
多用户 / 分支（branch）下，三张"谁"的牌会**真分离**，需各自成轴：
| 牌 | 管什么 | 锚 |
|---|---|---|
| `owner` | 记忆存谁的库 / 属于哪个用户或分支 | 跟"库"走 |
| `subject` | 内容在讲谁（寻址主锚） | 跟"内容"走 |
| `source` | 话谁说的 / 从哪来 | 跟"原话来源"走（不跟库走）|

## 已并入 spec 的部分
- `source` = **可空小参数**（放 C 本体块）：默认空 = 自述（来源=主体）；只在转述（modal=reported）或跨库/分支派生时填。
- 单用户自述时 source 省略 = 零开销。

## 分支本体的待研
- 库/分支间**引用、合并、派生**时：一条 A 的记忆 fork 到 B 的库，owner 变 B，但 source 仍跟原始陈述走——怎么合并去重、谁当 current、可信度如何（"亲历 vs 转述"分不清会错判）。
- 多用户共享 concept 结构时，各自记忆来源不同，同一断言的来源权重。

## 关联
`spec/memory_unit_spec.md`（owner/source/subject 字段）· `research/param_dynamics.md`（来源可信度→confidence 初始）。
