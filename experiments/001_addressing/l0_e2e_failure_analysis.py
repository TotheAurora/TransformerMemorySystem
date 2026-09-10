# -*- coding: utf-8 -*-
"""端到端失败归因（纯分析）——回答"失败到底出在记忆侧还是 query 侧，层级能否救回"。

背景：report_004 说"瓶颈在概念抽取"，但未拆分是**哪一侧**的错。
本脚本对每条失败精确判定归属，并测试「若层级遍历真正生效」的可恢复量。

用法: uv run python experiments/001_addressing/l0_e2e_failure_analysis.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    c = json.loads((PROJECT_ROOT / "data/synthetic/corpus_personal.json").read_text(encoding="utf-8"))
    mems = {m["id"]: m for m in c["memories"]}
    qs = {q["id"]: q for q in c["queries"]}
    parent = {x["name"]: x["parent"] for x in c["concepts"]}
    kids: dict[str, list[str]] = {}
    for n, p in parent.items():
        if p:
            kids.setdefault(p, []).append(n)

    def anc(x):
        out, cur = [], parent.get(x)
        while cur:
            out.append(cur); cur = parent.get(cur)
        return out

    def desc(x):
        out, stack = [], [x]
        while stack:
            cur = stack.pop()
            for k in kids.get(cur, []):
                out.append(k); stack.append(k)
        return out

    report = {}
    for tier in ("A", "C"):
        d = json.loads((PROJECT_ROOT / "data" / "eval" / f"l0_e2e_{tier}.json").read_text(encoding="utf-8"))
        exm, exq = d["extract_mem"], d["extract_qry"]
        rows = d["detail"]["③ 全端到端"]["all18"]

        rows_out, blame, recover = [], Counter(), Counter()
        for r in rows:
            if r["hit"]:
                continue
            q = qs[r["q"]]
            gmem = q["gold"][0]
            g_con = mems[gmem]["concept"]          # gold 概念
            q_con = r["concept"]                    # query 侧抽出
            m_con = exm[gmem]["concept"]            # 记忆侧抽出(该 gold 条)
            q_ok = (q_con == g_con)
            m_ok = (m_con == g_con)

            if not q_ok and not m_ok:
                who = "两侧皆错"
            elif not q_ok:
                who = "仅 query 侧错"
            elif not m_ok:
                who = "仅记忆侧错"
            else:
                who = "两侧皆对(候选/排序问题)"
            blame[who] += 1

            # 粒度方向（记忆侧相对 gold，或 query 侧相对 gold）
            def dirn(x):
                if not x or x == g_con:
                    return "—"
                if x in anc(g_con):
                    return "粗(是祖先)"
                if g_con in anc(x):
                    return "细(是后代)"
                if x in desc(g_con):
                    return "粗(是祖先)"
                if g_con in desc(x):
                    return "细(是后代)"
                return "无关"

            # 层级展开可恢复性：从 query 概念上+下展开，再取这些概念下的记忆
            expanded = [q_con] + anc(q_con) + desc(q_con)
            cand = {mid for mid, rec in exm.items() if rec["concept"] in expanded}
            hit_by_tree = gmem in cand
            if hit_by_tree:
                recover["可救回"] += 1
            else:
                recover["不可救回"] += 1

            rows_out.append({"q": r["q"], "trap": r["trap"], "gold_concept": g_con,
                             "query_concept": q_con, "mem_concept": m_con,
                             "query_ok": q_ok, "mem_ok": m_ok, "blame": who,
                             "query_dir": dirn(q_con), "mem_dir": dirn(m_con),
                             "tree_recoverable": hit_by_tree})

        # 父类概念是否被任何 query 使用
        used_parent = [q["id"] for q in c["queries"]
                       if q["concepts"][0] in kids and kids[q["concepts"][0]]]

        report[tier] = {"n_fail": len(rows_out), "blame": dict(blame),
                        "tree_recover": dict(recover), "rows": rows_out,
                        "queries_using_parent_concept": used_parent}
        print(f"\n{'='*74}\n档 {tier} — 失败 {len(rows_out)} 条归因\n{'='*74}")
        for r in rows_out:
            print(f"  {r['q']} gold={r['gold_concept']:<8} "
                  f"q侧={str(r['query_concept']):<10}({r['query_dir']:<11}) "
                  f"m侧={str(r['mem_concept']):<10}({r['mem_dir']:<11}) "
                  f"-> {r['blame']}  {'[层级可救]' if r['tree_recoverable'] else ''}")
        print(f"\n  责任归属: {dict(blame)}")
        print(f"  层级展开可救回: {dict(recover)}")
        print(f"  query 使用父类概念的: {used_parent or '无'}")

    dst = PROJECT_ROOT / "data" / "eval" / "l0_e2e_failure_analysis.json"
    dst.write_text(json.dumps(report, ensure_ascii=False, indent=2), "utf-8")
    print(f"\n[落盘] {dst}")


if __name__ == "__main__":
    main()
