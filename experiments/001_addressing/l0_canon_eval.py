# -*- coding: utf-8 -*-
"""归一化规则离线评估（不跑模型）——用已存的抽取结果，比较旧/新 canon 的影响。

背景：旧 canon 有「标签包含词表词」规则，把 raw'生活习惯' 吸到父类'生活'
(gold 实为'作息') → 归一化自己制造错误。本轮拟改为:
  新A: exact + 唯一 covered_by(词表词包含标签)
  新B: exact + covered_by + contains(仅当命中的词表词是**叶子**,即无子概念)
        —— 更保守地保留 contains 的有用部分

用法: uv run python experiments/001_addressing/l0_canon_eval.py
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PUNCT = "。．.，,、；;：:！!？?\"'“”‘’（）()[]【】{} \t\n"


def canon(label, vocab, children, mode):
    s = str(label or "").strip().strip(PUNCT)
    if not s:
        return ""
    if vocab is None:
        return s
    if s in vocab:
        return s
    if mode == "old":
        inside = [v for v in vocab if v in s]
        if inside:
            return max(inside, key=len)
    else:
        if mode == "B":
            inside = [v for v in vocab if v in s and not children.get(v)]
            if inside:
                return max(inside, key=len)
    covered = [v for v in vocab if s in v]
    if len(covered) == 1:
        return covered[0]
    return s


def main() -> None:
    c = json.loads((PROJECT_ROOT / "data/synthetic/corpus_personal.json").read_text(encoding="utf-8"))
    mems = {m["id"]: m for m in c["memories"]}
    qs = {q["id"]: q for q in c["queries"]}
    vocab = [x["name"] for x in c["concepts"]]
    children: dict[str, list[str]] = {}
    for x in c["concepts"]:
        if x["parent"]:
            children.setdefault(x["parent"], []).append(x["name"])

    for tier in ("A", "C"):
        d = json.loads((PROJECT_ROOT / "data" / "eval" / f"l0_e2e_{tier}.json").read_text(encoding="utf-8"))
        exm, exq = d["extract_mem"], d["extract_qry"]
        v = vocab if tier == "A" else None
        print(f"\n{'='*72}\n档 {tier}\n{'='*72}")
        for mode in ("old", "A", "B"):
            mem_ok = sum(1 for mid, r in exm.items()
                         if canon(r.get("concept_raw") or r["concept"], v, children, mode) == mems[mid]["concept"])
            q_ok = sum(1 for qid, r in exq.items()
                       if canon(r.get("concept_raw") or r["concept"], v, children, mode) == qs[qid]["concepts"][0])
            print(f"  canon={mode:<4} 记忆侧准确 {mem_ok}/32={mem_ok/32:.3f}   "
                  f"query侧准确 {q_ok}/18={q_ok/18:.3f}")
        # 展示差异样本
        print("  差异样本(old vs B):")
        n = 0
        for mid, r in exm.items():
            raw = r.get("concept_raw") or r["concept"]
            o = canon(raw, v, children, "old")
            b = canon(raw, v, children, "B")
            if o != b:
                n += 1
                print(f"    {mid} raw={raw:<12} old={o:<10} B={b:<10} gold={mems[mid]['concept']}")
        if n == 0:
            print("    (无差异)")


if __name__ == "__main__":
    main()
