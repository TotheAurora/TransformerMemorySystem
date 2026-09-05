# -*- coding: utf-8 -*-
"""M3：在概念寻址之上加"EMO 元数据优先"的选择，验证能否救回纯向量错题。

动机（M2 结论）：概念层把候选缩到平均 ~1.6 条、gold 全命中；但"候选内挑当前值"
靠相似度会选到"过去值"（偏好反转），或分不清主体。M3 引入每条记忆的 EMO 元数据
（state: current/past、subject、时间），候选内按 query 解析出的目标约束
（"现在还…吗"→current；"和谁…"→对应主体）优先，而非按相似度。

边界（诚实标注，同 M2 的 gold-注入延伸）：query 的目标约束(目标状态/主体)由语料
显式给出——代表"理想化的 query 解析(L0/L4)"结果，隔离解析噪声，只测选择机制本身。

跑法：uv run python experiments/001_addressing/run_addressing_state.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from tms.embedding.backend import EmbeddingBackend

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data" / "synthetic" / "corpus_001.json"
OUT = ROOT / "data" / "eval" / "addressing_state_001.json"

# ---- EMO 元数据（由记忆语义给出）----
PAST_IDS = {"M01", "M03", "M05", "M07", "M09"}          # 已不是当前事实
SUBJECT_OTHER = {"M18": "弟弟", "M19": "我", "M20": "我", "M21": "朋友"}  # 其余=我

# query 的目标约束：仅给需要"分辨状态/主体"的题；其余留给相似度（本就是对的）
TARGET = {
    "Q01": {"state": "current"}, "Q02": {"state": "current"},
    "Q03": {"state": "current"}, "Q04": {"state": "current"},
    "Q05": {"state": "current"},
    "Q10": {"subject": "弟弟"}, "Q11": {"subject": "朋友"},
}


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


def state_subject(mid: str, order_idx: int):
    state = "past" if mid in PAST_IDS else "current"
    subject = SUBJECT_OTHER.get(mid, "我")
    return state, subject


def main() -> None:
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    mems = corpus["memories"]
    queries = corpus["queries"]
    mem_ids = [m["id"] for m in mems]
    cm, pc = build_indices(corpus)

    backend = EmbeddingBackend()
    all_texts = [m["text"] for m in mems] + [q["text"] for q in queries]
    V = backend.normalize(backend.encode(all_texts))
    mem_v, query_v = V[: len(mems)], V[len(mems):]
    id2i = {mid: i for i, mid in enumerate(mem_ids)}
    order_idx = {mid: i for i, mid in enumerate(mem_ids)}  # 作为时间次序

    rows = []
    for qi, q in enumerate(queries):
        gold = q["gold"][0]
        sims = query_v[qi] @ mem_v.T
        # 基线：纯向量 top1
        gold_rank_pure = int(np.where(np.argsort(-sims) == id2i[gold])[0][0]) + 1
        pure_top1 = 1 if gold_rank_pure == 1 else 0

        cand = concept_candidates(q, cm, pc, hop=1)
        target = TARGET.get(q["id"], {})
        # 候选内排序：先满足目标约束(状态/主体)，再按相似度
        def _key(mid):
            st, sub = state_subject(mid, order_idx[mid])
            cons = []
            if "state" in target:
                cons.append(0 if st == target["state"] else 1)
            if "subject" in target:
                cons.append(0 if sub == target["subject"] else 1)
            sim = float(sims[id2i[mid]])
            return (*cons, -sim)  # 约束优先，同约束内按相似度降序
        ordered = sorted(cand, key=_key)
        state_top1 = 1 if (ordered and ordered[0] == gold) else 0
        gold_rank_state = ordered.index(gold) + 1 if gold in ordered else None

        rows.append({
            "query": q["id"], "trap": q["trap_type"], "target": target,
            "pure_top1": pure_top1, "candidates": cand,
            "state_ordered_top1": ordered[:1],
            "state_top1_hit": state_top1, "state_gold_rank": gold_rank_state,
        })

    pure_r1 = round(sum(r["pure_top1"] for r in rows) / len(rows), 3)
    state_r1 = round(sum(r["state_top1_hit"] for r in rows) / len(rows), 3)

    OUT.write_text(json.dumps(
        {"rows": rows, "pure_recall_top1": pure_r1,
         "state_recall_top1": state_r1}, ensure_ascii=False, indent=2),
        encoding="utf-8")

    print(f"{'query':<6}{'trap':<6}{'target':<16}{'纯向量@1':<8}{'状态选择@1':<10}{'状态rank'}")
    for r in rows:
        print(f"{r['query']:<6}{r['trap']:<6}{str(r['target']):<16}"
              f"{'是' if r['pure_top1'] else '否':<8}"
              f"{'是' if r['state_top1_hit'] else '否':<10}{r['state_gold_rank']}")
    print("\n==== 聚合 ====")
    print(f"纯向量  recall@1 = {pure_r1}")
    print(f"+EMO状态选择 recall@1 = {state_r1}   (变化 {round(state_r1 - pure_r1, 3):+.3f})")


if __name__ == "__main__":
    main()
