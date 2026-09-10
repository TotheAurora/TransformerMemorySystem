# -*- coding: utf-8 -*-
"""回退策略到底有没有意义 —— 分解概念层的「独特贡献」与「伤害」。

用户质疑：「回退了，那概念层还有意义吗？」
正确答法不是辩护，而是算三个数：
  1. 回退率      = 候选空的题占比（= 概念层失效率）
  2. 独特贡献    = 概念层对、但纯向量错的题（向量给不了的）
  3. 伤害        = 纯向量对、但概念层错的题（概念层新增的失败）
  净贡献 = 独特贡献 - 伤害。若 ≤ 0，概念层在此数据上无意义。

数据来源：v1_3cond 备份中的**模型原始抽取**（extract_mem/extract_qry），
用真代码 evaluate() 重算（旧文件里的评估逻辑有 bug，不可直接用）。

用法: uv run python experiments/001_addressing/l0_fallback_worth_analysis.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from l0_end_to_end import canon, evaluate  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SUBJECT_ANSWER_QUERIES = {"Q08", "Q09", "Q10"}


def main() -> None:
    corpus = json.loads((PROJECT_ROOT / "data/synthetic/corpus_personal.json").read_text(encoding="utf-8"))
    mems, queries = corpus["memories"], corpus["queries"]
    vocab = [c["name"] for c in corpus["concepts"]]
    parents = {c["name"] for c in corpus["concepts"] if c["parent"] is None
               and any(x["parent"] == c["name"] for x in corpus["concepts"])}
    id2i = {m["id"]: i for i, m in enumerate(mems)}

    from tms.embedding.backend import EmbeddingBackend
    be = EmbeddingBackend()
    V = be.normalize(be.encode([m["text"] for m in mems] + [q["text"] for q in queries]))
    mv, qv = V[:len(mems)], V[len(mems):]
    sim_for = {q["id"]: qv[i] @ mv.T for i, q in enumerate(queries)}

    pure = json.loads((PROJECT_ROOT / "data/eval/addressing_corpus_personal.json").read_text(encoding="utf-8"))
    pure_hit = {r["query"]: bool(r["pure_top1"]) for r in pure["rows"]}
    n_pure = sum(pure_hit.values())
    print(f"纯向量基线 recall@1 = {n_pure}/{len(queries)} = {n_pure/len(queries):.3f}\n")

    for tier in ("A", "C"):
        src = PROJECT_ROOT / "data" / "eval" / f"l0_e2e_{tier}_v1_3cond.json"
        if not src.exists():
            print(f"⚠ 缺 {src.name}，跳过")
            continue
        old = json.loads(src.read_text(encoding="utf-8"))
        exm, exq = old["extract_mem"], old["extract_qry"]
        v = vocab if tier == "A" else None

        em = {mid: canon(r.get("concept_raw") or r["concept"], v, parents)[0] for mid, r in exm.items()}
        eq = {qid: canon(r.get("concept_raw") or r["concept"], v, parents)[0] for qid, r in exq.items()}

        g_con = lambda m: m["concept"]
        g_st = lambda m: m.get("state", "current")
        g_su = lambda m: m.get("subject", "我")
        a_con = lambda m: em[m["id"]]
        a_st = lambda m: exm[m["id"]]["state"] or "current"
        a_su = lambda m: exm[m["id"]]["subject"] or "我"

        def qsrc(use_ai, fb=False):
            return {
                "concept": (lambda q: eq[q["id"]]) if use_ai else (lambda q: q["concepts"][0]),
                "state": (lambda q: (exq[q["id"]]["state"]
                                     if exq[q["id"]]["state"] in ("current", "past") else None)) if use_ai
                         else (lambda q: None),
                "sims": lambda q: sim_for[q["id"]],
                "fallback": fb,
            }

        e2e = evaluate(corpus, a_con, qsrc(True), "e2e", id2i, state_of=a_st, subject_of=a_su)
        fb = evaluate(corpus, a_con, qsrc(True, True), "e2e", id2i, state_of=a_st, subject_of=a_su)
        gold_state_only = evaluate(corpus, g_con, qsrc(False), "gold", id2i,
                                   state_of=a_st, subject_of=a_su)

        hit = {r["q"]: r["hit"] for r in e2e["rows"]}
        cand = {r["q"]: r["cand"] for r in e2e["rows"]}
        fbh = {r["q"]: r["hit"] for r in fb["rows"]}

        n = len(hit)
        empty = [q for q in hit if cand[q] == 0]
        saved = [q for q in empty if pure_hit.get(q)]
        not_saved = [q for q in empty if not pure_hit.get(q)]
        concept_ok = [q for q in hit if hit[q] and cand[q] > 0]
        unique = [q for q in hit if fbh[q] and not pure_hit.get(q)]
        harm = [q for q in hit if not fbh[q] and pure_hit.get(q)]

        print("=" * 74)
        print(f"档 {tier}")
        print("=" * 74)
        print(f"  端到端(无回退) {sum(hit.values())}/{n} = {sum(hit.values())/n:.3f}"
              f"   端到端(有回退) {sum(fbh.values())}/{n} = {sum(fbh.values())/n:.3f}"
              f"   纯向量 {n_pure}/{n} = {n_pure/n:.3f}")
        print(f"  ★ 回退率(概念候选空) = {len(empty)}/{n} = {len(empty)/n:.1%}   ← 概念层失效率")
        print(f"     ├─ 回退救回(向量命中) {len(saved)}   {saved}")
        print(f"     └─ 回退也救不回        {len(not_saved)}   {not_saved}")
        print(f"  概念层独力成功(候选非空且命中) = {len(concept_ok)}   {concept_ok}")
        print(f"  ★ 独特贡献(回退系统对 & 纯向量错) = {len(unique)}   {unique}")
        print(f"  ★ 伤害(回退系统错 & 纯向量对)     = {len(harm)}   {harm}")
        print(f"  → 净贡献 = {len(unique)} - {len(harm)} = {len(unique)-len(harm)}")
        print(f"  [敏感性] 若 concept 抽取完美(仅剩 state 噪声) → "
              f"{gold_state_only['recall1']:.3f}")
        print()


if __name__ == "__main__":
    main()
