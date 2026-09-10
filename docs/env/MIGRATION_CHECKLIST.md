# 换机迁移清单（MIGRATION CHECKLIST）

> 状态：**2026-09-10 实测生成；同日按「固定机 / 试验机」角色分工重写**
> 配套：`SETUP_env_rebuild.md`（详细重建步骤）
> 用途：换电脑 / 在两台机器之间搬运时照单执行，**避免丢资产 / 漏重建**。
> 自动核对：`uv run python scripts/migration_check.py`
>
> ⚠️ **旧称已作废**：旧文档的「工作机」= 本表的**试验机(i5)**；旧「试验机/弱机」= 本表的**固定机(i3)**。**两个词正好反了**，读 09-10 之前的记录务必换算。

---

## 0. 两台机器（先明确你在哪台）

| | **固定机** | **试验机** |
|---|---|---|
| CPU / 内存 | Intel **i3-4130**（2 核 4 线程）/ **8GB** | Intel **i5-1340P**（12 核 16 线程）/ **16GB** |
| 项目路径 | `D:\Project\TransformerMemorySystem\Workplace\TransformerMemorySystem` | `git clone` 到任意目录，**用完即弃** |
| 身份 | **数据之家**（`data/` 只信这里） | **算力**（跑 Qwen 与重实验） |
| 代码来源 | 本地仓库（**有 `.git/`**）| **每次从 GitHub 克隆** |

> 🔴 **GitHub = 两机之间唯一的传输通道。** 不 push = 试验机拿到旧版 = 实验白跑。

---

## 1. 搬运纪律（两台机器都要守）

| # | 事项 | 为什么 |
|---|---|---|
| 1 | **跑实验前先确认拿到的是最新提交**（`git log --oneline -3`）| 试验机是 clone 来的，**不 pull 就是旧版**——09-10 之前已有一次「本机产出未入库」的教训 |
| 2 | **实验产出立刻落盘** `data/eval/` + 记 `EXPERIMENT_LOG.md` | 试验机随时会被清掉 |
| 3 | **能 push 就 push**（试验机 → GitHub → 固定机 `git pull`）| 管线的主通道 |
| 4 | **push 不通时用 U 盘回传**（见 §3.5）| 兜底通道；09-10 曾实测 GitHub TLS 被重置 |
| 5 | **凭证扫描**（`ghp_` / `github_pat_` / `sk-`）| 防泄露 token 随快照扩散（见 R7）|
| 6 | **会话导出到 `docs/sessions/`** | transcript 在 Cherry 数据目录，**不在仓库内**，换机读不到 |
| 7 | **快照仅作保险**（`TransformerMemorySystem_<日期>.7z`）| 已有 `.git`，快照不再是唯一备份 |

> 🔴 **第 1、2、3 项是管线；4–7 是保险。**

---

## 2. 会话 transcript 的额外备份（🔴 极易漏）

会话原始数据在 **Cherry 数据目录**（仓库之外），**换机不跟随**。路径随**项目路径**变化：

```
%APPDATA%\CherryStudio\Data\Agents\.claude\projects\<项目路径转义名>\*.jsonl
```

| 机器 | 实际目录名 |
|---|---|
| **固定机** | `D--Project-TransformerMemorySystem-Workplace` |
| 试验机（旧记） | `C--TransformerMemorySystem` |

**处理方式**
| 步骤 | 做法 |
|---|---|
| 1 | 备份全部 `*.jsonl` 到独立目录（**不要**放进仓库——可能含敏感信息）|
| 2 | **逐个扫描凭证**（`ghp_`/`github_pat_`/`sk-` 等）|
| 3 | 对含凭证的文件：**先撤销凭证**，再决定是否保留 |
| 4 | 写一份 `README` 标注哪些文件含敏感内容 |

