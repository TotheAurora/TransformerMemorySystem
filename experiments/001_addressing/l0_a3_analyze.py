# -*- coding: utf-8 -*-
"""L0-A3 数据分析(纯分析,不跑模型)——量化 HANDOFF 待办 3 的四项 + 主体准确率。

输入:
  data/synthetic/l0_scenarios_big.json      gold(显/隐混合 + 干扰)
  data/eval/l0_scenarios_big.out.json       Qwen 输出(units)
  data/eval/l0_a3_pairing_big.json          ★人工配对判断(本脚本不自动判概念配对)

为什么必须人工配对:本项目已证"概念=取值轴,同轴语义可相反"(熬夜↔早睡),用 embedding
相似度判配对会重犯项目自己识别出的错误(见 HANDOFF §4)。故配对由人逐段给出,落盘留档可审计;
本脚本只做机械计数。

★ 4 档口径(2026-09-10 构建配对表时发现"同轴"二分会给出误导数字,故细分):
  exact     标签与 gold 完全一致                        → 可定位轴 ✅
  same_axis 异名但同一根具体轴(如 阅读载体/阅读方式)     → 可定位轴 ✅
  container 大筐容器(习惯/常做的事/生活方式/爱好/身体状况)→ ✘ 语义沾边但不能定位轴
             把"熬夜/喝咖啡/打游戏"全存成"习惯",检索时撞成一团
  wrong     错轴 / 同句过度切分 / 干扰抓取
多口径并列报告(不替用户拍口径):
  口径1 严格      = exact                         (L0-A2 字面 .186 同族)
  口径2 可定位轴  = exact + same_axis             (真正能用于寻址的比例)
  口径3 沾边覆盖  = exact + same_axis + container (上限;易造成"模型很好"的假象)
  大筐率          = container / gold 总数          (核心诊断指标)

用法:uv run python experiments/001_addressing/l0_a3_analyze.py [--tag big]
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

LOCATE = ("exact", "same_axis")
PAIRED = ("exact", "same_axis", "container")   # 配对可靠(state/subject 可比);排除 wrong/none
CLAUSE_SEP = re.compile(r"[，。；！？,;!?]")


def load_json(p: Path):
    return json.loads(p.read_text("utf-8"))


def norm_label(s) -> str:
    return str(s).strip()


def clauses(text: str) -> int:
    return len([c for c in CLAUSE_SEP.split(text) if c.strip()])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="big")
    args = ap.parse_args()

    gold_doc = load_json(PROJECT_ROOT / "data" / "synthetic" / f"l0_scenarios_{args.tag}.json")
    out_doc = load_json(PROJECT_ROOT / "data" / "eval" / f"l0_scenarios_{args.tag}.out.json")
    pairing_path = PROJECT_ROOT / "data" / "eval" / f"l0_a3_pairing_{args.tag}.json"

    gold = {s["id"]: s for s in gold_doc["scenarios"]}
    pred = {r["id"]: r for r in out_doc["results"]}
    pairing = load_json(pairing_path) if pairing_path.exists() else {}
    have_pairing = bool(pairing)

    common = [s for s in gold if s in pred]
    missing = [s for s in gold if s not in pred]

    n_gold_units = sum(len(gold[s]["gold"]) for s in common)
    n_pred_units = sum(len(pred[s]["units"] or []) for s in common)
    parse_fail = [s for s in common if not pred[s].get("parse_ok")]

    # 算法口径(不依赖人工判断):标签多重集交集 —— 作为人工配对的独立交叉校验
    strict_algo = 0
    for s in common:
        g = Counter(norm_label(u["concept"]) for u in gold[s]["gold"])
        p = Counter(norm_label(u["concept"]) for u in (pred[s]["units"] or []))
        strict_algo += sum(min(g[k], p[k]) for k in g)

    rel_counter = Counter()
    kind_stats = defaultdict(lambda: {"n": 0, "ax": 0, "exact": 0})
    capture = Counter()
    state_by_group = defaultdict(lambda: {"n": 0, "ok": 0, "conf": Counter(),
                                          "n_loc": 0, "ok_loc": 0})
    subj_total = subj_ok = 0
    dup_units = 0
    label_to_gold_axes = defaultdict(set)
    per_scenario = []

    for s in common:
        g_units = gold[s]["gold"]
        p_units = pred[s]["units"] or []
        raw_pair = (pairing.get(s, {}) or {}) if have_pairing else {}
        sc_pair = {int(k): v for k, v in raw_pair.items() if not str(k).startswith("_")}

        gm, pm = {}, {}
        for k, v in sc_pair.items():
            gm[k] = v
            pm[int(v["model_idx"])] = v

        # M1 跨轴碰撞:一个模型标签覆盖 ≥2 根 gold 轴 = 大筐的实证。
        # 必须包含 container —— 大筐吞掉多根轴正是要诊断的现象(先前误排除,导致列表恒空)。
        for k, v in gm.items():
            if v.get("relation") in PAIRED:
                label_to_gold_axes[norm_label(p_units[int(v["model_idx"])]["concept"])].add(
                    norm_label(g_units[k]["concept"]))

        # M2 命中(4 档)
        for gi, gu in enumerate(g_units):
            kd = gu.get("kind", "显")
            kind_stats[kd]["n"] += 1
            e = gm.get(gi)
            rel = e.get("relation") if e else None
            rel_counter[rel or "none"] += 1
            if rel in LOCATE:
                kind_stats[kd]["ax"] += 1
                if kd == "隐":
                    capture[e.get("capture", "full")] += 1
            elif kd == "隐":
                capture[(e.get("capture") if e else None) or "miss"] += 1
            if rel == "exact":
                kind_stats[kd]["exact"] += 1

        # M3 时态。分母用"已配对"(exact+same_axis+container)——state/subject 与概念粒度
        # 正交(HANDOFF §4 正交轴铁律),大筐配对同样可判 state 对错;仅排除 wrong/none。
        # 按从句数分组 —— report_002 F4 所指对象
        grp = "单从句" if clauses(gold[s]["text"]) == 1 else "多从句"
        for k, v in gm.items():
            if v.get("relation") not in PAIRED:
                continue
            gs, ps = g_units[k]["state"], p_units[int(v["model_idx"])]["state"]
            state_by_group[grp]["n"] += 1
            state_by_group[grp]["conf"][(gs, ps)] += 1
            if gs == ps:
                state_by_group[grp]["ok"] += 1
            if v.get("relation") in LOCATE:          # 可定位子集,便于对照
                state_by_group[grp]["n_loc"] += 1
                if gs == ps:
                    state_by_group[grp]["ok_loc"] += 1

        # M5 主体(已配对上;与概念粒度正交)
        for k, v in gm.items():
            if v.get("relation") not in PAIRED:
                continue
            subj_total += 1
            if g_units[k]["subject"] == p_units[int(v["model_idx"])]["subject"]:
                subj_ok += 1

        # M4 多余 / 重复(重复检测忽略 state:S23 实测同文本吐 past+current 两遍)
        unpaired_mi = [i for i in range(len(p_units)) if i not in pm]
        seen = set()
        for u in p_units:
            key = (u.get("concept"), u.get("subject"), u.get("text"))
            if key in seen:
                dup_units += 1
            seen.add(key)

        per_scenario.append({
            "id": s, "clauses": clauses(gold[s]["text"]),
            "gold_units": len(g_units), "pred_units": len(p_units),
            "gold_concepts": [u["concept"] for u in g_units],
            "pred_concepts": [u.get("concept") for u in p_units],
            "unpaired_pred": [p_units[i].get("concept") for i in unpaired_mi],
            "paired": bool(sc_pair),
        })

    label_freq_all = Counter(norm_label(u["concept"]) for s in common
                             for u in (pred[s]["units"] or [])).most_common()

    # 时态方向偏置:按 gold 状态分别算召回,并统计错误方向
    state_bias = {}
    for target in ("past", "current"):
        n_ = sum(1 for g, v in state_by_group.items() for (a, _), c in v["conf"].items()
                 if a == target for _ in range(c))
        ok_ = sum(c for g, v in state_by_group.items()
                  for (a, b), c in v["conf"].items() if a == target and b == target)
        state_bias[target] = {"n": n_, "ok": ok_, "recall": round(ok_ / n_, 3) if n_ else None}
    err_dir = Counter(f"{a}->{b}" for g, v in state_by_group.items()
                      for (a, b), c in v["conf"].items() if a != b for _ in range(c))
    state_bias["error_directions"] = dict(err_dir)
    n_exact = rel_counter["exact"]
    n_axis = rel_counter["same_axis"]
    n_cont = rel_counter["container"]
    n_wrong = rel_counter["wrong"] + rel_counter["none"]
    locatable = n_exact + n_axis

    rep = {
        "meta": {"tag": args.tag, "n_scenarios": len(common), "missing_scenarios": missing,
                 "parse_fail": parse_fail, "has_pairing": have_pairing},
        "units": {"gold": n_gold_units, "pred": n_pred_units, "unpaired_pred": None,
                  "duplicates": dup_units},
        "distribution": dict(rel_counter),
        "calibers": {
            "1_strict_exact": {"hit": n_exact, "recall": round(n_exact / n_gold_units, 3)},
            "2_locatable_axis": {"hit": locatable, "recall": round(locatable / n_gold_units, 3)},
            "3_loose_container": {"hit": locatable + n_cont,
                                  "recall": round((locatable + n_cont) / n_gold_units, 3)},
            "umbrella_rate": round(n_cont / n_gold_units, 3) if n_gold_units else None,
            "strict_algo_crosscheck": strict_algo,
        },
        "by_kind": {k: {"n": v["n"], "locatable": v["ax"], "exact": v["exact"],
                        "recall_locatable": round(v["ax"] / v["n"], 3) if v["n"] else None,
                        "recall_exact": round(v["exact"] / v["n"], 3) if v["n"] else None}
                    for k, v in kind_stats.items()},
        "implicit_capture": dict(capture),
        "M1_umbrella": {
            "n_distinct_pred_labels": len({norm_label(u["concept"]) for s in common
                                           for u in (pred[s]["units"] or [])}),
            "n_distinct_gold_concepts": len({norm_label(u["concept"]) for s in common
                                             for u in gold[s]["gold"]}),
            # 集中度:大筐的真实表征。"压缩比"(标签种类比)不敏感——20 vs 22 看着很均衡,
            # 实则前 3 个标签吃掉近半输出。
            "top1_share": round(label_freq_all[0][1] / n_pred_units, 3) if n_pred_units else None,
            "top3_share": round(sum(c for _, c in label_freq_all[:3]) / n_pred_units, 3) if n_pred_units else None,
            "collision_labels": {k: sorted(v) for k, v in label_to_gold_axes.items() if len(v) >= 2},
        },
        "M3_state": {g: {"n": v["n"], "ok": v["ok"],
                         "acc": round(v["ok"] / v["n"], 3) if v["n"] else None,
                         "n_locatable": v["n_loc"], "acc_locatable":
                             round(v["ok_loc"] / v["n_loc"], 3) if v["n_loc"] else None,
                         "confusion": {f"gold={a}/pred={b}": c for (a, b), c in v["conf"].items()}}
                     for g, v in state_by_group.items()},
        "M5_subject": {"n": subj_total, "ok": subj_ok,
                       "acc": round(subj_ok / subj_total, 3) if subj_total else None},
        # 时态方向偏置:模型是否系统性偏向某一状态(实测 19/19 错都是 current→past,零反向)
        "M3b_state_bias": state_bias,
        "label_freq": Counter(norm_label(u["concept"]) for s in common
                              for u in (pred[s]["units"] or [])).most_common(),
        "per_scenario": per_scenario,
    }

    dst = PROJECT_ROOT / "data" / "eval" / f"l0_a3_analysis_{args.tag}.json"
    dst.write_text(json.dumps(rep, ensure_ascii=False, indent=2), "utf-8")

    bar = "=" * 66
    print(f"\n{bar}\nL0-A3 分析  tag={args.tag}  已跑段={len(common)}/{len(gold)}"
          f"  缺={missing or '无'}\n{bar}")
    print(f"单元: gold={n_gold_units}  pred={n_pred_units}  解析失败={len(parse_fail)}  重复={dup_units}")
    if not have_pairing:
        print(f"\n⚠ 无配对表 {pairing_path.name} → 仅算法口径可用。")
        return
    print(f"\n【配对分布 / gold 单元 {n_gold_units}】")
    for k in ("exact", "same_axis", "container", "wrong", "none"):
        if rel_counter.get(k):
            print(f"  {k:<10} {rel_counter[k]:>3}  ({rel_counter[k]/n_gold_units:6.1%})")
    c = rep["calibers"]
    print(f"\n【多口径概念命中】")
    print(f"  口径1 严格(exact)        {c['1_strict_exact']['hit']:>3}/{n_gold_units}"
          f"  = {c['1_strict_exact']['recall']:.3f}   [算法交叉校验={strict_algo}]")
    print(f"  口径2 可定位轴(exact+同轴) {c['2_locatable_axis']['hit']:>3}/{n_gold_units}"
          f"  = {c['2_locatable_axis']['recall']:.3f}   ← 真正可用于寻址")
    print(f"  口径3 沾边覆盖(含大筐)     {c['3_loose_container']['hit']:>3}/{n_gold_units}"
          f"  = {c['3_loose_container']['recall']:.3f}   ← 上限,易成假象")
    print(f"  ★ 大筐率(container)      {n_cont:>3}/{n_gold_units}"
          f" = {c['umbrella_rate']:.3f}")
    print(f"\n【按 kind】")
    for k, v in rep["by_kind"].items():
        print(f"  {k}: n={v['n']:>2}  可定位={v['locatable']:>2}({v['recall_locatable']})"
              f"  严格={v['exact']:>2}({v['recall_exact']})")
    print(f"  隐式捕获分档: {dict(capture)}")
    m1 = rep["M1_umbrella"]
    print(f"\n【M1 大筐】模型标签种类={m1['n_distinct_pred_labels']} "
          f"gold概念种类={m1['n_distinct_gold_concepts']}")
    print(f"  集中度: top1={m1['top1_share']}  top3={m1['top3_share']}  "
          f"(前3标签 = {label_freq_all[:3]})")
    for lab, axes in m1["collision_labels"].items():
        print(f"  ⚠ '{lab}' 覆盖 {len(axes)} 根轴: {axes}")
    print(f"\n【M3 时态(分母=已配对,与概念粒度正交)】")
    for g, v in rep["M3_state"].items():
        print(f"  {g}: {v['ok']}/{v['n']} = {v['acc']}"
              f"   (可定位子集 {v['n_locatable']} 条: {v['acc_locatable']})   {v['confusion']}")
    sb = rep["M3b_state_bias"]
    print(f"\n【M3b 时态方向偏置】")
    for t in ("past", "current"):
        print(f"  gold={t:<7} {sb[t]['ok']}/{sb[t]['n']} = {sb[t]['recall']}")
    print(f"  错误方向: {sb['error_directions']}")
    print(f"\n【M5 主体】{subj_ok}/{subj_total} = {rep['M5_subject']['acc']}   ← 分母=已配对(与粒度正交)")
    print(f"\n标签频次: {rep['label_freq']}")
    print(f"\n[落盘] {dst}")


if __name__ == "__main__":
    main()
