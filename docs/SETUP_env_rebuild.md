# 环境与依赖重建清单（换电脑 / 恢复用）

> 用途：项目"流动"，把本机装过的东西记录在案，新电脑照此重建。2026-09-05 记录。

---

## 0. 本机原始配置（已核实）
- 系统：Windows 10 专业版
- CPU：Intel i5-1340P（12核16线程）；内存 15.7GB（可用约 8GB）
- GPU：NVIDIA MX550（2GB 显存，很弱，基本当纯 CPU 用）；无强 GPU
- C 盘剩余：>400GB（充足）

## 1. 需要预装的三个工具（新机先装）
- **Python 3.11**（本机 `3.11.9`）
- **uv**（依赖与虚拟环境管理器，替代 pip/venv）
- **git**

## 2. 项目本体
- 全部在 **`C:\TransformerMemorySystem`**，是一个 git 仓库。
- **搬家方式**：直接复制整个目录到新机同路径（含 `.git/` 即保留全部历史；若想要更稳可先 `git status` 确认工作区干净再拷）。
- 目录内不要复制进新机的（可重建）：`.venv\`、`models\`（见第 5 节重下）、`__pycache__`。
- 建议方式：U 盘/网盘拷目录 → 新机放回 `C:\TransformerMemorySystem` → 跑下面的重建步骤。

## 3. Python 依赖（由 pyproject.toml + uv.lock 管理）
```
numpy, networkx, fastembed, scikit-learn
```
> 注：`llama-cpp-python` **未装成功**（编译缺编译器、免编译源被墙）——见 Y 待办，计划改用 Ollama 或 transformers。

## 4. uv 源配置（本机网络需要，写在 uv.toml）
- **默认走清华镜像**（官方 pypi.org 在本机超时）：`https://pypi.tuna.tsinghua.edu.cn/simple`
- 另定义了 `llamacpp_cpu` 索引（abelten/llama-cpp-python CPU 轮子）——当前 GitHub 被墙不可用。

## 5. 下载过的模型（weight 不入 git，需在新机重下）
| 模型 | 用途 | 位置(旧机) | 大小 | 重下方式 |
|---|---|---|---|---|
| BAAI/bge-small-zh-v1.5 | 中文 embedding（寻址实验） | `models/models--Qdrant--bge-small-zh-v1.5` | ~90MB | 代码首次运行时 fastembed 自动下载 |
| Qwen2.5-1.5B-Instruct GGUF q4_k_m | 本地概念归纳(Y 用，运行器未成) | `models/qwen/qwen2.5-1.5b-instruct-q4_k_m.gguf` | 1.04GB | 见 `scripts/download_qwen_gguf.py` |

> embedding 的下载会走 HuggingFace；见下面"网络坑"配置镜像与禁用 xet。

## 6. 网络坑与解法（重要，本机踩过）
1. **pypi 官方源超时** → uv 用清华镜像（已写 uv.toml，自动）。
2. **HuggingFace 下载 xet 协议报 401** → 设 `HF_HUB_DISABLE_XET=1` + `HF_ENDPOINT=https://hf-mirror.com`。
3. **llama-cpp-python 在 Windows 需编译器** → 本机没有 → 不要用源码装；改走 Ollama/transformers（待办）。
4. 下载模型时禁用符号链接警告：`HF_HUB_DISABLE_SYMLINKS_WARNING=1`。

## 7. 重建步骤（新机照做）
```powershell
# 1) 把整个 C:\TransformerMemorySystem 拷到新机同路径（含 git 历史）

# 2) 建虚拟环境并装依赖（自动读 uv.toml 清华镜像）
cd C:\TransformerMemorySystem
uv sync

# 3) 冒烟：验证 embedding 能跑（首次会自动下载 bge-small-zh）
uv run python experiments/001_addressing/smoke_embedding.py

# 4) 验证 git 干净
git status        # 应为 clean；data/、src/、docs/ 都应已提交
```

## 8. 可复现的常用实验命令（验机用）
```powershell
uv run python experiments/001_addressing/generate_corpus.py        # 造基础语料
uv run python experiments/001_addressing/run_eval_generic.py data/synthetic/corpus_personal.json   # 寻址对比
uv run python experiments/001_addressing/scale_generate.py         # 大规模语料
uv run python experiments/001_addressing/l0_rule.py                # L0 规则抽取基线
uv run python experiments/001_addressing/concept_cluster.py        # 概念聚类验证
uv run python experiments/001_addressing/scale_study.py            # 规模研究
```

## 9. 待办在别处
- Y 本地模型运行器（Ollama 先试）→ 见 `docs/SESSION_...md` 第 5 节。
- 换机后建议先跑一遍"第 7 步 3+4"确认环境恢复成功，再做 Y。
