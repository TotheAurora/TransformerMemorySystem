# 环境与依赖重建清单（换电脑 / 试验机 / 换 agent 恢复用）

> 用途：项目"流动"。本清单让**新电脑 / 试验机 + 新 agent** 快速续跑。
> 记录更新：**2026-09-10**（§5.1 下载法更正 / §5.2.1 补验证法 / §8 补命令）；
> **同日再更新**：§0 改为「固定机 / 试验机」**角色**分工（原「工作机/弱机」按性能的记法作废）、§1 Python 版本改实测、§5.2.1 标注适用机器。
> 仓库（**私有**，分支 `main`）：`https://github.com/TotheAurora/TransformerMemorySystem`
> **2026-11-05 账号更名**：GitHub 用户名 `Cloudtrace0` → `TotheAurora`（账号 id 不变，仍是 `129498384`）。下文**命令与地址**已换成新名；但 §6 里 2026-09-19 的**验证记录回显**（`Hi Cloudtrace0/...`、`added_by=Cloudtrace0`）是当时实况，按原样保留。

---

## 0. 项目根 与 两台机器的角色

**项目根 = 你把仓库放到的目录。** 下面 `REPO_ROOT` 一律替换为实际位置。

| 机器 | 实际路径（2026-09-10 实测） |
|---|---|
| **固定机** | `D:\Project\TransformerMemorySystem\Workplace\TransformerMemorySystem` |
| **试验机** | 每次 `git clone` 到任意目录，**用完即弃** |

### 0.1 角色分工（🔴 2026-09-10 用户确认，**优先于旧的"强弱机"记法**）

| | **固定机** | **试验机** |
|---|---|---|
| CPU / 内存 | Intel **i3-4130**（2 核 4 线程）/ **8GB**（7.9GB）| Intel **i5-1340P**（12 核 16 线程）/ **16GB** |
| 显卡 | 无独显（纯 CPU）| MX550 2GB，**不用**（torch 是 CPU 版）|
| **身份** | **数据之家**：`data/` 论文一手素材**只信这里** | **算力**：用完即走 |
| **代码来源** | 本地仓库（**有 `.git/`**，分支 `main`）| **每次从 GitHub 克隆** |
| **干什么** | 分析 / 写文档 / 写代码 / 轻量任务 / 全部编辑工作 | 跑 Qwen 与全部重实验（单句 ~9s、段落 ~23–28s）|
| **不干什么** | ❌ 不跑 1.5B 实验（**~52s/句**、内存紧）| ❌ 不当数据存放处（随时会被清掉）|

> ⚠️ **旧称已作废**：旧文档的「工作机」= 本表的**试验机(i5)**；旧「试验机/弱机」= 本表的**固定机(i3)**。**两个词正好反了**，读旧记录时务必换算。

> 🔴 **硬约束：GitHub 是两台机器之间唯一的传输通道。**
> - 固定机不 `push` → 试验机克隆到的永远是**旧版本**（若不 push 就直接克隆，只能拿到 09-06 的代码）。
> - 试验机不 `push` / 不用 U 盘回传 → 实验产出**回来就没了**。
> - 所以「每次实验落盘 `data/eval/` + 记 `EXPERIMENT_LOG.md` + `git push`」**不是备份习惯，是管线的一部分**。
> - **回传优先级：能 push 就 push；网络不通时用 U 盘拷回**（拷回流程见 `MIGRATION_CHECKLIST.md` §3.5）。

取回方式：
- **试验机（推荐）**：`git clone`（见 §7）——克隆后**没有 `models/` 与 `.venv/`**（.gitignore 排除），需按下表重建/重下。
- **固定机**：本地已有仓库，**不要重新 clone**（会另建一份，容易分叉）。
- 物理拷贝整个仓库目录（含 `.git/`）也可行，但仅建议用于**固定机之间的搬迁**。

### 0.2 🔴 机器命名规约（2026-09-10 制定，**所有新记录一律遵守**）

**① 只允许两个角色名：**

| 角色名 | 定义 | 当前机器 |
|---|---|---|
| **固定机** | **数据之家**：持有权威 `data/`；做分析 / 文档 / 代码；**不跑 Qwen** | i3-4130 / 8GB |
| **试验机** | **算力**：从 GitHub `clone`，跑重实验，**用完即弃** | i5-1340P / 16GB |

**② 四条规则**

1. **角色名 + 硬件代号，两个都写**：`固定机(i3-4130)`、`试验机(i5-1340P)`。
   - 首次出现**必须写全**；同一文档内后续可简写为 `固定机` / `试验机`。
   - **理由**：角色稳定、硬件会换。只写角色，日后换机就对不上；只写硬件，看不出职责。
