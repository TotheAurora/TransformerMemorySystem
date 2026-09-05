# docs 导航（仓库地图 · v3）

> 给**新 agent / 换机后的你**。仓库根 README 讲了项目与接续清单；本文件是 **docs 地图 + 规约**。
> GitHub 私有仓库（分支 `main`）：`https://github.com/Cloudtrace0/TransformerMemorySystem`

---

## ⭐ 接班顺序（从仓库根 README 一路读到这之后）

1. 仓库根 `README.md`（项目/状态/接续清单）
2. **本文**（docs 地图 + 规约）
3. `handoff/HANDOFF.md` → `handoff/SESSION_….md`
4. `sessions/`（按时间倒序）
5. `spec/` → 仓库根 `ROADMAP/PLAN/EXPERIMENT_LOG`
6. `env/SETUP_env_rebuild.md`

---

## 📁 目录结构（新文件照规约归位）

| 目录 | 放什么 | 当前文件 |
|---|---|---|
| `handoff/` | 交接 + 历史记忆 | `HANDOFF.md`、`SESSION_2026-09-05_CognitiveMemoryArchitecture.md` |
| `sessions/` | 会话记录（三件套） | `session_2026-09-05_lab_build_*`、`session_2026-09-05_memoryunit_y_正文记录.md` |
| `spec/` | 架构定稿 / 讨论 / 方案 | `memory_unit_spec.md`、`MEMORY_UNIT_DISCUSSION.md`、`plan_L0_local_llm.md` |
| `env/` | 环境重建 / 网络坑 | `SETUP_env_rebuild.md` |
| `experiment_reports/` | 实验报告（会增长） | `experiment_report_001.md` |

---

## 📜 规约（重要）

**① 会话记录三件套**（每次会话,同一基名）：存 `sessions/`
```
<基名>_正文记录.md    # agent 整理：user/assistant 实质往来 + 决策（快读用）
<基名>_readable.md    # 从 raw.jsonl 抽取的可读对话全文
<基名>_raw.jsonl      # 宿主逐字原始（Cherry "导出"功能产出）
基名 = session_<YYYY-MM-DD>_<短主题>   # 如 session_2026-09-05_lab_build
```
> ⚠️ `_raw.jsonl` 只有宿主(Cherry)能导出逐字，agent 无法自造——导出后生成 `_readable.md`。

**② 实验报告**：`experiment_report_<编号>.md` → `experiment_reports/`。
**③ 架构方案**：`plan_<主题>.md`、`memory_unit_spec.md` 等 → `spec/`。
**④ 跨目录引用**：写 `docs/<目录>/<文件>`。

---

## 各目录速查

### handoff/
- `HANDOFF.md` — 交接（立即待办 / 硬知识 / 未决点）
- `SESSION_….md` — 前任完整讨论/决策/批判

### sessions/（倒序读最新）
- `session_2026-09-05_memoryunit_y_正文记录.md` — **最新**：Memory Unit 讨论 + Y/Qwen + 环境
- `session_2026-09-05_lab_build_正文记录.md` / `_readable.md` / `_raw.jsonl` — 从零搭实验 M0–M5
- `session_2026-09-05_memoryunit_y_正文记录.md` / `_readable.md` / `_raw.jsonl` — Memory Unit + Y/Qwen（**三件套已齐**）

### spec/
- `memory_unit_spec.md` — Memory Unit 定稿草案(v0.1, 含 §5 待拍点)
- `MEMORY_UNIT_DISCUSSION.md` — Memory Unit 讨论记录
- `plan_L0_local_llm.md` — L0 本地小模型方案（通俗版）

### env/
- `SETUP_env_rebuild.md` — 换机/试验机重建 + Qwen 下载法 + 网络坑

### experiment_reports/
- `experiment_report_001.md` — 受控寻址机制成果（论文骨架第 1 章粗稿）

---

## 换机 / 试验机 三步

1. `git clone https://github.com/Cloudtrace0/TransformerMemorySystem`（私有需登录）或物理拷贝。
2. 装 Python3.11 + uv + git → `uv sync`（清华源）。
3. 新 agent 按本页"接班顺序"读 → 从仓库根 README 的"接续清单"待办 1 继续。
