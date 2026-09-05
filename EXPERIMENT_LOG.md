# 实验运行日志（论文复现依据）

> 规则：每完成一次**有意义的运行**，追加一行/一段。记录当前 commit hash（`git rev-parse --short HEAD`）、关键参数、指标、结论。
> 论文阶段凭此日志 + git + uv.lock，可逐条重建每一步，无需记忆。

| 日期 | commit | 实验ID | 关键参数 | 结果摘要 | 结论 / 下一步 |
|---|---|---|---|---|---|
| 2026-09-05 | — | 001/M0 | bge-small-zh；fastembed | 待跑 | 冒烟：验证中文 embedding 可用 |

## 待办记录 / 观察
- 环境坑（已解决）：pypi 官方源超时 → uv 走清华镜像（uv.toml）；HF 下载走 xet 协议 401 → 禁用 xet + hf-mirror。