2. **以下旧称一律作废，不得再用**：~~工作机~~、~~弱机~~、~~强机~~、~~新机/旧机~~（指代机器时）。
   - ⚠️ **最危险的坑**：旧文档的「试验机」**指的是 i3**，与现行「试验机(i5)」**正好相反**。读 09-10 之前的记录务必换算。
3. **换机器时**：只更新 §0.1 / §0.2 的"当前机器"列，并追加一条**变更记录**（日期 / 旧机 → 新机 / 原因），**角色名不动**。
4. **历史文档不回改正文**（保留原貌＝保留可信度），但**必须加一行术语换算**，格式：
   > `> ⚠️ 机器术语：本文写于 <YYYY-MM-DD>。文中「工作机/新机 i5」＝现行「试验机(i5-1340P)」；「弱机/旧机 i3」＝现行「固定机(i3-4130)」。`

**③ 新记录表头模板**（实验报告 / 会话记录 / `EXPERIMENT_LOG.md` 条目）
```
> 日期：YYYY-MM-DD ｜ 机器：试验机(i5-1340P) ｜ 角色：算力 ｜ 推理：CPU
```
> 在**固定机**上做的分析类工作同样要标：`机器：固定机(i3-4130) ｜ 角色：数据/分析`。
> **理由**：实验结论的可信度依赖"哪台机器跑的"——固定机不跑 Qwen，标错了会被误当成实验数据。

**④ 变更记录**（换机 / 改角色时追加，一行一条；README/HANDOFF 不必改，都以本表为准）

| 日期 | 变更 | 原因 |
|---|---|---|
| 2026-09-10 | **首次制定**：确认 固定机 = **i3-4130/8GB**、试验机 = **i5-1340P/16GB** | 用户换机；项目文件夹随人搬迁。旧记录的「工作机 / 弱机」失去指代对象，且旧「试验机」实指 i3，与现行术语冲突 |

---

## 1. 预装工具
- **uv**、**git**（私有仓库 clone/push **必需**；可选 `gh`）。
- **Python：以 `uv sync` 能解出为准，不必钉 3.11。**
  - **实测（2026-09-10，固定机）**：`.venv` = **Python 3.14.6**（`home = D:\Apps\Python`）/ uv **0.12.1**；`torch 2.14.0+cpu` + `transformers 5.16.1` 正常运行。
  - 旧记录（试验机 i5）= Python 3.11.9 / uv 0.11.16。
  - ⚠️ **两机 Python 版本不同但都跑通** → 不要照旧文档在试验机钉死 3.11，以 `uv.lock` 实际解出的版本为准。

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
| `Qwen2.5-1.5B-Instruct`(原版) | Y 概念归纳 | **3.09GB** | ⚠️ **用下方 §5.1 的 PowerShell 脚本** |

> 🗑 **死重提醒（2026-09-10 实测）**：**`models/qwen/` 整个目录 2.10 GB 可删**——llama-cpp 时代残留，已弃用。
> 细目：`qwen2.5-1.5b-instruct-q4_k_m.gguf` **1.12 GB** + `.cache/huggingface/download/*.incomplete` 残档 **0.99 GB**。
> 留着会让 `models/` 从 3.3GB 虚胖到 5.3GB，并让迁移体积算错。

### 5.1 Qwen 主权重下载（✅ 2026-09-10 实测更正为分块法）
> ⚠️ **旧法（下方已删）两条都不可靠，勿再用**：
> ① `huggingface_hub.snapshot_download` / `scripts/download_qwen15.py`——在**试验机 i5**上**会卡死**（`.incomplete` 恒 0 字节、进程 CPU 不动、10s 万分之零增长）。
> ② `curl -C -` 循环续传——实测**第二轮把已下的 2.2GB 截断重来**，越下越少。
> ③ 旧文里的 bash 循环（`stat -c`/`while []`）在 Windows PowerShell 上根本跑不了。

**正确做法**（Range 分块 + 逐块校验字节数 + 追加写入，可反复中断重跑）：
```powershell
cd REPO_ROOT
powershell -ExecutionPolicy Bypass -File scripts\download_qwen15_chunked.ps1
# 可选：-ChunkMB 100  -Retries 4
```
- 已存在文件视为**有效前缀**（顺序写入），从末尾续下——中断后直接重跑即可。
- 脚本内**钉死可用 IP** `160.16.86.14`：`hf-mirror.com` 的 DNS 会混入坏 A 记录（`192.42.93.30` / `192.26.92.30` 实测**不可达**），不钉会随机超时。
- 完成后应精确等于 **3,087,467,144 字节**（脚本自校验）。
- 实测带宽 **8.9 MB/s**（2026-09-10 换网后，试验机 i5），3GB 约 **6 分钟**（换网前仅 0.58 MB/s，曾估 88 分钟）。

