# -*- coding: utf-8 -*-
"""M2：三种寻址方式的对照（Q2，gold-注入前提）。

比较三种"给定 query 找该召回的候选记忆"的方式：
  1) 纯向量  ：query 文本 → embedding → 全库按余弦取 topk
  2) 概念寻址：query 的目标概念(gold 注入) → 概念及其子概念下的记忆作为候选
  3) 混合    ：先用概念圈定候选，再用向量在候选内排序（concept 过滤 + vector 排序）

指标：
  - recall@k：gold 是否进入返回的 topk
  - concept：gold 是否进入候选、候选平均大小（体现稀疏/噪声）
  - 并诚实报告局限：本阶段未引入"时间/当前状态选择"机制——
    偏好反转题里"过去值"与"当前值"同属一个概念，选哪个需靠状态机制(下一里程碑)。

跑法：uv run python experiments/001_addressing/run_addressing.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from tms.embedding.backend import EmbeddingBackend

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data" / "synthetic" / "corpus_001.json"
OUT = ROOT / "data" / "eval" / "addressing_001.json"


def build_indices(corpus: dict):
    """概念 → 记忆列表；父子关系。"""
    concept_mems: dict[str, list[str]] = {}
    for m in corpus["memories"]:
        concept_mems.setdefault(m["concept"], []).append(m["id"])
    parent_children: dict[str, list[str]] = {}
    for c in corpus["concepts"]:
        parent_children.setdefault(c["name"], [])  # 确保叶子也有空列表
    for c in corpus["concepts"]:
        if c["parent"] is not None:
            parent_children.setdefault(c["parent"], []).append(c["name"])
    return concept_mems, parent_children


def concept_candidates(q: dict, concept_mems, parent_children, hop: int = 1) -> list[str]:
    """从 query 的目标概念出发，取自身 + 向下 hop 层子概念的记忆（保持记忆序）。"""
    out: list[str] = []
    seen: set[str] = set()
    frontier = list(q["concepts"])
    for _ in range(hop):
        nxt: list[str] = []
        for c in frontier:
            for mid in concept_mems.get(c, []):
                if mid not in seen:
                    seen.add(mid)
                    out.append(mid)
            nxt.extend(parent_children.get(c, []))
        frontier = nxt
    return out


def topk_ids(sims: np.ndarray, ids: list[str], k: int) -> list[str]:
    order = np.argsort(-sims)
    return [ids[i] for i in order[:k]]


def main() -> None:
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    mems = corpus["memories"]
    queries = corpus["queries"]
    mem_ids = [m["id"] for m in mems]

    concept_mems, parent_children = build_indices(corpus)

    backend = EmbeddingBackend()
    all_texts = [m["text"] for m in mems] + [q["text"] for q in queries]
    V = backend.normalize(backend.encode(all_texts))
    mem_v, query_v = V[: len(mems)], V[len(mems):]
    id2idx = {mid: i for i, mid in enumerate(mem_ids)}

    rows = []
    for qi, q in enumerate(queries):
        gold = q["gold"][0]
        sims = query_v[qi] @ mem_v.T
        # 1) 纯向量
        gold_rank_pure = int(np.where(
            np.argsort(-sims) == id2idx[gold])[0][0]) + 1
        pure_t1 = 1 if gold_rank_pure == 1 else 0
        pure_t3 = 1 if gold_rank_pure <= 3 else 0
        # 2) 概念寻址
        cand = concept_candidates(q, concept_mems, parent_children, hop=1)
        concept_hit = 1 if gold in cand else 0
        # 3) 混合：概念候选内用向量排序，取 top1
        hybrid_rank = None
        if gold in cand:
            sub_sims = np.array([sims[id2idx[mid]] for mid in cand])
            order = np.argsort(-sub_sims)
            hybrid_rank = int(np.where(order == cand.index(gold))[0][0]) + 1
        rows.append({
            "query": q["id"], "trap": q["trap_type"], "gold": gold,
            "pure_top1_hit": pure_t1, "pure_top3_hit": pure_t3,
            "pure_gold_rank": gold_rank_pure,
            "concept_hit": concept_hit, "concept_candidates": len(cand),
            "hybrid_rank": hybrid_rank,  # gold 在概念候选内的向量排序名次
        })

    # 聚合
    def agg(pred):
        vals = [r[pred] for r in rows if r[pred] is not None]
        return round(sum(vals) / len(vals), 3) if vals else None

    summary = {
        "pure_recall_top1": agg("pure_top1_hit"),
        "pure_recall_top3": agg("pure_top3_hit"),
        "concept_hit_rate": agg("concept_hit"),
        "concept_avg_candidates": round(
            float(np.mean([r["concept_candidates"] for r in rows])), 2),
        "hybrid_top1_rate": agg("hybrid_rank") is not None and round(
            sum(1 for r in rows if r["hybrid_rank"] == 1) / len(rows), 3),
    }
    OUT.write_text(json.dumps(
        {"rows": rows, "summary": summary}, ensure_ascii=False, indent=2),
        encoding="utf-8")

    print("逐 query 结果：")
    print(f"{'query':<6}{'trap':<6}{'纯向量rank':<9}{'纯@1':<5}{'概念命中':<6}"
          f"{'候选数':<6}{'混合rank'}")
    for r in rows:
        hr = r["hybrid_rank"] if r["hybrid_rank"] is not None else "×"
        print(f"{r['query']:<6}{r['trap']:<6}{r['pure_gold_rank']:<9}"
              f"{'是' if r['pure_top1_hit'] else '否':<5}"
              f"{'是' if r['concept_hit'] else '否':<6}"
              f"{r['concept_candidates']:<6}{hr}")
    print("\n==== 聚合 ====")
    print(f"纯向量 recall@1 = {summary['pure_recall_top1']}  "
          f"recall@3 = {summary['pure_recall_top3']}")
    print(f"概念寻址 gold 命中率 = {summary['concept_hit_rate']}  "
          f"平均候选数 = {summary['concept_avg_candidates']}")
    print(f"混合(概念圈定+向量排序) gold 在 top1 比例 = {summary['hybrid_top1_rate']}")
    print("\n局限说明：本阶段未引入'当前状态选择'——偏好反转里过去值与当前值同属一")
    print("个概念，混合排序仍按相似度，故可能排到'过去值'；区分二者需状态/时间机制。")


if __name__ == "__main__":
    main()
