# -*- coding: utf-8 -*-
"""M1 sanity / M2 预分析：检验 corpus_001 的"陷阱题"对纯 embedding 是否真的难。

做法：把全部记忆和全部 query 编码成向量；对每个 query，看目标记忆(gold)
在"按相似度排序"里排第几。若 gold 排不到第 1、有更强/相近的干扰记忆，
说明纯向量确实分不清——该陷阱成立，正是 M2 概念层可能有优势的地方。

结果同时落盘 data/eval/sanity_embedding_001.json（自动保存）。

跑法：uv run python experiments/001_addressing/sanity_embedding.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from tms.embedding.backend import EmbeddingBackend

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data" / "synthetic" / "corpus_001.json"
OUT = ROOT / "data" / "eval" / "sanity_embedding_001.json"


def main() -> None:
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    mems = corpus["memories"]
    queries = corpus["queries"]

    backend = EmbeddingBackend()
    mem_ids = [m["id"] for m in mems]
    all_texts = [m["text"] for m in mems] + [q["text"] for q in queries]
    V = backend.normalize(backend.encode(all_texts))
    mem_v, query_v = V[: len(mems)], V[len(mems):]
    id2idx = {mid: i for i, mid in enumerate(mem_ids)}

    rows = []
    for qi, q in enumerate(queries):
        sims = query_v[qi] @ mem_v.T
        order = np.argsort(-sims)
        gold_id = q["gold"][0]
        gold_idx = id2idx[gold_id]
        gold_rank = int(np.where(order == gold_idx)[0][0]) + 1
        top5 = [
            {"id": mem_ids[k], "score": round(float(sims[k]), 3)}
            for k in order[:5]
        ]
        rows.append({
            "query": q["id"], "text": q["text"], "trap": q["trap_type"],
            "gold": gold_id, "gold_score": round(float(sims[gold_idx]), 3),
            "gold_rank": gold_rank, "top5": top5,
        })

    OUT.write_text(
        json.dumps({"rows": rows}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"已写入: {OUT}\n")
    for r in rows:
        topinfo = "; ".join(f"{t['id']}={t['score']}" for t in r["top5"][:3])
        flag = "  ⚠ gold 非 top1（存在更难排除的干扰 → 陷阱成立）" if r["gold_rank"] > 1 else ""
        print(f"{r['query']}[{r['trap']:<4}] gold={r['gold']} 排第{r['gold_rank']} | "
              f"相似top3: {topinfo}{flag}")


if __name__ == "__main__":
    main()