### 5.2 网络坑汇总（试验机 i5 踩过）
1. **pypi 官方源超时** → uv 走清华（uv.toml）。
2. **HuggingFace xet 报 401** → `HF_HUB_DISABLE_XET=1` + `HF_ENDPOINT=https://hf-mirror.com`。
3. **llama-cpp 需编译器/免编译源被墙** → 弃用，改 transformers。
4. **Python 大文件下载走系统代理 → SSL EOF** → 用 `curl --noproxy '*'` 直连。⚠️ 但**大文件不要用 `-C -` 续传**（实测会截断重来）——见 §5.1 分块脚本。
5. 下载模型禁符号链接警告：`HF_HUB_DISABLE_SYMLINKS_WARNING=1`。

### 5.2.1 ⚠️ 网络新坑（2026-09-06 **试验机 i5** 实测）——**先看适用性，别默认要修**
> 🔴 **2026-09-10 重要更新（固定机 i3 实测）**：本节两个坑是**试验机 i5 + 当时网络**下的实测结论。
> **在固定机(i3)上当前未复现**：
> - GitHub **直连已通**（`git ls-remote origin main` → exit=0，返回与本地 HEAD 同一 SHA），**不需要代理、不需要 SSH**。
> - venv 内**没有** `sitecustomize.py`，`uv` / `transformers` 也一切正常。
> - → **换机后先跑一次实测（见下方验证命令），别默认需要这个补丁。**
> 下面内容保留作**症状对照表**：真遇到同样症状再照修。

**症状一：IPv6 路由黑洞**
python 对双栈主机（hf-mirror/pypi 等）先试 IPv6 → 一直挂到超时，不回落 IPv4（tuna 能通则因解析先给 IPv4，误以为网络通）。症状：`ConnectTimeout: handshake timed out`。
- **修**：在 venv 的 `site-packages/sitecustomize.py` 里过滤 `socket.getaddrinfo` 只留 IPv4。

**症状二：Windows 注册表系统代理残留**
注册表 `ProxyServer = 127.0.0.1:7890`；尽管 `ProxyEnable=0`，httpx/urllib 仍会读到它并对 python 做不稳定 TLS（症状 `SSL: UNEXPECTED_EOF_WHILE_READING`）。在进程里清环境变量无效。
- **修**：同一 sitecustomize 里把 `urllib.request.getproxies` 打成返回 `{}`（httpx 在 import 时才 `from urllib.request import getproxies`，早打好补丁即对 httpx 生效）。
- **绕开注册表后走 IPv4 直连 hf-mirror 即可下载**。

**补丁安装（⚠️ 只在确认症状后做）**：
```powershell
copy scripts\sitecustomize_net_fix.py .venv\Lib\site-packages\sitecustomize.py
```
> `.venv/Lib/site-packages/sitecustomize.py` **不入 git**，uv 重建 venv 会丢。
> **验证是否生效**：`python -c "import socket,urllib.request; print(socket.getaddrinfo.__name__, urllib.request.getproxies())"` → 应输出 `_ipv4_only_getaddrinfo {}`。
> 修完后：**bge 用 huggingface_hub 自动下没问题**（90MB）；但 **Qwen 3GB 大文件 `snapshot_download` 仍会卡死** → 必须用 §5.1 的分块脚本。

### 5.2.2 🔴 Git push 通道（2026-09-19 **固定机 i3** 实测）——**github.com:443 不通，改用 SSH over 443**

> ⚠️ **本条推翻了 §5.2.1 上方"GitHub 直连已通、不需要 SSH"的 09-10 结论**。该结论只在 09-10 那天的网络状态下成立。

**逐主机实测（`Test-NetConnection -Port 443` + `curl --noproxy '*'`）：**

| 主机 | IP | TCP 443 | 结论 |
|---|---|---|---|
| `github.com` | 20.205.243.166 | ❌ **不通** | ⛔ **HTTPS fetch/push 全部失败** |
| `api.github.com` | 20.205.243.168 | ✅ 通 | REST API 可用（`gh` 正常） |
| `codeload.github.com` | 20.205.243.165 | ✅ 通 | — |
| `ssh.github.com` | — | ✅ 通 | ✅ **push 通道** |
| `github.com:22` | — | ✅ 通 | （备用，未用） |

