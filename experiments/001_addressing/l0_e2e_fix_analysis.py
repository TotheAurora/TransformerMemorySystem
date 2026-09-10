# -*- coding: utf-8 -*-
"""端到端评估修正 + 噪声分解（纯分析,不跑模型）。

★ 发现的 bug：l0_end_to_end.py 的 evaluate() 里
    meta = {m["id"]: (m.get("state"...), m.get("subject"...))}
  用的是**语料 gold 的 state/subject**，而 Qwen 抽出的记忆侧 state(acc .656)/subject
  **从未被使用** → 报告的端到端 0.500 只注入了 concept 噪声，偏乐观。

本脚本用已落盘的抽取结果(A/C 档)重算，做 2x2 噪声分解：
            state/subject=gold      state/subject=AI
  concept=gold     基线(应=1.0)       仅状态噪声
  concept=AI       仅概念噪声(~原报告)   ★真实端到端(更严)

用法: uv run python experiments/001_addressing/l0_e2e_fix_analysis.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SUBJECT_ANSWER_QUERIES = {"Q08", "Q09", "Q10"}


def main() -> None:
    corpus = json.loads((PROJECT_ROOT / "data/synthetic/corpus_personal.json")
                        .read_text(encoding="utf-8"))
    mems, queries = corpus["memories"], corpus["queries"]
    id2i = {m["id"]: i for i, m in enumerate(mems)}

    from tms.embedding.backend import EmbeddingBackend
    be = EmbeddingBackend()
    V = be.normalize(be.encode([m["text"] for m in mems] + [q["text"] for q in queries]))
    mv, qv = V[:len(mems)], V[len(mems):]
    sim_for = {q["id"]: qv[i] @ mv.T for i, q in enumerate(queries)}

    # gold 索引
    pc: dict[str, list[str]] = {c["name"]: [] for c in corpus["concepts"]}
    for c in corpus["concepts"]:
        if c["parent"] is not None:
            pc.setdefault(c["parent"], []).append(c["name"])

    def run(concept_of, state_of, subj_of, qconcept_of, qstate_of, exclude=frozenset()):
        cm: dict[str, list[str]] = {}
        for m in mems:
            c = concept_of(m)
            if c:
                cm.setdefault(c, []).append(m["id"])

        def cands(c):
            out, seen = [], set()
            for x in [c] + pc.get(c, []):
                for mid in cm.get(x, []):
                    if mid not in seen:
                        seen.add(mid); out.append(mid)
            return out

        hit = tot = 0
        empty = 0
        for q in queries:
            if q["id"] in exclude:
                continue
            tot += 1
            qc = qconcept_of(q)
            cand = cands(qc)
            if not cand:
                empty += 1
            tstate = qstate_of(q)
            tsubj = None if tstate is not None else (q.get("target") or {}).get("subject")
            sim = sim_for[q["id"]]

            def key(mid):
                cons = []
                if tstate:
                    cons.append(0 if state_of(mid) == tstate else 1)
                if tsubj:
                    cons.append(0 if subj_of(mid) == tsubj else 1)
                return (*cons, -float(sim[id2i[mid]]))

            o = sorted(cand, key=key)
            if o and o[0] == q["gold"][0]:
                hit += 1
        return round(hit / tot, 3), empty

    for tier in ("A", "C"):
        d = json.loads((PROJECT_ROOT / "data" / "eval" / f"l0_e2e_{tier}.json")
                       .read_text(encoding="utf-8"))
        exm, exq = d["extract_mem"], d["extract_qry"]
        g_con = lambda m: m["concept"]
        g_st = lambda mid: next(m for m in mems if m["id"] == mid).get("state", "current")
        g_su = lambda mid: next(m for m in mems if m["id"] == mid).get("subject", "我")
        a_con = lambda m: exm[m["id"]]["concept"]
        a_st = lambda mid: exm[mid]["state"] or "current"
        a_su = lambda mid: exm[mid]["subject"] or "我"
        g_qc = lambda q: q["concepts"][0]
        a_qc = lambda q: exq[q["id"]]["concept"]

        # query 侧 state：gold 规则下用 target.state；端到端下用 AI 抽的
        def g_qs(q):
            return (q.get("target") or {}).get("state")
        def a_qs(q):
            s = exq[q["id"]]["state"]
            return s if s in ("current", "past") else None

        print(f"\n{'='*70}\n档 {tier}  —  噪声 2x2 分解\n{'='*70}")
        combos = [
            ("concept=gold, state=gold", g_con, g_st, g_su, g_qc, g_qs),
            ("concept=gold, state=AI  ", g_con, a_st, a_su, g_qc, g_qs),
            ("concept=AI,   state=gold", a_con, g_st, g_su, g_qc, g_qs),
            ("concept=AI,   state=AI  ", a_con, a_st, a_su, a_qc, a_qs),
        ]
        for name, c, s, su, qc, qs in combos:
            r18, e18 = run(c, s, su, qc, qs)
            r15, _ = run(c, s, su, qc, qs, exclude=SUBJECT_ANSWER_QUERIES)
            tag = "  <-- 真实端到端" if name.startswith("concept=AI,   state=AI") else ""
            print(f"  {name}  18题={r18:.3f}  15题={r15:.3f}   候选空={e18}{tag}")


if __name__ == "__main__":
    main()
