# -*- coding: utf-8 -*-
"""真代码自检：直接调用 l0_end_to_end.evaluate()，验证全 gold 条件 = 1.000。

这是关键 sanity check —— 若真代码算不出 1.0，重跑 29 分钟就是白费。
不加载模型（用 gold 作 concept/state 来源）。

用法: uv run python experiments/001_addressing/l0_e2e_selftest.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402
from l0_end_to_end import evaluate  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SUBJECT_ANSWER_QUERIES = {"Q08", "Q09", "Q10"}


def main() -> None:
    corpus = json.loads((PROJECT_ROOT / "data/synthetic/corpus_personal.json").read_text(encoding="utf-8"))
    mems, queries = corpus["memories"], corpus["queries"]
    id2i = {m["id"]: i for i, m in enumerate(mems)}

    from tms.embedding.backend import EmbeddingBackend
    be = EmbeddingBackend()
    V = be.normalize(be.encode([m["text"] for m in mems] + [q["text"] for q in queries]))
    mv, qv = V[:len(mems)], V[len(mems):]
    sim_for = {q["id"]: qv[i] @ mv.T for i, q in enumerate(queries)}

    # 全 gold：概念/状态/主体都取语料真值
    g_con = lambda m: m["concept"]
    g_st = lambda m: m.get("state", "current")
    g_su = lambda m: m.get("subject", "我")
    gold_qry = {
        "concept": lambda q: q["concepts"][0],
        "state": lambda q: None,          # rule='gold' 时由 target.state 提供
        "sims": lambda q: sim_for[q["id"]],
        "fallback": False,
    }

    full = evaluate(corpus, g_con, gold_qry, "gold", id2i, state_of=g_st, subject_of=g_su)
    excl = evaluate(corpus, g_con, gold_qry, "gold", id2i, exclude=SUBJECT_ANSWER_QUERIES,
                    state_of=g_st, subject_of=g_su)
    print(f"[全 gold] 18题 recall@1 = {full['recall1']:.3f}   15题 = {excl['recall1']:.3f}")
    print(f"          候选空 = {sum(1 for r in full['rows'] if r['cand']==0)}    "
          f"排序错 = {sum(1 for r in full['rows'] if r['cand']>0 and not r['hit'])}")
    if full["recall1"] == 1.0:
        print("  ✅ 自检通过：真代码全 gold = 1.0（与 report_001 一致）")
    else:
        print("  ❌ 自检失败：全 gold 应 = 1.0，实为", full["recall1"])
        for r in full["rows"]:
            if not r["hit"]:
                print("     失败:", r)

    # 仅 state AI（concept 用 gold）—— 验证 2x2 的 state 分支能跑
    r = evaluate(corpus, g_con, gold_qry, "gold", id2i,
                 state_of=lambda m: "past", subject_of=g_su)   # 故意全判 past
    print(f"\n[对照·state 全判 past] recall@1 = {r['recall1']:.3f}  (应明显 < 1.0)")


if __name__ == "__main__":
    main()
