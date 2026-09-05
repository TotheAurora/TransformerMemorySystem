# -*- coding: utf-8 -*-
"""把 Cherry/Claude 会话 jsonl 转成可读 Markdown（只抽 user/assistant 的文本轮次）。

用途：从原始会话记录提取"对话正文"，便于人读/带走。容忍多种 content 形态。

跑法：uv run python scripts/jsonl_to_md.py <input.jsonl> <output.md>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def extract_text(content):
    """content 可能是 str 或 block 列表，返回文本。"""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for it in content:
            if isinstance(it, str):
                parts.append(it)
            elif isinstance(it, dict):
                if it.get("type") == "text":
                    parts.append(it.get("text", ""))
                elif it.get("text"):
                    parts.append(it["text"])
        return "\n".join(p for p in parts if p)
    return ""


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "docs" / "conversation_raw_2026-09-05.jsonl")
    dst = Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / "docs" / "conversation_readable_2026-09-05.md")
    lines_out = ["# 会话可读版（从 jsonl 抽取的 user/assistant 文本）", "",
                 "> 自动生成：jsonl_to_md.py ｜ 含用户提问与助手回答正文，不含工具内部。", ""]
    n_user = n_asst = skipped = 0
    with open(src, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            try:
                obj = json.loads(ln)
            except Exception:
                skipped += 1
                continue
            msg = obj.get("message", obj) if isinstance(obj, dict) else {}
            role = msg.get("role") or msg.get("type") or ""
            text = extract_text(msg.get("content"))
            text = text.strip()
            if not text:
                continue
            if role == "user":
                lines_out.append(f"## 🧑 用户\n{text}\n")
                n_user += 1
            elif role == "assistant":
                lines_out.append(f"## 🤖 助手\n{text}\n")
                n_asst += 1
            # system / tool 跳过（工具内部不在正文）
    dst.write_text("\n".join(lines_out), encoding="utf-8")
    print(f"已写入: {dst}")
    print(f"用户轮次={n_user}  助手轮次={n_asst}  跳过={skipped}")
    print(f"大小: {round(dst.stat().st_size/1024,1)} KB")


if __name__ == "__main__":
    main()
