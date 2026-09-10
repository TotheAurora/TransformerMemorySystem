# -*- coding: utf-8 -*-
"""端到端冒烟:抽 3 条记忆 + 2 条 query,验证 A/C 两档流程与归一化是否通。

用法:uv run python experiments/001_addressing/l0_e2e_smoke.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, str(Path(__file__).parent))

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

import l0_end_to_end as E

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    corpus = json.loads((PROJECT_ROOT / "data" / "synthetic" / "corpus_personal.json")
                        .read_text(encoding="utf-8"))
    vocab = [c["name"] for c in corpus["concepts"]]
    mems = corpus["memories"][:3]
    qs = corpus["queries"][:2]

    tok = AutoTokenizer.from_pretrained(E.MODEL)
    model = AutoModelForCausalLM.from_pretrained(E.MODEL, dtype=torch.float16, low_cpu_mem_usage=True)
    model.eval()

    for tier in ("A", "C"):
        v = vocab if tier == "A" else None
        sm = E.sys_mem_closed(vocab) if tier == "A" else E.SYS_MEM_OPEN
        sq = E.sys_query_closed(vocab) if tier == "A" else E.SYS_QUERY_OPEN
        print(f"\n{'='*66}\n档 {tier}\n{'='*66}")
        print("-- 记忆侧 --")
        for m in mems:
            raw = E.gen(tok, model, sm, m["text"], E.DEMO_MEM)
            obj = E.parse_obj(raw)
            c, how = E.canon(obj.get("concept") if obj else None, v)
            ok = "OK" if c == m["concept"] else "MISS"
            print(f"  [{ok}] {m['text']}")
            print(f"        gold={m['concept']}/{m['state']}/{m['subject']}")
            print(f"        pred={c}({how})/{obj.get('state') if obj else '?'}/"
                  f"{obj.get('subject') if obj else '?'}   raw={str(raw)[:80]}")
        print("-- query 侧 --")
        for q in qs:
            raw = E.gen(tok, model, sq, q["text"], E.DEMO_QRY)
            obj = E.parse_obj(raw)
            c, how = E.canon(obj.get("concept") if obj else None, v)
            ok = "OK" if c == q["concepts"][0] else "MISS"
            print(f"  [{ok}] {q['text']}")
            print(f"        gold={q['concepts'][0]}  target={q.get('target')}")
            print(f"        pred={c}({how})/{obj.get('state') if obj else '?'}   raw={str(raw)[:80]}")


if __name__ == "__main__":
    main()
