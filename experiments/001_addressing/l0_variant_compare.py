# -*- coding: utf-8 -*-
"""L0 提示词变体对比:基线 vs v1(扩充负例) vs v2(schema 约束) vs v3(两遍自细化)。

★ 度量陷阱(必须先读):
  v1/v2/v3 的提示词里都点名禁止了'常做的事/习惯/生活习惯'等大筐词,所以
  "大筐率"本身是可被指令遵循刷分的——模型只要换个新筐词(如'睡眠习惯''日常行为')
  就能让该指标变好,而本质问题(粒度过粗)未解决。故本脚本以**不可刷分**指标为主:

  主指标:
    1. 严格命中   : pred 标签与 gold 完全一致 —— 客观,不依赖我对"筐"的定义
    2. 标签集中度 : top1/top3 占比 —— 若非大筐被新筐替代,集中度不会改善
    3. 标签种类数 : 输出里不同 concept 的个数
    4. 新筐检测   : 以任意"筐类后缀"结尾的标签占比(习惯/事/方式/生活/状况/偏好/爱好…)
                    ——捕捉"换汤不换药"
  辅助(有偏,仅供参考):
    5. 禁用词占比 : 落在 v1 禁用清单内的比例(可刷分)
    6. 平均标签字数 : 更具体的轴名通常更长

  召回/精确率仍以"严格命中"为准(下界);"可定位轴"需人工配对,只对最优变体做一轮。

用法:uv run python experiments/001_addressing/l0_variant_compare.py
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# v1 明令禁止的大筐词(可刷分,仅作辅助观察)
BANNED = {"常做的事", "习惯", "生活习惯", "生活方式", "爱好", "身体状况",
          "饮食", "运动", "娱乐", "学习经历", "教育", "感受"}

# "筐类后缀":用于检测"换汤不换药"——即使不说'习惯',说'睡眠习惯'仍是筐
UMBRELLA_SUFFIX = ("习惯", "的事", "方式", "生活", "状况", "偏好", "爱好",
                   "活动", "经历", "行为", "情况", "方面", "相关", "类")


def load(p: Path):
    return json.loads(p.read_text("utf-8"))


def is_umbrellaish(label: str) -> bool:
    s = str(label).strip()
    if s in BANNED:
        return True
    return any(s.endswith(suf) for suf in UMBRELLA_SUFFIX)


def stats(results: list, gold: dict) -> dict:
    labels, exact, n_gold = [], 0, 0
    per_scen_exact = []
    for r in results:
        sid = r["id"]
        if sid not in gold:
            continue
        g = [u["concept"] for u in gold[sid]["gold"]]
        n_gold += len(g)
        p = [u.get("concept") for u in (r["units"] or [])]
        labels += [str(x).strip() for x in p]
        gc, pc = Counter(g), Counter(str(x).strip() for x in p)
        hit = sum(min(gc[k], pc[k]) for k in gc)
        exact += hit
        per_scen_exact.append((sid, hit, len(g)))
    n = len(labels) or 1
    freq = Counter(labels).most_common()
    return {
        "n_pred_units": len(labels),
        "n_gold_units": n_gold,
        "exact_hit": exact,
        "exact_recall": round(exact / n_gold, 3) if n_gold else None,
        "distinct_labels": len(set(labels)),
        "top1_share": round(freq[0][1] / n, 3) if freq else None,
        "top3_share": round(sum(c for _, c in freq[:3]) / n, 3) if freq else None,
        "umbrellaish_rate": round(sum(1 for x in labels if is_umbrellaish(x)) / n, 3),
        "banned_rate": round(sum(1 for x in labels if x in BANNED) / n, 3),
        "avg_label_len": round(sum(len(x) for x in labels) / n, 2),
        "empty_or_parsefail": sum(1 for r in results if not r.get("parse_ok")),
        "top_labels": freq[:8],
        "per_scen_exact": per_scen_exact,
    }


def main() -> None:
    gold = {s["id"]: s for s in load(PROJECT_ROOT / "data/synthetic/l0_scenarios_big.json")["scenarios"]}
    files = {
        "基线 v0": "data/eval/l0_scenarios_big.out.json",
        "v1 扩充负例": "data/eval/l0_v1_big.out.json",
        "v2 schema约束": "data/eval/l0_v2_big.out.json",
        "v3 两遍自细化": "data/eval/l0_v3_big.out.json",
    }
    table = {}
    for name, rel in files.items():
        p = PROJECT_ROOT / rel
        if not p.exists():
            print(f"⚠ 缺 {rel}(该变体尚未跑完)")
            continue
        doc = load(p)
        table[name] = stats(doc["results"], gold)

    if not table:
        return

    def row(label, key, fmt="{:.3f}", better="high"):
        vals = [table[n].get(key) for n in table]
        line = f"  {label:<16}"
        best = None
        if better == "high":
            best = max((v for v in vals if v is not None), default=None)
        elif better == "low":
            best = min((v for v in vals if v is not None), default=None)
        for n, v in zip(table, vals):
            s = "—" if v is None else (fmt.format(v) if isinstance(v, float) else str(v))
            mark = " ★" if (best is not None and v == best and better in ("high", "low")) else "  "
            line += f"{s:>12}{mark}"
        print(line)

    hdr = f"  {'':<16}" + "".join(f"{n:>14}" for n in table)
    print("\n" + "=" * len(hdr) + f"\nL0 提示词变体对比(★=该行最优)\n" + "=" * len(hdr))
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))
    print("  ── 主指标(不可刷分)──")
    row("严格命中 recall", "exact_recall", "{:.3f}", "high")
    row("严格命中数", "exact_hit", "{}", "high")
    row("标签种类数", "distinct_labels", "{}", "high")
    row("top1 集中度", "top1_share", "{:.3f}", "low")
    row("top3 集中度", "top3_share", "{:.3f}", "low")
    row("筐类后缀率", "umbrellaish_rate", "{:.3f}", "low")
    row("平均标签字数", "avg_label_len", "{:.2f}", None)
    print("  ── 辅助(★禁用词率可刷分,勿单独引用)──")
    row("禁用词占比", "banned_rate", "{:.3f}", "low")
    row("解析失败数", "empty_or_parsefail", "{}", "low")
    row("输出单元数", "n_pred_units", "{}", None)

    print("\n各变体高频标签:")
    for n, s in table.items():
        print(f"  {n:<14} {s['top_labels']}")

    dst = PROJECT_ROOT / "data/eval/l0_variant_compare.json"
    dst.write_text(json.dumps({k: {kk: vv for kk, vv in v.items()} for k, v in table.items()},
                              ensure_ascii=False, indent=2), "utf-8")
    print(f"\n[落盘] {dst}")


if __name__ == "__main__":
    main()
