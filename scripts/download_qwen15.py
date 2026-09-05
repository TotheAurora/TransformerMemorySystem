"""下载 Qwen2.5-1.5B-Instruct 原版权重(safetensors)到 models/qwen15。

Y 路线(L0 概念归纳)本地小模型。走国内 HF 镜像,一次下载,之后离线。
用法:
    uv run python scripts/download_qwen15.py
复现:每次换机重下即可;权重不入 git。
"""
import os
import sys

# 国内镜像 + 禁用 xet(本机网络坑)
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

REPO = "Qwen/Qwen2.5-1.5B-Instruct"
LOCAL_DIR = os.path.join(os.path.dirname(__file__), "..", "models", "qwen15")


def main() -> None:
    from huggingface_hub import snapshot_download

    local = os.path.abspath(LOCAL_DIR)
    os.makedirs(local, exist_ok=True)
    print(f"从 {os.environ['HF_ENDPOINT']} 下载 {REPO} → {local}")
    snapshot_download(
        repo_id=REPO,
        local_dir=local,
    )
    print("下载完成。")


if __name__ == "__main__":
    sys.exit(main())
