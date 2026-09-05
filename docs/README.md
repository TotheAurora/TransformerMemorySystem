# docs 导航（仓库地图）

> 给**新 agent / 换机后的你**的第一站。GitHub 私有仓库：`https://github.com/Cloudtrace0/TransformerMemorySystem`（分支 `main`）。
> 项目本体在仓库根：`README / PLAN / ROADMAP / EXPERIMENT_LOG`。

---

## 快速入口（新 agent 先看）

| 想看什么 | 文件 | 优先级 |
|---|---|---|
| 交接（给新 agent：状态/待办/铁律） | [`HANDOFF.md`](HANDOFF.md) | ⭐ 第一 |
| 换机/试验机重建清单 | [`SETUP_env_rebuild.md`](SETUP_env_rebuild.md) | ⭐ |
| 前任完整记忆（讨论/决策/批判） | [`SESSION_2026-09-05_CognitiveMemoryArchitecture.md`](SESSION_2026-09-05_CognitiveMemoryArchitecture.md) | ⭐ |

---

## 按目录

### docs/ 根（架构定稿 / 研究 / 环境）
| 文件 | 用途 |
|---|---|
| `memory_unit_spec.md` | Memory Unit 定稿草案（v0.1） |
| `MEMORY_UNIT_DISCUSSION.md` | Memory Unit 讨论记录（本会话整理） |
| `experiment_report_001.md` | 受控寻址机制成果（论文骨架第 1 章粗稿） |
| `plan_L0_local_llm.md` | L0 本地小模型方案（通俗版） |
| `GIT_LOG.md` | 提交历史速查 |
| `sessions/` | 会话/聊天记录（见下） |

### docs/sessions/（会话记录）
| 文件 | 内容 |
|---|---|
| `session_2026-09-05_MU_and_Y.md` | **本期会话整理**：Memory Unit 讨论 + Y/Qwen + 环境搭建 |
| `conversation_readable_2026-09-05.md` | 前任会话可读版（从零搭实验） |
| `CONVERSATION_2026-09-05_正文记录.md` | 前任会话正文整理 |
| `conversation_raw_2026-09-05.jsonl` | 前任会话逐字原始(jsonl) |

---

## 换机 / 试验机 三步（详细见 SETUP_env_rebuild.md）

1. 取回：`git clone https://github.com/Cloudtrace0/TransformerMemorySystem`（私有，需登录），或物理拷贝目录。
2. 装 Python3.11 + uv + git → 项目根 `uv sync`（自动走清华源）。
3. 让新 agent 读 **`HANDOFF.md`** → 再按需 `SETUP_env_rebuild.md`。

> ⚠️ 模型不入 git：bge 首次运行自动下；Qwen 原版权重(3GB)用 curl 直连 hf-mirror + 循环续传（见 SETUP 网络坑）。