失败形态两种，交替出现：① `Recv failure: Connection was reset`（TLS 层被重置）；② `Failed to connect to github.com:443 after 21082 ms`（连接超时）。`git push origin main`（HTTPS）**重试 3 次全败**。

**代理不是解法（实测）**：代理 `iKuuuVPNCore`（PID 7972）在 `127.0.0.1:7890`(HTTP) / `7891`(SOCKS) 监听，**国内站通、国外站全断**——
`google.com` / `api.github.com` / `github.com` 走代理一律 `HTTP=000` 且**恒定 5.003s**（= 上游节点失效/未选中）；SOCKS(7891) 则一律 **20s 超时**。
→ **需要用户在代理软件里换一个可用节点**，那是另一条恢复路线（§5.2.1 的"症状一/二"无关）。

**✅ 已实施的解法：SSH over 443 + 仓库级 deploy key**

```powershell
# ① 生成专用密钥（无口令；--% 用于让 PowerShell 不吞掉 -N "" ）
ssh-keygen.exe --% -t ed25519 -f C:\Users\Cloudtrace\.ssh\tms_push_ed25519 -N "" -C TMS-push-fixed -q

# ② 注册为【仓库级 deploy key】——关键：用 repo scope 的 API，而不是 gh ssh-key
gh api -X POST /repos/TotheAurora/TransformerMemorySystem/keys `
  -f title="TMS-固定机-20260919" -f key="<把 .pub 内容整行粘进来>" -F read_only=false

# ③ 认证自检（应回 "Hi TotheAurora/TransformerMemorySystem!"，exit=1 属正常）
ssh -i C:/Users/Cloudtrace/.ssh/tms_push_ed25519 -p 443 -o StrictHostKeyChecking=accept-new -T git@ssh.github.com

# ④ 推送（不改 origin，直接推 SSH URL）
git -c core.sshCommand="C:/WINDOWS/System32/OpenSSH/ssh.exe -i C:/Users/Cloudtrace/.ssh/tms_push_ed25519 -p 443 -o StrictHostKeyChecking=accept-new -o BatchMode=yes" `
    push git@ssh.github.com:TotheAurora/TransformerMemorySystem.git main
```

> 🔴 **`gh ssh-key add` 会失败**：报 `HTTP 404 ... needs the "admin:public_key" scope`（本机 token scope 仅 `gist, read:org, repo, workflow`）。
> ✅ **但 deploy key 走 `/repos/{owner}/{repo}/keys` 只需要 `repo` scope，实测直接成功**（key id `166418996`，`read_only=false`，`added_by=Cloudtrace0`——当时仍是旧名）。**不必去 `gh auth refresh` 申请新 scope。**

**✅ 已落地的复用配置（固定机本仓库局部，不动 `origin`）**：
```
core.sshCommand = C:/WINDOWS/System32/OpenSSH/ssh.exe -i C:/Users/Cloudtrace/.ssh/tms_push_ed25519 -p 443 -o StrictHostKeyChecking=accept-new -o BatchMode=yes
remote ssh-push = git@ssh.github.com:TotheAurora/TransformerMemorySystem.git
```
→ 之后**一句 `git push ssh-push main`** 即可（`origin` 仍是 HTTPS 地址，作为历史记录保留）。

**验证记录（2026-09-19，用户名当时是 `Cloudtrace0`）**：认证 `Hi Cloudtrace0/TransformerMemorySystem!` → push `1ffdedb..10dec27  main -> main`（exit=0）→
`git ls-remote ssh-push refs/heads/main` = 本地 `main` = **`10dec277cb8d56a838d2b2975a4d946172bf1911`**（两侧同 SHA）。

> ⚠️ **`gh api` 能通不代表 git 能通**：`gh` 走 `api.github.com`（通），`git push` 走 `github.com`（不通）——**两个域名，两种结局，别用"gh 能用"推断 git 能用。**
> ⚠️ 若哪天 `ssh.github.com:443` 也不通：先按 §5.2.1 让用户检查代理节点；再不行走 U 盘（`docs/env/MIGRATION_CHECKLIST.md` §3.5）。


---

