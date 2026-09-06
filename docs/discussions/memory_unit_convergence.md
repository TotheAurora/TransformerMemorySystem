# 讨论点 · Memory Unit 取舍史 / 正交轴纪律

> 状态：**部分收敛**（4 拍点中已拍 B1-B3；唯一剩项 relation 见 `relation_type_pending.md`）
> 主稿（完整历史讨论）：`spec/MEMORY_UNIT_DISCUSSION.md`

## 一句话本质
Memory Unit `m=(C,R,T,S,E)` 的字段取舍与正交轴纪律——哪根轴可拆、哪根不可塌，已收敛到哪、还剩什么。

## 正交轴铁律（不可互相取代）
**Level ≠ Time ≠ Abstraction ≠ Importance ≠ Modal ≠ Validity ≠ 主体维度**。任何两根塌成一根，都丢"自由错开表达"的能力（如 type 内容 × modal 身份 = 25 格平面，塌成线丢非对角线组合）。

## 已收敛的拍点（B 序列）
| | 点 | 结论 |
|---|---|---|
| A1 | 补 id | 本体加全局唯一 id（可引用/回滚/Supersede/evidence 指向基石）|
| A2 | goal 档位 | 并入统一三态 past/current/future，不开 achieved 小灶 |
| A3 | C 骨 / R 肉 | C=语义骨(concept+subject+语义断言)，R=text+embedding，去冗余 structured |
| A4 | type 用 attribute | attribute(fact∪state)/event/preference/goal/relation（relation 见待验）|
| B1 | validity | 留 S，机制独立（由证据写入翻面，非巩固渐变）|
| B2 | source | 独立**可空小参数**(放 C)，默认空=自述；转述/多用户/分支时填 |
| B3 | modal | 不单列 preference（偏好=type=preference + 无对错=modal=belief）|
| B6 | 写模式 | append + supersede（旧翻面不删，可演化+可审计）|
| B5 | level 归属 | 挂起，见 `l1_l3_level_definition.md` |

## subject 厘清（B4 被岔开的真根）
- `subject`(unit 级) = **寻址主锚**，单值，常=叙述者我；完整断言与多实体写进 content 三元组。
- 三轴分离：`owner`(存谁的库)/`subject`(内容讲谁)/`source`(话谁说的)。

## 待研（不属本收敛史，见研究分支）
relation 根治 → `research/graph_unit.md`；认识论深化 → `research/epistemic_views.md`。

*登记：研究协同官，2026-09-06。*
