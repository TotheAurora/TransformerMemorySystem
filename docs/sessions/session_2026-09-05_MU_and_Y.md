# 会话整理（2026-09-05 · Memory Unit + Y/L0 + 环境搭建）

> 性质：**整理版，非逐字**（不含工具/系统内部）。由本会话 user/assistant 实质往来整理。
> 主题：本会话覆盖三条线——① Memory Unit 深度讨论与多份外部评审；② GitHub 托管与换机基建；③ Y 路线(Qwen 本地模型)从零搭建到概念归纳跑通。
> 关联文件见 `docs/README.md`。

---

## 0. 本会话背景

接手「Transformer 认知记忆架构」研究协同官。项目已证明受控寻址机制(概念+EMO 状态=recall 1.0)，真瓶颈转 L0。本机是**试验机**(i3-4130 / 8GB / GT1030)，比清单记录的旧机弱。

---

## 1. GitHub 托管与换机基建

- **私有仓库**：`https://github.com/Cloudtrace0/TransformerMemorySystem`，账号 Cloudtrace0。
- 分支 **master → main**(本地+远程默认均已改，远程 master 已删)。
- 上传了全套续跑文件：`uv.lock/uv.toml`(清华源)、`SETUP_env_rebuild.md`、`scripts/download_qwen_gguf.py`、HANDOFF 等。
- README 顶部加"换新电脑/新 agent 开箱三步"。

**网络教训**：本机访问 GitHub 需走代理(7890)；git push 偶发 TLS 断；仓库只在代理可用时能 push。

---

## 2. 本机硬件实测

| 部件 | 实测 |
|---|---|
| CPU | Intel i3-4130 @3.4GHz，2 核 4 线程 |
| 内存 | 总 8GB，可用 ~3.4GB |
| GPU | GT 1030（2GB，基本当纯 CPU） |
| 磁盘 | C 剩 43GB；D/E/F 各剩约 200GB |

**⚠️ 与 SETUP 记录的旧机(i5-1340P/15.7GB)不同** → 更弱。影响 Y：跑 1.5B 慢、内存紧张。用户确认此台即试验机、不降档。

---

## 3. Memory Unit 讨论演进（本会话重心）

### 3.1 起点
采用文件 #5 骨架 `m=(C,R,T,S,E)`。本会话任务=把 importance/modal/type/validity 等正交轴**归位**到五元内、钉死取值。

### 3.2 归位草案
原则：**本体(近不变) vs 状态(会变)**。
草案：本体(id,type,content,modal,subject,owner,concept)；R(text/structured/embedding)；T(created/event/updated)；状态(level,confidence,activation,stability,importance,validity)；E(evidence，作将来关系锚)。

### 3.3 三组关键辨析
- **validity ≠ modal**：modal=认识论类型(与时间无关)；validity=该声明相对当前世界的现行态(随时间变)。**validity 依附 modal**——只在"可核实会变"类(fact/plan)激活；观点/偏好无 validity。
- **type ≠ modal**：type=内容本体类别；modal=陈述认识论来源。可自由组合(「朋友说店好吃」=type=preference + modal=reported)。
- **evidence 作关系锚**：将来用于 Memory Graph 逻辑关系(支持/冲突/因果)，须能指向来源 EMO id。

### 3.4 枚举敲定
- type：建议 **attribute 取代 fact**(fact∪state 合并)；event/preference/goal/relation。
- validity：**三态 past/current/future**(应加"未来")。
- modal：6→收敛建议 fact/belief/hypothesis/reported/fiction(不单列 preference；plan 不放 modal 是 type=goal+validity)。

### 3.5 结构梳理(用户觉得复杂)
一句话记法：记住什么(C)·怎么表示(R)·什么时候(T)·活到什么程度(S)·为什么信(E)。
提示：实验只需最小子集，其余留位，别过度工程。

### 3.6 落盘 spec v0.1
创建 `docs/memory_unit_spec.md`(v0.1)：五元骨架 + 二级字段 + type/modal/validity 取值表 + §5 四个待拍点。

### 3.7 完整结构图
生成"每参数给可能取值"的完整树，供实现对照。

### 3.8 导出讨论
导出本会话 Memory Unit 讨论 → `docs/MEMORY_UNIT_DISCUSSION.md`。

### 3.9 外部方案①(Gpt 深化)：要点+我的评估
Gpt 增量：稳定 Identity(id)、Content=(Type,Payload)、semantic relation vs memory relation 分开、Representation 可替换多表示、S 拆 semantic/operational、E→Provenance(evidence+lineage)、8 条公理(可逆)。
我的批判：①它自身不一致(modal 位置摇摆、两套顶号)；②再次"结构堆叠"风险；③modal 我主张归 Content 非 state。
我的结论：**吸收增量、不换壳**；下一步先定"状态转移代数"，别急着写 emo.py。

