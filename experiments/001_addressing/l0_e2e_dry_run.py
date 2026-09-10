# -*- coding: utf-8 -*-
"""离线预演：真代码 evaluate() + 已存抽取结果(raw, 用新 canon 重新归一化) → 预知 5 条件。

不加载模型。用途：重跑 29 分钟前先确认逻辑与预期，并作为重跑后的对账基准。

用法: uv run python experiments/001_addressing/l0_e2e_dry_run.py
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

    for tier in ("A", "C"):
        old = json.loads((PROJECT_ROOT / "data" / "eval" / f"l0_e2e_{tier}.json").read_text(encoding="utf-8"))
        exm, exq = old["extract_mem"], old["extract_qry"]
        v = vocab if tier == "A" else None

        # 用 raw 按新 canon 重新归一化
        em = {mid: canon(r.get("concept_raw") or r["concept"], v, parents)[0] for mid, r in exm.items()}
        eq = {qid: canon(r.get("concept_raw") or r["concept"], v, parents)[0] for qid, r in exq.items()}

        mem_acc = sum(1 for m in mems if em[m["id"]] == m["concept"]) / len(mems)
        q_acc = sum(1 for q in queries if eq[q["id"]] == q["concepts"][0]) / len(queries)
        print(f"\n{'='*74}\n档 {tier}（离线预演，新 canon）\n{'='*74}")
        print(f"  记忆侧准确={mem_acc:.3f}  query侧准确={q_acc:.3f}  "
              f"共享词={len(set(eq.values()) & set(em.values()))}")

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

        for name, mf, sf, uf, qf, rule in [
            ("① 全gold",            g_con, g_st, g_su, qsrc(False),      "gold"),
            ("② 仅state/subject AI", g_con, a_st, a_su, qsrc(False),      "gold"),
            ("③ 仅concept AI",       a_con, g_st, g_su, qsrc(False),      "gold"),
            ("④ 全端到端",           a_con, a_st, a_su, qsrc(True),       "e2e"),
            ("⑤ ④+候选空回退",       a_con, a_st, a_su, qsrc(True, True),  "e2e"),
        ]:
            r18 = evaluate(corpus, mf, qf, rule, id2i, state_of=sf, subject_of=uf)
            r15 = evaluate(corpus, mf, qf, rule, id2i, exclude=SUBJECT_ANSWER_QUERIES,
                           state_of=sf, subject_of=uf)
            print(f"  {name:<20} 18题={r18['recall1']:.3f}  15题={r15['recall1']:.3f}"
                  f"   候选空={sum(1 for r in r18['rows'] if r['cand']==0)}")


if __name__ == "__main__":
    main()
