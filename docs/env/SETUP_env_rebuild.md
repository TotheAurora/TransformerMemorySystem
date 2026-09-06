# 环境与依赖重建清单（换电脑 / 试验机 / 换 agent 恢复用）

> 用途：项目"流动"。本清单让**新电脑 / 试验机 + 新 agent** 快速续跑。记录更新：2026-09-05。
> 仓库（**私有**，分支 `main`）：`https://github.com/Cloudtrace0/TransformerMemorySystem`

---

## 0. 项目根 与 取回方式

**项目根 = 你把仓库放到的目录。** 下面 `REPO_ROOT` 一律替换为实际位置。
> 本机（2026-09-05）：`D:\Project\TransformerMemorySystem\Workplace\TransformerMemorySystem`

**当前试验机配置（实测）**：Intel i3-4130（2 核 4 线程）/ 内存 8GB（可用约 3.4GB）/ GT 1030（当纯 CPU）。**比旧机(i5-1340P/15.7GB)弱**，跑 1.5B 慢、内存紧。

取回两种方式（任选，均含 git 历史）：
- **物理拷贝**整个仓库目录（含 `.git/`）到新机；
- **git clone**（全新电脑推荐）：
  ```
  gh auth login
  git clone https://github.com/Cloudtrace0/TransformerMemorySystem.git REPO_ROOT
  cd REPO_ROOT
  ```
> `.venv/` 与 `models/` 不入库（.gitignore），克隆后没有，按下表重建/重下。

---

## 1. 预装工具
- **Python 3.11**、**uv**、**git**（可选 gh，用于 clone/push 私有仓库）。

## 2. 结构速览
```
REPO_ROOT/
├─ pyproject.toml / uv.toml / uv.lock   # 依赖锁定 + 清华源
├─ src/tms/                             # 源码包（多为占位；EMO 待实现）
├─ experiments/001_addressing/          # 实验脚本（实际逻辑所在）
├─ data/                                # 语料 + 结果（论文素材）
├─ models/                              # 本地模型（不入库，需重下）
├─ scripts/                             # 下载脚本等
└─ docs/                                # 交接/清单/记录（见 §6）
```

## 3. Python 依赖（uv.lock 锁定）
`numpy, networkx, fastembed, scikit-learn` + **`torch(cpu)`、`transformers`**（供 Y 跑本地小模型）。
> 旧记的 `llama-cpp-python` **已弃用**（缺编译器、免编译源被墙）；uv.toml 里该索引已移除。

## 4. uv 源
- 默认**清华镜像** `https://pypi.tuna.tsinghua.edu.cn/simple`（uv.toml 已配，新机免设）。

## 5. 模型（不入库，需重下）
| 模型 | 用途 | 大小 | 重下方式 |
|---|---|---|---|
| `BAAI/bge-small-zh-v1.5` | 中文 embedding | ~90MB | 代码首次运行自动下 |
| `Qwen2.5-1.5B-Instruct`(原版) | Y 概念归纳 | **3.09GB** | 见下方 curl 直连法 |

### 5.1 Qwen 主权重下载（curl 直连 + 循环续传——稳定法）
> Python(requests) 会走 Windows 系统代理导致大文件 SSL 断；**用 curl 绕过代理**。
```bash
cd REPO_ROOT
mkdir -p models/qwen15
BASE="https://hf-mirror.com/Qwen/Qwen2.5-1.5B-Instruct/resolve/main"
# 配置文件
for f in config.json generation_config.json merges.txt tokenizer.json tokenizer_config.json vocab.json; do
  curl -sL --noproxy '*' "$BASE/$f" -o "models/qwen15/$f"; sleep 1
done
# 主权重 model.safetensors（3,087,467,144 字节；循环续传直到达标）
TARGET=3087467144; F="models/qwen15/model.safetensors"
while [ "$(stat -c %s "$F" 2>/dev/null || echo 0)" -lt "$TARGET" ]; do
  curl -sL --noproxy '*' -C - --max-time 280 -o "$F" "$BASE/model.safetensors"
  sleep 2
done
stat -c %s "$F"   # 应 = 3087467144
```

