# -*- coding: utf-8 -*-
"""自洽性分析 —— 检验用户 2026-09-10 的方法论批评。

用户论点（三条）：
  P1 「作息 vs 生活习惯 没有本质区别」——大筐未必是错，只是名字不同
  P2 「query 侧也抽成 生活习惯 就没问题」——真正要的是**两侧一致**，不是"与 gold 一致"
  P3 「小米粥 该贴 小米粥/早餐，为什么是 谷物？」——gold 本身可能是按分类学而非检索需求设计的

本脚本检验 P1/P2：把评估标准从「与 gold 一致」换成「**两侧自洽**」，看结论是否翻转。
（P3 涉及 gold 设计，用数据展示但不下断言。）

用法: uv run python experiments/001_addressing/l0_consistency_analysis.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from l0_end_to_end import canon  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SUBJECT_ANSWER_QUERIES = {"Q08", "Q09", "Q10"}


def main() -> None:
    corpus = json.loads((PROJECT_ROOT / "data/synthetic/corpus_personal.json").read_text(encoding="utf-8"))
    mems, queries = corpus["memories"], corpus["queries"]
    qmap = {q["id"]: q for q in queries}
    vocab = [c["name"] for c in corpus["concepts"]]
    parents = {c["name"] for c in corpus["concepts"] if c["parent"] is None
               and any(x["parent"] == c["name"] for x in corpus["concepts"])}

    from tms.embedding.backend import EmbeddingBackend
    be = EmbeddingBackend()
    V = be.normalize(be.encode([m["text"] for m in mems] + [q["text"] for q in queries]))
    mv, qv = V[:len(mems)], V[len(mems):]
    id2i = {m["id"]: i for i, m in enumerate(mems)}
    sim_for = {q["id"]: qv[i] @ mv.T for i, q in enumerate(queries)}

    for tier in ("A", "C"):
        src = PROJECT_ROOT / "data" / "eval" / f"l0_e2e_{tier}_v1_3cond.json"
        if not src.exists():
            print(f"⚠ 缺 {src.name}")
            continue
        old = json.loads(src.read_text(encoding="utf-8"))
        exm, exq = old["extract_mem"], old["extract_qry"]
        v = vocab if tier == "A" else None
        em = {mid: canon(r.get("concept_raw") or r["concept"], v, parents)[0] for mid, r in exm.items()}
        eq = {qid: canon(r.get("concept_raw") or r["concept"], v, parents)[0] for qid, r in exq.items()}

        print("=" * 78)
        print(f"档 {tier}")
        print("=" * 78)

        # ---- 指标1：与 gold 一致（我原来的口径）----
        mem_acc = sum(1 for m in mems if em[m["id"]] == m["concept"]) / len(mems)
        q_acc = sum(1 for q in queries if eq[q["id"]] == q["concepts"][0]) / len(queries)

        # ---- 指标2：两侧自洽（模型 vs 模型，完全不看 gold）----
        self_ok = 0
        detail = []
        for q in queries:
            gm = q["gold"][0]
            qc = eq[q["id"]]
            mc = em[gm]
            same = (qc == mc)
            # 宽松：子串包含也算"同一轴"
            loose = same or (qc and mc and (qc in mc or mc in qc))
            self_ok += 1 if same else 0
            detail.append({"q": q["id"], "q_concept": qc, "mem_concept": mc,
                           "gold_concept": q["concepts"][0], "self_exact": same, "self_loose": loose})

        exact_n = sum(d["self_exact"] for d in detail)
        loose_n = sum(d["self_loose"] for d in detail)

        # ---- 指标3：自洽时的检索表现 ----
        def recall_under(concept_ok_fn, only_self_consistent=False):
            hit = tot = 0
            for q in queries:
                d = next(x for x in detail if x["q"] == q["id"])
                if only_self_consistent and not d["self_exact"]:
                    continue
                tot += 1
                cm_ = {}
                for m in mems:
                    c = em[m["id"]]
                    if c:
                        cm_.setdefault(c, []).append(m["id"])
                cand = list(cm_.get(eq[q["id"]], []))
                if not cand:
                    cand = [m["id"] for m in mems]   # 回退
                ts = (exq[q["id"]]["state"] if exq[q["id"]]["state"] in ("current", "past") else None)
                if ts is None:
                    ts = (q.get("target") or {}).get("state")
                sim = sim_for[q["id"]]
                o = sorted(cand, key=lambda mid: (0 if ts and em_state[mid] == ts else 1, -float(sim[id2i[mid]])))
                if o and o[0] == q["gold"][0]:
                    hit += 1
            return (hit, tot, round(hit / tot, 3) if tot else None)

        em_state = {m["id"]: (exm[m["id"]]["state"] or "current") for m in mems}
        all_hit, all_tot, all_r = recall_under(None)
        sc_hit, sc_tot, sc_r = recall_under(None, only_self_consistent=True)

        print(f"  ① 与 gold 一致率 : 记忆侧 {mem_acc:.3f}   query侧 {q_acc:.3f}   ← 我原来的口径")
        print(f"  ② 两侧自洽率     : 严格 {exact_n}/{len(queries)}={exact_n/len(queries):.3f}"
              f"   宽松(子串) {loose_n}/{len(queries)}={loose_n/len(queries):.3f}   ← 用户的口径")
        print(f"  ③ 全量 recall@1(含回退) = {all_r}   ({all_hit}/{all_tot})")
        print(f"  ④ **仅自洽题的 recall@1** = {sc_r}   ({sc_hit}/{sc_tot})  ← 自洽时系统能否用对")
        print()
        print("  逐题（q侧概念 / gold记忆的m侧概念 / gold）:")
        for d in detail:
            mark = "自洽" if d["self_exact"] else ("宽松" if d["self_loose"] else "不一致")
            g = qmap[d["q"]]
            print(f"    {d['q']} [{mark:<4}] q侧={d['q_concept']:<10} m侧={d['mem_concept']:<10} "
                  f"gold={d['gold_concept']:<8} | {g['text']}")
        print()


if __name__ == "__main__":
    main()
