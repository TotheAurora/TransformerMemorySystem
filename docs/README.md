# docs 导航 + 命名规约（v4）

> 给**新 agent / 换机后的你**。仓库根 `README.md` 讲项目与接续；**本文件 = docs 地图 + 全局命名规约**。
> GitHub 私有仓库（分支 `main`）：`https://github.com/Cloudtrace0/TransformerMemorySystem`

---

## 🧭 接班顺序（从仓库根一路读）

1. 仓库根 `README.md`（项目/状态/接续清单）
2. **本文**（docs 地图 + 命名规约）
3. `handoff/HANDOFF.md` → `handoff/SESSION_….md`
4. `sessions/README.md`（存储/导出机制 + 索引）→ `sessions/<日期>_…/` 各天文件夹（按 日期 **倒序**，读最新）
5. `spec/` → 仓库根 `ROADMAP/PLAN/EXPERIMENT_LOG`
6. `env/SETUP_env_rebuild.md`

---

## 📁 目录结构 + 命名规约（全局，新建文件照此）

### 通用规约
- 目录名：小写、语义化。`docs/` 下按类别分：
  | 目录 | 放什么 | 目录内文件前缀 |
  |---|---|---|
  | `handoff/` | 交接 + 历史记忆 | `HANDOFF`、`SESSION_…` |
  | `sessions/` | 会话记录（三件套） | `session_<日期>-<序号>_<主题>` |
  | `spec/` | 架构定稿 / 讨论 / 方案 | `memory_unit_spec`、`plan_<主题>` 等 |
  | `env/` | 环境重建 / 网络坑 | `SETUP_…` |
  | `experiment_reports/` | 实验报告 | `experiment_report_<编号>` |
  | `research/` | 研究分支种子（未拍板架构想法） | `<分支名>` |
  | `discussions/` | 开放讨论点/矛盾点归档（未闭环问题） | `<主题>` |

- 文件名：小写 + `snake_case`（会话/短主题用短横/下划线均可）；跨目录引用写 `docs/<目录>/<文件>`。

### ① 会话命名（关键）——带当天序号
**为何带序号**：同一天可能多台机子各跑一个会话，光靠日期会撞名。
```
基名 = session_<YYYY-MM-DD>-<NN>_<短主题>
NN   = 当天第几场（从 1 开始；01、02… 或 1、2 均可，排序建议补零到 2 位）
```
例：`session_2026-09-05-1_lab_build`、`session_2026-09-05-2_memoryunit_y`

**取号规则（避免多机冲突）**：新建会话前，先 `git fetch` 看远程当天**已存在的最大 NN**，新会话取 **max+1**；不确定就先 pull 再写。

**存放（每天一文件夹）**：同一天所有会话三件套并排放进 `sessions/<YYYY-MM-DD>_<当日几词摘要>/`（如 `2026-09-06_MemoryUnit定稿与换机L0`）；文件名保留完整基名，靠 `-<NN>` 区分场次。

**三件套**（同基名，放同一天文件夹）：
```
<基名>_正文记录.md   # agent 整理：user/assistant 实质往来 + 决策（快读）
<基名>_readable.md   # 从 raw.jsonl 抽的可读全文
<基名>_raw.jsonl     # 宿主逐字（仅 Cherry 能导出）
```
> 📌 完整导出/存储流程（取号 → 宿主 raw → 脚本 readable → 写正文 → 更新索引 → 提交）见 **`sessions/README.md`**。

### ② 实验报告
`experiment_report_<编号>.md`（001 起补零 3 位）→ `experiment_reports/`。编号取已有最大 +1。

### ③ 架构 / 方案 / 交接 / 环境
- spec：`memory_unit_spec.md`、`plan_<主题>.md`、`<主题>_DISCUSSION.md`
- handoff：`HANDOFF.md`（常驻，唯一，随时更新）
- env：`SETUP_env_rebuild.md`（常驻，唯一）

---

## 各目录速查

### handoff/
- `HANDOFF.md` — 交接（立即待办 / 硬知识 / 未决点）——**每次会话后更新**
- `SESSION_2026-09-05_CognitiveMemoryArchitecture.md` — 前任完整记忆

### sessions/（每天一文件夹；按 日期 倒序，读最新）
> 存储/导出机制与完整索引见 `sessions/README.md`。
- `2026-09-06_MemoryUnit定稿与换机L0/`
  - `session_2026-09-06-2_env_l0_*` — **最新**：换机环境重建 + L0-A2/A3（三件套齐）
  - `session_2026-09-06-1_memoryunit_spec_*` — Memory Unit spec 拍点收敛 v1.0 + 涌现/研究分支（三件套齐）
- `2026-09-05_实验搭建MemoryUnit与Y/`
  - `session_2026-09-05-2_memoryunit_y_*` — Memory Unit + Y/Qwen + 环境（三件套齐）
  - `session_2026-09-05-1_lab_build_*` — 从空目录搭实验 M0–M5

### spec/
- `memory_unit_spec.md`（v0.1，含 §5 待拍点）
- `MEMORY_UNIT_DISCUSSION.md` — Memory Unit 讨论记录
- `plan_L0_local_llm.md` — L0 本地小模型方案

### env/
- `SETUP_env_rebuild.md` — 换机/试验机重建 + Qwen 下载 + 网络坑

### research/（研究分支种子，未拍板）
- `README.md` — 分支索引 + 如何新增
- `emergence.md` / `graph_unit.md` / `epistemic_views.md` / `multi_user_branch.md` / `param_dynamics.md` — 待研架构想法

### discussions/（开放讨论点/矛盾点，未闭环）
- `README.md` — 讨论点索引
- `l1_l3_level_definition.md` — L1-L3 level 定位（甲乙模型 + 裁定实验）
- `relation_type_pending.md` — relation 并入 attribute 否（待实验）
- `memory_unit_convergence.md` — Memory Unit 取舍史（B1-B6 + 正交轴纪律）
- `positioning_003.md` — 003 体系定位矛盾（正交 vs 分层）
- （现有 `spec/MEMORY_UNIT_DISCUSSION.md` 不搬动，此处登记+链接）

### experiment_reports/
- `experiment_report_001.md` — 受控寻址机制成果

---

## 换机 / 试验机三步

1. `git clone https://github.com/Cloudtrace0/TransformerMemorySystem`（私有需登录）或物理拷贝。
2. 装 Python3.11 + uv + git → `uv sync`（清华源）。
3. 新 agent 按本页"接班顺序"读 → 从仓库根 README "接续清单" 待办 1 继续。
