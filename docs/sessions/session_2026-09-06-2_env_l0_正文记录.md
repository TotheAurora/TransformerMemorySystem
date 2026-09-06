# 会话整理（2026-09-06 · 换机环境重建 + L0-A2 语义评测 + L0-A3 段落提取）

> 性质：**整理版，非逐字**（不含工具/系统内部）。由本会话 user/assistant 实质往来整理。
> 主题：三条线——① 换新电脑后的环境重建与网络攻坚；② 硬件实测；③ L0-A2 概念语义评测 + L0-A3 段落级多-unit 提取（换机前囤数据）。
> ⚠️ 三件套缺 `_readable.md`/`_raw.jsonl`（仅 Cherry 宿主可导出）；本篇为 agent 整理版，自足可用。
> 关联：根 README、`docs/handoff/HANDOFF.md`(已更新)、`docs/experiment_reports/experiment_report_002.md`、`EXPERIMENT_LOG.md`。

---

## 0. 背景
用户换新电脑，要在本项目续跑。接手即读交接链(README→docs/README→HANDOFF→前任记忆→最新会话→spec→PLAN/ROADMAP/EXPERIMENT_LOG)，按根 README 接续清单从"待办1/待办2"抉择开始。本会话**无 Memory Unit spec 拍点**（那是另一场 09-06-1_memoryunit_spec 会话的事，已并入 HANDOFF）。

## 1. 环境重建（uv sync + 模型下载）
- **预装探测**：Python 3.11.9 ✓、uv 0.11.16 ✓、git ✓、curl ✓、gh ✗(可选)。缺 `.venv/`、`models/`。
- **uv sync 失败** → 连清华源 10061。根因=环境变量 `HTTP(S)_PROXY=127.0.0.1:7890`(死代理)。**清环境变量直连清华 → 54 包装好**(torch-cpu 2.14.0 / transformers 5.16.1 / fastembed)。
- **smoke_embedding 下载 bge 失败**：先是 httpx 报 `Invalid port ':1]'`(NO_PROXY 尾 `[::1]` 畸形)；后 SSL EOF。**排障结论**：本机有**两个隐形网络坑**（见下），非网络不可达。
- **新机网络双坑（已修复并入库）**：
  1. **IPv6 黑洞**：python 对双栈主机先试 IPv6 一直挂到超时，不回落 IPv4（hf-mirror/pypi 皆然；裸 socket 强制 IPv4 则 TLS 通）。
  2. **Windows 注册表系统代理 127.0.0.1:7890**：虽 ProxyEnable=0，httpx/urllib 仍从注册表读到→对 python 做不稳 TLS(SSL EOF)。进程内清环境变量无效。
  - **修**：在 `.venv\Lib\site-packages\sitecustomize.py` 同时做 ① 过滤 `getaddrinfo` 只留 IPv4；② 把 `urllib.request.getproxies` 打成返回 {}（httpx 在 import 时才 `from urllib.request import getproxies`，早打即对 httpx 生效）。入库存档 `scripts/sitecustomize_net_fix.py`。
- **bge 冒烟通过**：IPv4 直连 hf-mirror 自动下(5 文件)，出 (6,512)，复现 M0"北京↔上海 .68 / 苹果↔苹果公司 .65"像≠对信号。
- **Qwen 3GB 下载攻坚**：python snapshot_download 大文件卡 0 字节；curl 直连 hf-mirror 的 model.safetensors **302 到国外 cas-bridge CDN**（直连/走代理 TLS 都失败）→ **改用 ModelScope**（国内，直连 200），curl 断点续传分 8 段下满 3,087,467,144 字节。落 `models/qwen15/`（不入 git）。

## 2. 硬件实测（用户提供任务管理器截图佐证）
- **CPU** 13 代 i5-1340P，12 核 16 线程 ｜ **内存** 16GB(15.7 可用) ｜ **GPU** NVIDIA MX550(专用 2GB)+ Intel Iris Xe(核显)。
- **判断**：这台=文档里"较强的旧机规格"，**不是弱试验机 i3-4130/8GB**。对项目：CPU 16 线程跑 1.5B 宽裕；MX550 2GB 装不下 Qwen(~3GB)，且 torch 是 CPU 版 → **忽略 GPU，走 CPU 推理**（Optimus 切换与我们无关）。
- 用户澄清：任务管理器里 `0.5/7.8GB` 是**共享 GPU 内存**，非物理内存；物理内存 16GB 不变。

