# 讨论点 · relation 是否并入 attribute

> 状态：**挂起（留实验裁定）**——v1.0 暂保留独立 type，并入与否不拍死
> 关联：`discussions/l1_l3_level_definition.md`（同类"挂起待实验"）· `research/graph_unit.md`（根治方案=v2：unit=概念边）

## 一句话本质
`relation`（实体A—关系—实体B）与 `attribute`（主体—属性—值）**结构上都 SPO 三元组**，差别仅在第三元是"实体引用"还是"标量值"。要不要为"第三元是实体"单开一个 type？

## 用户的最终态度（保留意见）
> "对于 relation 的 memory，到时候跑实验判断。"——不现在并入，也不当作永久分立，留实验裁定。

## 纠结点（曾被岔开的真问题）
relation 别扭的根不是 type 多寡，是 **"主体(subject)"定义不清**：单值 subject 塞不下 A/B 两端。
- 临时解：`subject`=寻址主锚(单值，常=叙述者)，多端点写进 content 三元组。
- 根治解：unit=概念图边（图边无单值主体）→ `research/graph_unit.md`（v2 候选）。

## 裁定实验方向（待设计）
观察 relation 类内容在寻址/结构化里，是否真的需要与 attribute 分开处理；若 `content 三元组 + 主锚 subject` 已够用且清晰，则并入 attribute（type=4）合理；若发现 relation 有独立的价值（如连图/双向语义必须显式标记），则保留（type=5）。

*登记：研究协同官，2026-09-06。*