## 6. 交给"新 agent / 换机"的钥匙文件（docs/）
| 文件 | 作用 |
|---|---|
| **`docs/README.md`** | ⭐ docs 地图（导航 + 换机入口），先看这里 |
| **`docs/principles/PRINCIPLES.md`** | ⭐ **最高约束**（先于一切文档） |
| `docs/handoff/HANDOFF.md` | ⭐ 交接：角色铁律/状态/待办/硬知识 |
| `docs/handoff/SESSION_….md` | 前任完整记忆 |
| `docs/sessions/` | 会话/聊天记录（每天一文件夹；存储/导出机制见 `sessions/README.md`） |
| `docs/spec/memory_unit_spec.md` | Memory Unit 定稿(**v1.0**，拍点已收敛) |
| `docs/experiment_reports/` | 实验报告（001 受控寻址 / 002 L0-A3 小样 / **003 L0-A3 全量分析+提示词迭代** / **004 L0 端到端**） |
| `docs/env/MIGRATION_CHECKLIST.md` | 换机迁移清单（带走什么/重建什么/风险表） |
| `ROADMAP.md / PLAN.md / EXPERIMENT_LOG.md`（仓库根） | 路线/细则/运行记录 |

## 7. 重建步骤（按机器选，别混用）

### 7.1 试验机（i5）—— 每次从 GitHub 拉
```bash
git clone https://github.com/TotheAurora/TransformerMemorySystem.git REPO_ROOT
cd REPO_ROOT
git log --oneline -3                               # ① 先确认拿到的是最新提交（别用旧版跑实验）
uv sync                                            # ② 清华源，装依赖
uv run python scripts/migration_check.py           # ③ 验机（关键文件/权重/风险）
uv run python experiments/001_addressing/l0_e2e_selftest.py   # ④ 评估逻辑自检，须 = 1.000
uv run python experiments/001_addressing/smoke_embedding.py   # ⑤ 冒烟（自动下 bge）
# ⑥ 需 Y 跑 L0：按 §5.1 下 Qwen(3GB)
```
> 🔴 **跑完必须回传**：`git add -A && git commit && git push`；网络不通则用 U 盘把 `data/`、`docs/`、`EXPERIMENT_LOG.md` 拷回固定机（见 MIGRATION §3.5）。

### 7.2 固定机（i3）—— 本地已有仓库，**不要 clone**
```bash
cd D:\Project\TransformerMemorySystem\Workplace\TransformerMemorySystem
git status && git log --oneline -3    # 确认工作区与历史
git pull origin main                  # 拉试验机回传的产出
uv sync                               # 仅当 .venv 丢失/损坏时才需要
uv run python scripts/migration_check.py
```

## 8. 验机 / 常用命令
```bash
uv run python experiments/001_addressing/run_eval_generic.py data/synthetic/corpus_personal.json
uv run python experiments/001_addressing/l0_rule.py          # L0 规则基线
uv run python experiments/001_addressing/l0_qwen_smoke.py    # Y 概念归纳冒烟(Qwen)
uv run python experiments/001_addressing/l0_qwen_eval.py     # L0-A2 概念归纳评测(43 受控句)
uv run python experiments/001_addressing/l0_qwen_scenario.py --tag big --resume   # L0-A3 段落级多-unit(跳过已跑段,增量落盘)
uv run python experiments/001_addressing/l0_a3_analyze.py --tag big              # L0-A3 定量分析(需配对表)
uv run python experiments/001_addressing/l0_prompt_variants.py --variant all     # 提示词变体 v1/v2/v3
uv run python experiments/001_addressing/l0_variant_compare.py                   # 变体对比表
uv run python experiments/001_addressing/l0_e2e_selftest.py                      # 端到端评估自检
uv run python experiments/001_addressing/concept_cluster.py  # 概念聚类
uv run python experiments/001_addressing/scale_study.py      # 规模研究
```
> ⚠️ `l0_qwen_scenario.py` 原 `--max 26` 会**从头跑前 26 段并覆盖**；补跑请用 `--resume`。
> ℹ️ **只在试验机(i5)跑带 Qwen 的命令**；固定机(i3)上 ~52s/句，只适合跑分析类（`l0_a3_analyze.py` / `l0_variant_compare.py`）。

## 9. 换机后建议顺序
1. 选对 §7 分支（试验机 clone / 固定机 pull）→ 跑 `migration_check.py` 与 `l0_e2e_selftest.py`。
2. 读 `docs/principles/PRINCIPLES.md`（**最高约束**）→ `docs/README.md` → `docs/handoff/HANDOFF.md`。
3. 每次实验落盘 `data/eval/` + 记 `EXPERIMENT_LOG.md` + **`git push`**（这是两机之间的传输通道，见 §0.1）。
