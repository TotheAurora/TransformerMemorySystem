# TransformerMemorySystem

认知记忆架构 · 第一里程碑实验工程。

> 🖥 **换新电脑 / 交给新 agent(开箱三步)**
> 1. 取回仓库:`git clone https://github.com/Cloudtrace0/TransformerMemorySystem`(私有),或物理拷贝目录。
> 2. 装 Python 3.11 + uv + git → 在项目根 `uv sync` → `uv run python experiments/001_addressing/smoke_embedding.py` 验机。
> 3. 让新 agent 读 **`docs/HANDOFF.md`**(给新 agent 的交接:状态/待办/硬知识),再按需 `docs/SETUP_env_rebuild.md`。
> 详细重建清单见 **`docs/SETUP_env_rebuild.md`**。

**要回答的命题（P0-1）**：受控合成中文长对话上，显式 Concept 组织层相对「纯 embedding 检索」是否带来可归因的寻址增益。

**消融次序**：先 Q2（gold 注入下的寻址归因，隔离 L0 噪声）→ 后 Q1（L0 抽取鲁棒性）。

## 运行环境

- Python 3.11（用 uv 管理依赖；依赖版本由 `uv.lock` 精确锁定）
- embedding：本地 `BAAI/bge-small-zh-v1.5`（fastembed + ONNX 运行时，CPU 友好、离线、免费）

## 常用命令

```powershell
uv sync            # 首次：建 .venv 并安装依赖（已配清华镜像，见 uv.toml）
uv run python experiments/001_addressing/smoke_embedding.py   # M0 冒烟
```

## 数据自动保存纪律（重要）

本项目以产出可发表的论文为长期目标，按可复现纪律保存，**每次实验运行结束当下自动归档，不拖延**：

1. **运行脚本自落盘**：每个实验脚本运行结束，自己把结果（参数 + 指标）写成文件到 `data/eval/`——跑了就有数据，不依赖人记得。
2. **结果归位**：语料与生成种子 → `data/synthetic/`；真值 → `data/gold/`；结果 → `data/eval/`。
3. **日志 + 提交**：每次运行后更新 `EXPERIMENT_LOG.md`（commit / 参数 / 指标 / 结论）并 `git commit`。
4. **随时强制保存**：说一句"保存"，即把当前一切落盘提交一次。

## 结构与论文可复现

- **代码版本**：git（根目录仓库），每次变更提交
- **依赖版本**：`uv.lock` 精确锁定，可完全重建环境
- **数据与真值**：`data/` 结构化保存，含随机种子（见 `data/README.md`）
- **模型权重**：不入库，型号固定（`BAAI/bge-small-zh-v1.5`），复现时重下

```
src/tms/
  memory/          # EMO、概念图（M1 起）
  embedding/       # 可插拔 embedding 后端
  perception/      # L0 抽取（二期）
  eval/            # 指标与评测
experiments/001_addressing/   # 第一仗：三寻址对照
data/              # 论文数据（synthetic/gold/eval）
models/            # 本地模型权重缓存（不入库）
```

详细见 PLAN.md。
