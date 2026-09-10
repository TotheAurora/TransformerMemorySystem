# -*- coding: utf-8 -*-
"""字面 vs 语义：检验用户 2026-09-10 的核心批评。

用户批评（三条）：
  P1 「作息 vs 生活习惯 没有本质区别」→ 不一致≠错
  P2 「query 也抽成 生活习惯 就没问题」→ 关键是两侧**一致**，不是符合 gold
  P3 「一个 memory unit 不只连一个概念」→ 小米粥 该贴 [小米粥,早餐]，而非 谷物

本脚本把 A 档 9 条「不一致」按语义人工分类（判据写死在表中，可审计）：
  same_axis  同一根语义轴，只是叫法不同（作息/生活习惯）→ **不是错**，是词汇漂移
  hyponym    一侧是另一侧的具体化（运动/篮球）→ 层级可解
  hypernym   一侧是另一侧的泛化（运动习惯/游泳）→ 层级可解
  genuine    真正的语义错误（苹果公司/水果 = 词义混淆）
  abstain    一侧弃权(any/空) → 不是错，是不知道

用法: uv run python experiments/001_addressing/l0_semantic_vs_lexical.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# ★ 人工判定表（可审计）：A 档 9 条不一致的语义归类
# 判据：两侧标签指向的记忆集合是否有实质重叠 / 是否是同一根取值轴
CLASSIFY = {
    "Q03": ("genuine",  "甜食 vs 咖啡：'咖啡加糖'谈的是加糖习惯，与'甜食'轴不同（且 gold=咖啡）"),
    "Q05": ("same_axis", "作息 vs 生活习惯：**同一根轴**（睡眠作息）——用户 P1 的典型例"),
    "Q06": ("hypernym", "运动习惯 vs 游泳：游泳⊂运动习惯，层级可解"),
    "Q07": ("same_axis", "读书习惯 vs 书籍：**同一根轴**（阅读）——用户 P1 的典型例"),
    "Q08": ("hypernym", "篮球 vs 运动：篮球⊂运动，层级可解（且是记忆侧抽粗）"),
    "Q10": ("abstain",  "query 侧弃权(any)，记忆侧正确(钢琴)"),
    "Q11": ("genuine",  "苹果公司 vs 水果：**词义混淆**，真错"),
    "Q13": ("genuine",  "编程 vs 数学：真错（问句'什么竞赛'确实模糊）"),
    "Q15": ("abstain",  "query 侧弃权(any)，记忆侧抽成'学习'"),
}


def main() -> None:
    corpus = json.loads((PROJECT_ROOT / "data/synthetic/corpus_personal.json").read_text(encoding="utf-8"))
    qmap = {q["id"]: q for q in corpus["queries"]}

    for tier in ("A", "C"):
        d = json.loads((PROJECT_ROOT / "data" / "eval" / f"l0_e2e_{tier}.json").read_text(encoding="utf-8"))
        rows = d["detail"]["④ 全端到端"]["all18"]
        print("=" * 78)
        print(f"档 {tier}")
        print("=" * 78)
        if tier == "A":
            cats = Counter()
            for r in rows:
                if r["q"] not in CLASSIFY:
                    continue
                cat, why = CLASSIFY[r["q"]]
                cats[cat] += 1
                print(f"  {r['q']} [{cat:<9}] {why}")
            print(f"\n  归类统计（9 条不一致）: {dict(cats)}")
            not_error = cats["same_axis"] + cats["hypernym"] + cats["abstain"]
            print(f"  ★ 非真错（词汇漂移/层级/弃权） = {not_error}/9 = {not_error/9:.0%}")
            print(f"  ★ 真语义错 = {cats['genuine']}/9 = {cats['genuine']/9:.0%}")
        print()


if __name__ == "__main__":
    main()
