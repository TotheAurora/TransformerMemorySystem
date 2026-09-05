# -*- coding: utf-8 -*-
"""M1 sanity / M2 预分析：检验语料陷阱对纯 embedding 的难度（含聚合统计）。

对每个 query，看目标记忆(gold)在相似度排序里排第几；并统计：
- 陷阱类 query 里，gold 排不进第 1（纯向量被更难排除的干扰击败）的数量与比例
  → 这就是 M2 概念层要超越的"基线失败点"。
- 平均最小"安全边际"：gold 分数与最近的非 gold 干扰之差。

结果落盘 data/eval/sanity_embedding_001.json。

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

TRAP_TYPES = {"居所迁移", "偏好反转", "主体区分", "一词多义"}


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
        # 最近的非 gold 干扰及其边际
        non_gold_scores = [float(sims[k]) for k in order if mem_ids[k] != gold_id]
        nearest_distractor = max(non_gold_scores) if non_gold_scores else 0.0
        margin = round(float(sims[gold_idx]) - nearest_distractor, 3)
        top5 = [
            {"id": mem_ids[k], "score": round(float(sims[k]), 3)}
            for k in order[:5]
        ]
        rows.append({
            "query": q["id"], "text": q["text"], "trap": q["trap_type"],
            "gold": gold_id, "gold_rank": gold_rank,
            "nearest_distractor": round(nearest_distractor, 3), "margin": margin,
            "top5": top5,
        })

    # 聚合
    trap_rows = [r for r in rows if r["trap"] in TRAP_TYPES]
    failed = [r for r in trap_rows if r["gold_rank"] > 1]  # 纯向量排错
    margins = [r["margin"] for r in rows]

    OUT.write_text(
        json.dumps({"rows": rows, "aggregate": {
            "total_queries": len(rows),
            "trap_queries": len(trap_rows),
            "trap_failed_gold_not_top1": len(failed),
            "trap_fail_rate": round(len(failed) / len(trap_rows), 3) if trap_rows else None,
            "avg_rank": round(float(np.mean([r["gold_rank"] for r in rows])), 2),
            "gold_in_top1": sum(1 for r in rows if r["gold_rank"] == 1),
        }}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"已写入: {OUT}\n")
    for r in rows:
        flag = "  ⚠ 排错（gold 非 top1）" if r["gold_rank"] > 1 else ""
        top2 = "; ".join(f"{t['id']}={t['score']}" for t in r["top5"][:2])
        print(f"{r['query']}[{r['trap']:<4}] gold={r['gold']} 排第{r['gold_rank']} "
              f"(margin={r['margin']}) top2:{top2}{flag}")

    a = {"total_queries": len(rows), "trap_queries": len(trap_rows),
         "trap_fail": len(failed)}
    print(f"\n==== 聚合 ====")
    print(f"总 query={a['total_queries']}  其中陷阱类={a['trap_queries']}")
    print(f"纯向量在陷阱类里排错(gold非top1)的题数 = {a['trap_fail']} / {a['trap_queries']}")
    print(f"所有 query 平均 gold 排名 = {float(np.mean([r['gold_rank'] for r in rows])):.2f}")


if __name__ == "__main__":
    main()
