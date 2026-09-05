# -*- coding: utf-8 -*-
"""通用寻址评估（M2 纯向量 / M3+ 概念 + EMO 元数据(state/subject/user) 优先）。

用法：uv run python experiments/001_addressing/run_eval_generic.py <语料.json>
语料带元数据：memory.state(current/past)、memory.subject、memory.user、query.target。

产出：pure recall@1 vs state recall@1（概念定位后按 target 的 state/subject/user 约束排序）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from tms.embedding.backend import EmbeddingBackend

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / "data" / "synthetic" / "corpus_001.json"


def build_indices(corpus: dict):
    concept_mems: dict[str, list[str]] = {}
    for m in corpus["memories"]:
        concept_mems.setdefault(m["concept"], []).append(m["id"])
    parent_children: dict[str, list[str]] = {c["name"]: [] for c in corpus["concepts"]}
    for c in corpus["concepts"]:
        if c["parent"] is not None:
            parent_children.setdefault(c["parent"], []).append(c["name"])
    return concept_mems, parent_children


def concept_candidates(q: dict, cm, pc, hop=1) -> list[str]:
    out, seen = [], set()
    frontier = list(q["concepts"])
    for _ in range(hop):
        nxt = []
        for c in frontier:
            for mid in cm.get(c, []):
                if mid not in seen:
                    seen.add(mid); out.append(mid)
            nxt.extend(pc.get(c, []))
        frontier = nxt
    return out


def main() -> None:
    corpus_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
    mems = corpus["memories"]
    queries = corpus["queries"]
    mem_ids = [m["id"] for m in mems]

    def meta(mid):
        for m in mems:
            if m["id"] == mid:
                return (m.get("state", "current"), m.get("subject", "我"),
                        m.get("user", "我"))
        return "current", "我", "我"

    cm, pc = build_indices(corpus)
    backend = EmbeddingBackend()
    all_texts = [m["text"] for m in mems] + [q["text"] for q in queries]
    V = backend.normalize(backend.encode(all_texts))
    mem_v, query_v = V[: len(mems)], V[len(mems):]
    id2i = {mid: i for i, mid in enumerate(mem_ids)}

    rows = []
    for qi, q in enumerate(queries):
        gold = q["gold"][0]
        sims = query_v[qi] @ mem_v.T
        gold_rank_pure = int(np.where(np.argsort(-sims) == id2i[gold])[0][0]) + 1
        pure_top1 = 1 if gold_rank_pure == 1 else 0

        cand = concept_candidates(q, cm, pc, hop=1)
        target = q.get("target", {})

        def _key(mid):
            state, subject, user = meta(mid)
            cons = []
            if target.get("state"):
                cons.append(0 if state == target["state"] else 1)
            if target.get("subject"):
                cons.append(0 if subject == target["subject"] else 1)
            if target.get("user"):
                cons.append(0 if user == target["user"] else 1)
            return (*cons, -float(sims[id2i[mid]]))

        ordered = sorted(cand, key=_key)
        state_top1 = 1 if (ordered and ordered[0] == gold) else 0
        rows.append({
            "query": q["id"], "trap": q.get("trap_type", ""),
            "target": target, "pure_top1": pure_top1,
            "state_top1": state_top1, "cand": len(cand),
            "state_gold_rank": ordered.index(gold) + 1 if gold in ordered else None,
        })

    n = len(rows)
    pure_r1 = round(sum(r["pure_top1"] for r in rows) / n, 3)
    state_r1 = round(sum(r["state_top1"] for r in rows) / n, 3)
    trap_keys = {"居所迁移", "偏好反转", "主体区分", "一词多义"}
    trap = [r for r in rows if r["trap"] in trap_keys]
    pure_trap = round(sum(r["pure_top1"] for r in trap) / len(trap), 3) if trap else None
    state_trap = round(sum(r["state_top1"] for r in trap) / len(trap), 3) if trap else None

    out = ROOT / "data" / "eval" / f"addressing_{corpus_path.stem}.json"
    out.write_text(json.dumps(
        {"corpus": corpus_path.stem, "rows": rows,
         "pure_recall_top1": pure_r1, "state_recall_top1": state_r1,
         "pure_trap_recall_top1": pure_trap, "state_trap_recall_top1": state_trap},
        ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"语料: {corpus_path.stem}   记忆={len(mems)}  query={n}\n")
    for r in rows:
        print(f"{r['query']} [{r['trap']:<4}] target={str(r['target']):<28} "
              f"纯向量@1={'是' if r['pure_top1'] else '否'}  EMO状态@1={'是' if r['state_top1'] else '否'}")
    print("\n==== 聚合 ====")
    print(f"全部  纯向量 recall@1 = {pure_r1}   |   +EMO状态 = {state_r1}")
    if trap:
        print(f"陷阱类 纯向量 recall@1 = {pure_trap}   |   +EMO状态 = {state_trap}")
    print(f"\n已写入: {out}")


if __name__ == "__main__":
    main()