### 5.2 网络坑汇总（本机踩过）
1. **pypi 官方源超时** → uv 走清华（uv.toml）。
2. **HuggingFace xet 报 401** → `HF_HUB_DISABLE_XET=1` + `HF_ENDPOINT=https://hf-mirror.com`。
3. **llama-cpp 需编译器/免编译源被墙** → 弃用，改 transformers。
4. **Python 大文件下载走系统代理 → SSL EOF** → 用 `curl --noproxy '*'` 直连 + `-C -` 循环续传。
5. 下载模型禁符号链接警告：`HF_HUB_DISABLE_SYMLINKS_WARNING=1`。

### 5.2.1 试验机网络新坑（2026-09-06 新机实测，务必先读）
本机（新试验机）实测还有两个**文档没记过的**坑，会让 uv / 模型下载莫名失败：
1. **IPv6 路由黑洞**：python 对双栈主机（hf-mirror/pypi 等）先试 IPv6 → 一直挂到超时，不回落 IPv4（tuna 能通则因解析先给 IPv4，误以为网络通）。症状：`ConnectTimeout: handshake timed out`。
   - **修**：在 venv 的 `site-packages/sitecustomize.py` 里过滤 `socket.getaddrinfo` 只留 IPv4（已配好，见下方）。
2. **Windows 注册表系统代理 127.0.0.1:7890**：尽管 `ProxyEnable=0`，httpx/urllib 仍从注册表 `ProxyServer` 读到它并对 python 做不稳定 TLS（症状 `SSL: UNEXPECTED_EOF_WHILE_READING`）。在进程里清环境变量无效。
   - **修**：同一 sitecustomize 里把 `urllib.request.getproxies` 打成返回 `{}`（httpx 在 import 时才 `from urllib.request import getproxies`，早打好补丁即对 httpx 生效）。
   - **绕开注册表后走 IPv4 直连 hf-mirror 即可下载**（裸 socket IPv4 TLS 实测通；urllib 无代理能收到服务器应答）。
3. 换机重建后如遇上述症状：**确认 venv 里存在 `.venv/Lib/site-packages/sitecustomize.py`**（不入 git，uv 重建 venv 会丢）。重建方法：`copy scripts\sitecustomize_net_fix.py .venv\Lib\site-packages\sitecustomize.py`。模型下载命令与 §5 相同，但可去掉 curl 改用 huggingface_hub 自动下（bge 已验证自动下成功）。

---

## 6. 交给"新 agent / 换机"的钥匙文件（docs/）
| 文件 | 作用 |
|---|---|
| **`docs/README.md`** | ⭐ docs 地图（导航 + 换机入口），先看这里 |
| `docs/handoff/HANDOFF.md` | ⭐ 交接：角色铁律/状态/待办/硬知识 |
| `docs/handoff/SESSION_….md` | 前任完整记忆 |
| `docs/sessions/` | 会话/聊天记录（含本期 `session_2026-09-05-2_memoryunit_y_正文记录.md`） |
| `docs/spec/memory_unit_spec.md` | Memory Unit 定稿草案(v0.1) |
| `ROADMAP.md / PLAN.md / EXPERIMENT_LOG.md`（仓库根） | 路线/细则/运行记录 |

## 7. 重建步骤（新机照做）
```bash
git clone https://github.com/Cloudtrace0/TransformerMemorySystem.git REPO_ROOT  # 或拷目录
cd REPO_ROOT
uv sync                                          # 清华源，装依赖
uv run python experiments/001_addressing/smoke_embedding.py   # 冒烟(自动下 bge)
git status && git log --oneline                   # 确认干净/历史在
```
> 需 Y：按 §5.1 下 Qwen(3GB)。

## 8. 验机 / 常用命令
```bash
uv run python experiments/001_addressing/run_eval_generic.py data/synthetic/corpus_personal.json
uv run python experiments/001_addressing/l0_rule.py          # L0 规则基线
uv run python experiments/001_addressing/l0_qwen_smoke.py    # Y 概念归纳冒烟(Qwen)
uv run python experiments/001_addressing/concept_cluster.py  # 概念聚类
uv run python experiments/001_addressing/scale_study.py      # 规模研究
```

## 9. 换机后建议顺序
1. §7 冒烟通过 → 环境 OK。
2. 读 `docs/README.md` → 让新 agent 读 `docs/handoff/HANDOFF.md` 接手。
3. 每次实验落盘 `data/eval/` + 记 `EXPERIMENT_LOG.md` + `git push`。