## 3. L0-A2（Qwen 概念归纳全量，43 受控句）
- 脚本 `l0_qwen_eval.py`，复用 `l0_rule.build_evalset`（同 A1 批、可比）。Qwen fp16 ~9s/句（旧机 52s）。
- **字面**：state .977 / subject .953 / concept .186(=死规则)。
- **方法修正（用户关键拍板）**：判 concept 不能"字面相等"，要**比"话中重点/是否同一轴"**。逐条人审(我判、用户授权)归三类：
  - ✅同轴 13（措辞不同但同轴：纸质书→阅读方式、养花→植物、早起→作息、短视频平台→平台、学吉他→乐器、围棋→棋类、外卖→烹饪 等）+ 字面中 8 → **concept 语义 ≈ 21/43 ≈ .49**（死规则 .186 的 ~2.6×）。
  - ❌泛化跨轴 12：归"饮食/运动/娱乐"大筐，把要区分的轴糊一起（对检索有害，非"半对"）。
  - ❌真错 10：含**"甜食过度假设"×4**(咖啡/碳酸饮料/油炸/奶茶全→甜食)、语境带偏×4(备考→学习、高三→时间、手术→穿着、在家→居住地)。
- state/subject 所谓"未命中"实为**格式假象**（"current(现在)"vs"current"、"我弟弟"vs"弟弟"），语义皆对 → 实际 state/subject 43/43。
- **用户洞见（已记 HANDOFF）**：概念**粒度依赖检索需求**——"运动"够不够，取决于记忆集里需不需要区分跑步/球类子轴；粒度由概念图分层与区分需求定，非固定 gold。→ L0 抽取宜"保留可分辨细轴"，由 Concept Graph 分层归类。⇒ 改判"泛化"须以"是否破坏所需区分"为准。

## 4. L0-A3（段落级多-unit 提取——换机前囤数据）
- 设定：一段情景(1~4 句)含多个 memory unit；Qwen 输出若干 unit={concept,state,subject,原文}（concept/state/subject 是分析用核心，非纯原文）；unit 间关系(evidence)本轮不做。
- **显/隐混跑**：语料含显式(字面)与隐式(行为→偏好、事件→当前状态两类模板起步) unit，标注方知道哪条含隐式；**Qwen 不被告知**，观察是否自发推断。
- **小样 10 段(报告 002)**现象：F1 初版提示词"不要提取日常琐碎"→第一人称习惯被整片滤掉，**空返回 7/10**；改"应抓什么" + 1 条仅演示格式的 few-shot → **空返回归零**。F2 **无隐式推断**(干净结论)：只抠字面，不做务实补全（提拉米苏→只出行为不出"喜欢"）。F3 概念大筐漂移(习惯/常做的事/爱好)。F4 多从句时态误标。F5 抓琐碎/干扰(下雨带伞)。主体基本对。
- **大样本**：生成器 `l0_scenario_gen.py` 造 40 段(含隐式 14)，跑 `l0_qwen_scenario.py --tag big --max 26`（**受 17:00 硬截止限**，只跑 26 段≈12min）。每段**增量落盘**(防中断)。16:59 完成：26 段全部解析、空输出 0、~28s/段。
- **产物（git 已提交，用户搬机带走）**：`data/eval/l0_scenarios_big.out.json`、`data/synthetic/l0_scenarios_big.json`、`data/eval/l0_scenarios_small.out.json`、`data/synthetic/l0_scenarios_small.json`、`experiment_report_002.md`、脚本 `l0_qwen_scenario.py`/`l0_scenario_gen.py`/`l0_qwen_eval.py`。
- git 身份按历史设为 `TMS Researcher <tms@local>`；已 `git push` 全部到 GitHub（main→2aa05ed）。

## 5. 决策记录
- 运行时=**transformers**(非 Ollama，Ollama 已弃用)；Qwen 用**原版 safetensors**。
- 网络修复用 venv `sitecustomize`（强制 IPv4 + 屏蔽注册表代理）；Qwen 下载走 **ModelScope**。
- 判 L0 concept 用**语义同轴人审**（字面会低估；弱模型不让自评）。
- L0-A3 隐式模板先两类起步（行为→偏好、事件→当前状态），后补。
- 大样本因 17:00 截止限量 26 段（优先在截止前产出保底数据）。

## 6. 待办 / 交接点（下机接续）
1. **搬机到弱机(i3/8GB)**：`git clone` 或拷贝；重建 .venv 后**恢复 sitecustomize**(`copy scripts\sitecustomize_net_fix.py .venv\Lib\site-packages\sitecustomize.py`)；Qwen 权重需按 SETUP §5.1/ModelScope 重下(models/ 不入库)。
2. **L0-A3 数据分析(弱机上做，纯分析)**：对 big.out(26 段) 比对 gold 算 unit 召回/精度；量化大筐占比、隐式缺口、多从句时态误标率、琐碎抓取率。
3. （Memory Unit）写 `emo.py` 最小子集（spec v1.0 已由 09-06-1 会话定稿，见 `memory_unit_spec.md`）。
4. （可选）L0 提示词压粒度试 .49→?（1.5B 未必听话）。
5. 论文补齐（外部基线/消融/多 seed）待 L0 有定论。

*整理：研究协同官，2026-09-06。*
