# -*- coding: utf-8 -*-
"""下载 Qwen2.5-1.5B-Instruct 的 GGUF 量化文件（一次下载，之后永久离线）。

- 走 HuggingFace 国内镜像 + 禁用 xet 协议（与下载 bge 时同法）。
- 存到 models/qwen/。
跑法：uv run python scripts/download_qwen_gguf.py
"""
from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

from huggingface_hub import hf_hub_download, list_repo_files  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DST = ROOT / "models" / "qwen"
DST.mkdir(parents=True, exist_ok=True)

REPO = "Qwen/Qwen2.5-1.5B-Instruct-GGUF"


def main() -> None:
    files = list_repo_files(REPO)
    cand = [f for f in files if "q4_k_m" in f.lower() and f.endswith(".gguf")]
    if not cand:
        cand = [f for f in files if f.endswith(".gguf") and "q4" in f.lower()]
    name = sorted(cand)[0] if cand else None
    if not name:
        print("仓库文件：", [f for f in files if f.endswith(".gguf")][:10])
        raise SystemExit("未找到 Q4_K_M GGUF，请检查模型文件名")
    path = hf_hub_download(repo_id=REPO, filename=name, local_dir=DST)
    print(f"已下载模型到: {path}")
    print(f"文件名: {name}")


if __name__ == "__main__":
    main()
