# docs 导航（仓库地图 · v2）

> 给**新 agent / 换机后的你**的第一站。GitHub 私有仓库：`https://github.com/Cloudtrace0/TransformerMemorySystem`（分支 `main`）。
> 项目本体在仓库根：`README / PLAN / ROADMAP / EXPERIMENT_LOG`。

---

## 📁 目录结构与规约（新文件照此归位，别平铺到根）

| 目录 | 放什么 | 例 |
|---|---|---|
| `handoff/` | 交接 + 历史记忆 | `HANDOFF.md`、`SESSION_….md` |
| `sessions/` | 会话/聊天记录 | `session_YYYY-MM-DD_主题.md`、`conversation_*` |
| `spec/` | 架构定稿/讨论/方案 | `memory_unit_spec.md`、`MEMORY_UNIT_DISCUSSION.md`、`plan_*.md` |
| `env/` | 环境重建/网络坑 | `SETUP_env_rebuild.md` |
| `experiment_reports/` | **实验报告（会增长）** | `experiment_report_001.md`、未来 `002…` |

> **命名规约**：会话记录 `session_<日期>_<主题>.md`；实验报告 `experiment_report_<编号>.md`；架构方案 `plan_<主题>.md`。引用跨目录文件时写 `docs/<目录>/<文件>`。

---

## ⭐ 快速入口（新 agent 先看）

| 想看什么 | 文件 |
|---|---|
| 交接（状态/待办/铁律） | `handoff/HANDOFF.md` |
| 前任完整记忆 | `handoff/SESSION_2026-09-05_CognitiveMemoryArchitecture.md` |
| 换机/试验机重建 | `env/SETUP_env_rebuild.md` |
| 本期会话（Memory Unit + Y） | `sessions/session_2026-09-05_MU_and_Y.md` |

---

## 按目录速查

### handoff/
- `HANDOFF.md` — 交接（给新 agent）
- `SESSION_2026-09-05_CognitiveMemoryArchitecture.md` — 前任讨论/决策/批判/待办

### sessions/
- `session_2026-09-05_MU_and_Y.md` — 本期：Memory Unit + Y/Qwen + 环境
- `conversation_readable_2026-09-05.md`、`CONVERSATION_…正文记录.md`、`conversation_raw_….jsonl` — 前任会话（可读/正文/逐字）

### spec/
- `memory_unit_spec.md` — Memory Unit 定稿草案(v0.1)
- `MEMORY_UNIT_DISCUSSION.md` — Memory Unit 讨论记录
- `plan_L0_local_llm.md` — L0 本地小模型方案

### env/
- `SETUP_env_rebuild.md` — 环境重建 + 网络坑 + Qwen 下载法

### experiment_reports/
- `experiment_report_001.md` — 受控寻址机制成果（论文骨架第 1 章粗稿）

---

## 换机 / 试验机三步（详见 env/SETUP_env_rebuild.md）

1. 取回：`git clone https://github.com/Cloudtrace0/TransformerMemorySystem`（私有，需登录），或物理拷贝。
2. 装 Python3.11 + uv + git → 项目根 `uv sync`（走清华源）。
3. 新 agent 读 `docs/README.md` → `docs/handoff/HANDOFF.md` 接手。

> ⚠️ 模型不入 git：bge 首次自动下；Qwen 原版权重(3GB)用 curl 直连 hf-mirror + 循环续传（见 env/SETUP）。
