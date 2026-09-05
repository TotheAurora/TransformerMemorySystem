# 环境与依赖重建清单（换电脑 / 换 agent / 恢复用）

> 用途：项目"流动"。本清单让**新电脑 + 新 agent** 都能快速续跑。
> 记录日：2026-09-05。仓库已托管 GitHub（**私有**）：`https://github.com/Cloudtrace0/TransformerMemorySystem`

---

## 0. 先说清"项目根"（重要，别走错目录）

本文件写于旧机、路径曾写死为 `C:\TransformerMemorySystem`，已过时。
**项目根 = 你把仓库放到的那个目录，随你迁移。** 下面所有命令里的 `REPO_ROOT`，一律替换成你实际放项目的位置。
> 当前本机（2026-09-05）：项目在 `D:\Project\TransformerMemorySystem\Workplace\TransformerMemorySystem`。

取回项目有**两种方式**（任选其一，效果都含 git 历史）：

- **方式 1 · 物理搬目录（已在同机流动）**：拷整个仓库目录（含 `.git/`）到新机任意位置即可，git 历史随目录保留。
- **方式 2 · git clone（推荐给"全新电脑"）**：
  ```
  gh auth login                       # 若 gh 未登录
  git clone https://github.com/Cloudtrace0/TransformerMemorySystem.git REPO_ROOT
  cd REPO_ROOT
  ```
  私有仓库需登录态；克隆下来即含全部历史与分支。

> `.venv/` 和 `models/` 不入库（被 .gitignore 忽略），克隆后**没有**，按第 5 节重建即可。

---

## 1. 需要预装的三个工具（新机先装）
- **Python 3.11**（本机用 `3.11.9`）
- **uv**（依赖与虚拟环境管理器，替代 pip/venv）
- **git**（+ 可选 `gh` CLI，用于 git clone / 以后推拉私有仓库）

---

## 2. 项目结构速览（都在仓库内，克隆即有）
```
REPO_ROOT/
├─ pyproject.toml / uv.toml / uv.lock   # 依赖锁定 + 清华镜像源（已入库）
├─ src/tms/                             # 源码包（当前多为空壳/占位）
├─ experiments/001_addressing/          # 全部实验脚本（实际逻辑所在）
├─ data/                                # 语料(synthetic) + 结果(eval)（论文素材，勿删）
├─ models/                              # 本地模型权重 —— 不入库，需重下
├─ scripts/                             # download_qwen_gguf.py 等
└─ docs/                                # 交接/清单/报告（见第 6 节）
```

---

## 3. Python 依赖
`numpy, networkx, fastembed, scikit-learn`（版本由 `uv.lock` 精确锁定）。
> `llama-cpp-python` **未装成功**（编译缺编译器、免编译源被墙）——Y 运行器待办，计划改 Ollama 或 transformers。

---

## 4. uv 源配置（已在 uv.toml，随仓库走，新机免设）
- 默认走**清华镜像**（官方 pypi.org 在国内常超时）：`https://pypi.tuna.tsinghua.edu.cn/simple`
- 另定义 `llamacpp_cpu` 索引——当前因 GitHub 被墙不可用（Y 待办）。

---

## 5. 下载过的模型（权重不入库，新机需重下）
| 模型 | 用途 | 大小 | 重下方式 |
|---|---|---|---|
| `BAAI/bge-small-zh-v1.5` | 中文 embedding（寻址实验） | ~90MB | 代码首次运行，fastembed 自动下载 |
| `Qwen2.5-1.5B-Instruct` GGUF q4_k_m | 本地概念归纳（Y，运行器未成） | 1.04GB | 跑 `scripts/download_qwen_gguf.py` |

> HuggingFace 下载需先设镜像 + 禁 xet（见第 5.1 节网络坑）。

### 5.1 网络坑与解法（本机踩过，新机照设）
1. **pypi 官方源超时** → uv 走清华镜像（uv.toml 已配，自动）。
2. **HuggingFace xet 协议报 401** → 设环境变量 `HF_HUB_DISABLE_XET=1` + `HF_ENDPOINT=https://hf-mirror.com`。
3. **llama-cpp-python 在 Windows 需编译器** → 本机没有 → **勿用源码装**；改走 Ollama / transformers。
4. 下模型时禁符号链接警告：`HF_HUB_DISABLE_SYMLINKS_WARNING=1`。

---

## 6. 交给"新 agent"快速接手的钥匙文件（都在 docs/，已随仓库走）
| 文件 | 作用 |
|---|---|
| **`docs/HANDOFF.md`** | ⭐ 给新 agent 的交接：角色铁律 / 30秒状态 / 立即待办 / 硬知识 / 未决点 / 先读哪些 |
| `docs/SESSION_2026-09-05_….md` | 你最主要的前任记忆：全部讨论/决策/实验/待办 |
| `docs/experiment_report_001.md` | 受控机制成果（论文骨架第 1 章粗稿） |
| `docs/conversation_readable_2026-09-05.md` | 从零搭建的完整对话脉络 |
| `ROADMAP.md` / `PLAN.md` / `EXPERIMENT_LOG.md` | 路线 / 细则 / 逐次运行记录 |

> 换 agent 时给新 agent 一句话即可："读 `docs/HANDOFF.md` 和 `docs/SESSION_….md`，这是『Transformer 认知记忆架构』项目交接文档，读完复述我从哪开始。"

---

## 7. 重建步骤（新机照做）
```powershell
# ① 取回项目：git clone（见第 0 节）或物理拷贝目录到 REPO_ROOT

# ② 建虚拟环境并装依赖（自动读 uv.toml 清华镜像；首次需联网）
cd REPO_ROOT
uv sync

# ③ 冒烟：验证中文 embedding 能跑（首次自动下 bge-small-zh）
uv run python experiments/001_addressing/smoke_embedding.py

# ④ 确认 git 干净（data/ src/ docs/ 均已提交）
git status          # 应为 clean
git log --oneline   # 能看到完整历史
```
> 若需 Y 模型：跑 `uv run python scripts/download_qwen_gguf.py`（1.04GB）。

---

## 8. 验机 / 可复现常用命令
```powershell
uv run python experiments/001_addressing/generate_corpus.py        # 造基础语料
uv run python experiments/001_addressing/run_eval_generic.py data/synthetic/corpus_personal.json   # 寻址对比
uv run python experiments/001_addressing/scale_generate.py         # 大规模语料
uv run python experiments/001_addressing/l0_rule.py                # L0 规则抽取基线
uv run python experiments/001_addressing/concept_cluster.py        # 概念聚类验证
uv run python experiments/001_addressing/scale_study.py            # 规模研究
```

## 9. 换机后建议顺序
1. 跑第 7 节 ③④ 确认环境恢复成功；
2. 把 `docs/HANDOFF.md` 交给新 agent 读，从"HANDOFF 第 3 节待办 1（Y 运行器）"或你指定点继续；
3. 之后每次实验运行，按纪律自动落盘 `data/eval/` + 记 `EXPERIMENT_LOG.md` + `git push`（远程已是私有仓库）。