> **2026-09-10 固定机实测**：该目录 **5 个 transcript / 约 5.2 MB**，其中 09-10 的两场（含本文档所在会话）**尚未导出**。
> **2026-09-10 试验机实际执行**：备份至 `D:\TMS_cherry_sessions_20260910\`（含 `README_必读.txt`），其中 `7adf2842-….jsonl` **含完整 GitHub PAT** → 见风险 R7。
> ⚠️ **该备份目录在固定机上不存在**（实测）→ 它留在**试验机/旧盘**上，仍需处理。

---

## 3. 带走什么 / 重建什么

### 3.1 带走（进仓库，`git push` 或 U 盘）

**核心资产实测（2026-09-10 固定机）≈ 126 文件 / 15.07 MB**：

| 目录 | 内容 |
|---|---|
| `docs/` | 46 文件：**`principles/`（最高原则）**、handoff、sessions（含 transcript）、spec、experiment_reports、discussions、research、env |
| `experiments/` | 31 文件：全部实验脚本 |
| `data/` | 29 文件：**语料 + 全部评测结果（论文一手素材）** |
| `scripts/` | 6 文件：网络修复、下载脚本、迁移检查、jsonl 转换 |
| `src/` | 6 文件：源码包 |
| 根 | 8 文件：`README.md`、`ROADMAP.md`、`PLAN.md`、`EXPERIMENT_LOG.md`、`pyproject.toml`、`uv.lock`、`uv.toml`、`.gitignore` |

### 3.2 新机需重建（不入库）

| 项 | 大小（实测）| 重建方式 |
|---|---|---|
| `models/` | **5.30 GB**（其中 **2.10 GB 是废弃残留**）| Qwen 按 `SETUP` §5.1 重下；bge 首次运行自动下；**`models/qwen/` 不必重建** |
| `.venv/` | **917 MB** | `uv sync`（**只在缺失/损坏时**；固定机上现成可用）|

> **为何不入库**：体积大且可完全重建（`.gitignore` 已排除）。
> 🗑 **可回收 2.10 GB**：`models/qwen/` 整目录（llama-cpp 弃用残留）＝ `.gguf` **1.12 GB** + `.cache/.../*.incomplete` 残档 **0.99 GB**。

### 3.5 U 盘回传（push 不通时的兜底）

从试验机拷回固定机，**必须包含**：
```
data/            ← 全部实验产出（最重要，论文素材）
docs/            ← 报告/会话/讨论
EXPERIMENT_LOG.md
```
拷回后：**逐个比对同名文件，别直接覆盖**（两边可能各改过）。确认无误再在固定机 `git add -A && git commit`。

---

## 4. 验证清单（到机跑通即合格）

| # | 检查 | 期望 |
|---|---|---|
| 1 | `uv run python scripts/migration_check.py` | ✅ 关键文件齐全、风险项与实际一致 |
| 2 | `git log --oneline -3`（试验机）| 拿到的是**最新提交**，不是旧版 |
| 3 | `models/qwen15/model.safetensors` | = **3,087,467,144** 字节 |
| 4 | `smoke_embedding.py` | 输出相似度矩阵（bge 可用）|
| 5 | **`l0_e2e_selftest.py`** | **全 gold 条件 = 1.000** |
| 6 | `run_eval_generic.py data/synthetic/corpus_001.json` | 纯向量 0.643 / +EMO 1.0（复现 `report_001`）|
| 7 | 推理速度 | 试验机(i5)：单句 ~9s、段落 ~23s；**固定机(i3)：~52s/句，别在这跑 Qwen** |

> **第 5 项是关键**：它是"评估代码没坏"的自检，跑通才可信任后续数字。

---

## 5. 本机实测记录（2026-09-10 固定机 i3-4130，供对照）

| 项 | 值 |
|---|---|
| 机器 | **i3-4130 @ 3.40GHz**（2 核 4 线程）/ 内存 **7.9 GB** / 无独显（纯 CPU）|
| 项目路径 | `D:\Project\TransformerMemorySystem\Workplace\TransformerMemorySystem` |
| Python / uv | **3.14.6**（`D:\Apps\Python`）/ **0.12.1** |
| torch / transformers | **2.14.0+cpu** / 5.16.1（无 nvidia 包，确认 CPU 版）|
| `.venv` | 917 MB，**换机后仍可直接用**（未重建）|
| Qwen 权重 | 3,087,467,144 字节，**与基准精确匹配** |
| git | `.git` 存在，`main` 分支，HEAD = 远程 `main` 同一 SHA，历史完整 |
| GitHub 直连 | ✅ **通**（`git ls-remote` exit=0），无需代理/SSH |
| `sitecustomize.py` | ❌ **不存在**（当前也不需要，SETUP §5.2.1 未复现）|

> 对照：试验机 i5-1340P / 15.68GB / Python 3.11.9 / uv 0.11.16（见旧记录）。
> ⚠️ **两机 Python 版本不同但都跑通** → 别钉死 3.11。

---

## 6. 已知风险

| # | 风险 | 说明 |
|---|---|---|
| R1 | ✅ **已消除（2026-09-10 复核）** | 旧记"固定机无 `.git`"**已不成立**：`.git` 存在且与远程同 SHA。快照不再唯一 |
| R2 | 🔴 **会话 transcript 在仓库外** | 在 `%APPDATA%\CherryStudio\...`，换机读不到 → **必须先导出**（§2）|
| R3 | ✅ **已消除（2026-09-10 复核）** | 旧记"GitHub 不通（TLS 被重置）"**仅适用旧机/旧网络**；固定机实测直连可用 |
| R4 | ⚠️ **`curl -C -` 续传不可靠** | 实测会把已下内容截断重来 → **用分块脚本** |
| R5 | ⚠️ **hf-mirror DNS 混入坏 IP** | `192.42.93.30` 不可达 → 脚本已钉死 `160.16.86.14` |
| R6 | ⚠️ **注册表代理残留**（旧机症状）| `127.0.0.1:7890`（ProxyEnable=0 仍被 Python 读到）→ 靠 `sitecustomize` 屏蔽；**固定机未复现** |
| R7 | 🔐 **泄露的 GitHub PAT 未确认撤销** | 藏在 `7adf2842-….jsonl`（备份在 `D:\TMS_cherry_sessions_20260910\`，**该目录不在固定机**）→ **须确认已撤销**（见 `principles/OPEN_ISSUES.md` E2）|
| R8 | 🔴 **试验机可能拿到旧代码** | 试验机是 clone 来的；固定机不 push 就永远是旧版 → **开工第 1 步先 `git log` 核对**（§1 第 1 项）|

---

## 7. 到机后第一件事

**不是继续写代码，而是**：

1. 跑通 §4 验证清单（确认环境可用）
2. 读 `docs/principles/PRINCIPLES.md`（**最高约束，先于一切**）
3. 看 `docs/principles/OPEN_ISSUES.md` **A5**——**拍板概念正确性三口径**
   （它阻塞重算 `report_003/004` 与扩样本两件事）
4. 若在试验机：确认已是最新提交；若在固定机：`git pull` 拿回试验机产出

---

*生成：研究协同官，2026-09-10；同日按固定机/试验机角色重写。*