### 3.10 外部方案②(可落地收敛版)：基本采纳
第三方给的干净可落地版：`(C,R,T,S,E)+Identity`，吸收 Gpt 合理增量(concept_refs、last_confirm、evidence attribution)，避免其过度(不引入 S_semantic/operational)。
我的评估：**这就是 spec 该升成的样子**，无新分歧。
我的补充：relation **不作为独立 type**，作 content；系统关系走 Graph edge。

### 3.11 外部方案③(架构批判)：第 1 条最需警惕
批判四点：① level 应归 C 非 S(低级观察不"长成"抽象，L3 是归纳新生成)；② 缺不可变/append-only(应 Event Sourcing + Supersede)；③ Evidence 切 Source_Anchor + Lineage_Anchor；④ S 数值字段给不同"半衰期"动力学。
我的评估：**吸收 2/3/4**(append-only 简化版、E 双锚、字段分动力学)；**第 1 条挂起**——它戳中真问题(L1-L3 是同物成熟度 or 不同对象类)，但解法(level 不可变)会架空 promotion 主线，是 003 老矛盾，应列为 P0 开放项、在 L1-L3/Consolidation 里程碑解决，不仓促拍死。

### 3.12 收敛把关
讨论已 4 份方案，风险从"不够好"变"收敛疲劳+再漂移"。建议：吸收前三点 + level 挂起，立即落 spec v1.0 + emo.py(最小子集)，回到 L0 主线。**此步尚待用户拍板执行。**

---

## 4. M5-b 密度曲线外部批判("考虑一下")

第三方主张重做"规模衰减曲线"，用**对抗性密度扩张(in-cluster noise)**预期纯向量"断崖下跌"。
我的批判：
- 其"诊断"(无效噪声/缺同簇拥挤)=我们 M5-b-v0/v1 **已知结论**，非新发现；
- 其"断崖预期"很可能落空：我们 v1(他人同话题≈in-cluster)实测只 0.385→0.346 微降，因 **query 带话题词+主体时纯向量靠字面很稳**；而裸 query 与 concept 定位结构冲突(已记录)。断言崩又有"人为压低 baseline"自欺风险；
- 认可点：横轴改"同簇密度"画法更诚实，可作补充图。
- 最该听的是它结尾：真瓶颈在 **L0 真实抽取**(而非再雕受控曲线)——而 L0 本会话已突破。

---

## 5. Y 路线搭建（Ollama → transformers → Qwen → 跑通）

### 5.1 Ollama 尝试失败
winget 源连不上微软；curl 走代理下 OllamaSetup(GitHub releases) TLS 失败 → **弃用 Ollama**，转 transformers(清华源稳)。

### 5.2 transformers 安装(成功)
`uv sync` 后清华解析出 **torch 2.14.0+cpu(仅 118MB)** + transformers 5.16.1。依赖已提交。

### 5.3 Qwen 权重下载(网络攻坚)
- 目标：Qwen2.5-1.5B-Instruct 原版权重，单文件 `model.safetensors`=**3,087,467,144 字节**。
- Python(huggingface)下载**反复 SSL EOF**：因 requests 在 Windows 仍走**系统级代理**，拐回不稳代理。
- **解法**：`curl --noproxy '*'` 直连 hf-mirror + 循环 `-C -` 断点续传 → 稳定下满(单段快、会断、续传累积)。
- 配置文件已下载，权重字节数精确匹配。**models/ 不入 git**，试验机需重下。

### 5.4 概念归纳冒烟(突破)
脚本 `experiments/001_addressing/l0_qwen_smoke.py`。修 3 个 transformers 5.x bug(dtype、tokenize)后跑通：
```
输入: 我以前总熬夜到凌晨。
输出: {"concept":"作息","state":"past","subject":"我"}   # 正确，耗时 52s/句
```
**关键**：死规则(19%)、聚类做不到的"概念=维度轴归纳"(熬夜→作息)，Qwen 正确做到。**Y 路线可行性验证**。

---

## 6. 本会话待办/交接点

1. **spec v0.1 → v1.0 + emo.py**：待用户拍 4 点(type attribute/validity 三态/modal 不单列 preference/relation 处理) + level 归属挂起 → 落地。此为 3.12 未竟。
2. **Memory Unit spec 是否吸收 append-only/双锚/分动力学**。
3. **L0 端到端评测(L0-A2)**：Qwen 已能跑，下一步全量评测概念准确率(对比死规则 19% / oracle 100%)。约 40+ 句 × 50s，可后台。
4. **M5-b 密度曲线**：按批判立场视为已知，除非用户想看补充图。
5. 换机/试验机重建：按 `SETUP_env_rebuild.md` + 本会话网络坑记录。

---

*整理：研究协同官，2026-09-05。*
