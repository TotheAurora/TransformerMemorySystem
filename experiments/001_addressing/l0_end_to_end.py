# -*- coding: utf-8 -*-
"""L0 端到端寻址:记忆侧与 query 侧的概念都由 Qwen 现场抽取(去 gold 注入)。

背景:受控实验 recall@1=1.0 是 **gold 注入**(人给答案)。本脚本测真实形态——AI 自己抽。
承接 experiment_report_003:v2「schema 约束分类」是唯一有效的抽取方式,故本实验把
"概念图"作为一等变量来测。

两档 schema:
  A 完美概念图 : 词表 = 语料自带的 24 个概念名(模拟"系统已有维护好的概念图")
                 ★ 这是"分类"不是"归纳":只给词表,不告诉哪句属于哪个词(瞎猜 1/24≈4%)
  C 无概念图   : 不给词表,自由归纳(= report_003 的 v0 模式)

三个条件(隔离噪声来源):
  ① 全 gold        : 记忆侧 gold + query 侧 gold        → 基线(已知 1.0)
  ② 仅记忆侧 AI     : 记忆侧 AI  + query 侧 gold
  ③ 全端到端       : 记忆侧 AI  + query 侧 AI           → 真实成功率

两种评测规则:
  R_gold = 用 target 的 state + subject 约束(原机制;但 target.subject 对"谁"类问句
           **就是答案本身**,属答案注入 → 见下)
  R_e2e  = 只用 target.state,**不用 subject 约束**(subject 无法从问句推出)

★ 已知问题(必须写进论文):Q08/Q09/Q10 三条"是谁"问句的 target.subject 是答案,
  问句里没有该词 → 端到端不可能复现该约束。故同时报"含 3 题/不含 3 题"两组数。

用法:
    uv run python experiments/001_addressing/l0_end_to_end.py --tier A
    uv run python experiments/001_addressing/l0_end_to_end.py --tier all
落盘:data/eval/l0_e2e_{tier}.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
from collections import Counter
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL = "models/qwen15"
CORPUS = PROJECT_ROOT / "data" / "synthetic" / "corpus_personal.json"

# 三条"是谁"问句:其 target.subject 是答案,端到端不可复现
SUBJECT_ANSWER_QUERIES = {"Q08", "Q09", "Q10"}

PUNCT = "。．.，,、；;：:！!？?\"'“”‘’（）()[]【】{} \t\n"

# ---------------- 提示词 ----------------

def sys_mem_closed(vocab: list[str]) -> str:
    return (
        "你是私人记忆整理助手。下面给你一句中文自述。请判断它讲的是哪个概念轴、"
        "是'现在'还是'过去'、主体是谁。\n"
        "concept 必须从下面这份概念表里选**一个最贴切的**（直接写表里的词，不要改动、不要自创）：\n"
        + "、".join(vocab) + "\n"
        "state = current（现在/最近）或 past（以前/过去）；\n"
        "subject = 主体是谁（我/弟弟/朋友/妹妹/爸爸/外婆等）。\n"
        '只输出 JSON：{"concept":..., "state":..., "subject":...}，不要其它文字。'
    )


def sys_query_closed(vocab: list[str]) -> str:
    return (
        "下面是一个关于个人记忆的中文问题。请判断它问的是哪个概念轴，以及问的是'现在'还是'过去'。\n"
        "concept 必须从下面这份概念表里选**一个最贴切的**（直接写表里的词，不要改动、不要自创）：\n"
        + "、".join(vocab) + "\n"
        "state = current（问现在/还…吗/最近）或 past（问以前/过去）；判断不了写 any。\n"
        '只输出 JSON：{"concept":..., "state":...}，不要其它文字。'
    )


SYS_MEM_OPEN = (
    "你是私人记忆整理助手。下面给你一句中文自述。请判断它讲的是什么概念、"
    "是'现在'还是'过去'、主体是谁。\n"
    "concept 用**最具体、可区分其他记忆**的轴名（如 作息/咖啡/居住地/篮球）。\n"
    "state = current 或 past；subject = 主体是谁。\n"
    '只输出 JSON：{"concept":..., "state":..., "subject":...}，不要其它文字。'
)

SYS_QUERY_OPEN = (
    "下面是一个关于个人记忆的中文问题。请判断它问的是什么概念、问的是'现在'还是'过去'。\n"
    "concept 用**最具体、可区分其他记忆**的轴名（如 作息/咖啡/居住地/篮球）。\n"
    "state = current 或 past；判断不了写 any。\n"
    '只输出 JSON：{"concept":..., "state":...}，不要其它文字。'
)

DEMO_MEM = ('我最近开始学做饭了。', '{"concept":"烹饪","state":"current","subject":"我"}')
DEMO_QRY = ('我以前喜欢喝咖啡吗？', '{"concept":"咖啡","state":"past"}')


def parse_obj(ans: str):
    try:
        s = ans
        if "```" in s:
            s = s.split("```")[1].strip().lstrip("json").strip()
        i, j = s.index("{"), s.rindex("}") + 1
        d = json.loads(s[i:j])
        return d if isinstance(d, dict) else None
    except Exception:
        return None


def gen(tok, model, system: str, q: str, demo: tuple[str, str], max_new: int = 96) -> str:
    msgs = [
        {"role": "system", "content": system},
        {"role": "user", "content": demo[0]},
        {"role": "assistant", "content": demo[1]},
        {"role": "user", "content": q},
    ]
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(prompt, return_tensors="pt").input_ids
    with torch.no_grad():
        out = model.generate(ids, max_new_tokens=max_new, do_sample=False)
    return tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True).strip()


def canon(label, vocab: list[str] | None, parents: set[str] | None = None) -> tuple[str, str]:
    """归一化到词表。返回 (规范标签, 方式)。

    ★ 修正(2026-09-10，经离线评估选定"保守版"):
    旧版无条件双向子串匹配，把 raw'生活习惯' 吸到**父类**'生活'(gold 实为'作息')
    —— 归一化自己制造错误，且污染父类桶(招来假候选)。
    反例教训：激进地删掉 contains 反而**降低**准确率(.562→.531)，因为
    "标签包含**叶子**词表词"(如 raw'学习数学'⊃'数学')是有用的。
    故最终规则：
      1) 精确命中 → exact
      2) 标签包含**叶子**词表词(parents 之外的) → contains_leaf,取最长
         ★ 排除父类：'生活习惯'⊃'生活' 不再被吸入(避免粒度坍塌/污染父类桶)
      3) 词表词包含标签 → covered_by,唯一命中才采用
    歧义一律不猜，返回 unmatched —— 宁可判失败，不要猜错(fallback 兜底)。
    """
    s = str(label or "").strip().strip(PUNCT)
    if not s:
        return "", "empty"
    if vocab is None:
        return s, "raw"
    if s in vocab:
        return s, "exact"
    parents = parents or set()
    inside = [v for v in vocab if v in s and v not in parents]
    if inside:
        return max(inside, key=len), "contains_leaf"
    covered = [v for v in vocab if s in v]
    if len(covered) == 1:
        return covered[0], "covered_by"
    return s, "unmatched"


# ---------------- 抽取 ----------------

def extract(tok, model, items, system, demo, vocab, kind: str, tag: str,
            parents: set[str] | None = None) -> dict:
    out = {}
    t0 = time.time()
    for k, it in enumerate(items, 1):
        raw = gen(tok, model, system, it["text"], demo)
        obj = parse_obj(raw)
        rec = {"raw": raw, "ok": obj is not None}
        if obj:
            c, how = canon(obj.get("concept"), vocab, parents)
            rec.update({"concept": c, "canon": how,
                        "state": str(obj.get("state", "")).strip().lower(),
                        "subject": str(obj.get("subject", "")).strip() or None,
                        "concept_raw": obj.get("concept")})
        else:
            rec.update({"concept": "", "canon": "parse_fail", "state": "", "subject": None})
        out[it["id"]] = rec
        if k % 10 == 0 or k == len(items):
            print(f"    [{tag} {kind} {k}/{len(items)}] {(time.time()-t0)/60:.1f}min", flush=True)
    return out


# ---------------- 评测 ----------------

def evaluate(corpus, mem_of, qry_of, rule: str, id2i: dict, exclude: set[str] | None = None,
             state_of=None, subject_of=None):
    """rule: 'gold' 用 state+subject 约束; 'e2e' 只用 state。

    mem_of     : 记忆侧 concept 访问器 m -> str
    state_of   : 记忆侧 state 访问器 m -> str（默认取语料 gold）
    subject_of : 记忆侧 subject 访问器 m -> str（默认取语料 gold）
    qry_of     : {"concept":q->str, "state":q->str|None, "sims":q->ndarray, "fallback":bool}
    """
    mems, queries = corpus["memories"], corpus["queries"]
    # 概念索引(ho=1 用 gold 层级)
    cm: dict[str, list[str]] = {}
    for m in mems:
        c = mem_of(m)
        if c:
            cm.setdefault(c, []).append(m["id"])
    pc: dict[str, list[str]] = {c["name"]: [] for c in corpus["concepts"]}
    for c in corpus["concepts"]:
        if c["parent"] is not None:
            pc.setdefault(c["parent"], []).append(c["name"])

    def candidates(concept: str):
        out, seen = [], set()
        for c in [concept] + pc.get(concept, []):
            for mid in cm.get(c, []):
                if mid not in seen:
                    seen.add(mid); out.append(mid)
        return out

    # ★ 修正：state/subject 必须按 cond 指定的来源取(此前误用固定 gold，
    #   导致 AI 抽的 state(acc .656) 从未生效 → 端到端数字偏乐观)。
    state_of = state_of or (lambda m: m.get("state", "current"))
    subject_of = subject_of or (lambda m: m.get("subject", "我"))
    meta = {m["id"]: (state_of(m), subject_of(m)) for m in mems}
    ids = [m["id"] for m in mems]
    rows = []
    for q in queries:
        if exclude and q["id"] in exclude:
            continue
        concept = qry_of.get("concept", lambda x: "") (q)
        target = q.get("target", {}) or {}
        tstate = target.get("state")
        tsubj = target.get("subject")
        if rule == "e2e":
            tsubj = None
            qs = qry_of.get("state", lambda x: None)(q)
            if qs in ("current", "past"):
                tstate = qs
            else:
                tstate = None
        cand = candidates(concept)
        q_sim = qry_of["sims"](q)
        fallback = False
        if not cand and qry_of.get("fallback"):
            # ★ 路由式回退：概念定位失败(候选空)时退回全库向量检索。
            #   理由：概念抽错导致"候选空"是硬失败(必错)，此时向量至少还能蒙对。
            #   设计含义：概念层是「路由器」而非「过滤器」。
            cand = [m["id"] for m in mems]
            fallback = True

        def key(mid):
            st, su = meta[mid]
            cons = []
            if tstate:
                cons.append(0 if st == tstate else 1)
            if tsubj:
                cons.append(0 if su == tsubj else 1)
            return (*cons, -float(q_sim[id2i[mid]]))

        ordered = sorted(cand, key=key)
        gold = q["gold"][0]
        rows.append({"q": q["id"], "trap": q.get("trap_type", ""),
                     "concept": concept, "cand": len(cand), "fallback": fallback,
                     "hit": bool(ordered and ordered[0] == gold),
                     "gold_in_cand": gold in cand,
                     "rank": (ordered.index(gold) + 1) if gold in cand else None})
    n = len(rows) or 1
    return {"n": len(rows),
            "recall1": round(sum(r["hit"] for r in rows) / n, 3),
            "gold_in_cand": round(sum(r["gold_in_cand"] for r in rows) / n, 3),
            "rows": rows}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tier", default="A", choices=["A", "C", "all"])
    args = ap.parse_args()

    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    mems, queries = corpus["memories"], corpus["queries"]
    vocab = [c["name"] for c in corpus["concepts"]]
    print(f"语料: {CORPUS.stem}  记忆={len(mems)}  query={len(queries)}  "
          f"概念={len(vocab)}\n词汇表: {vocab}\n")

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16, low_cpu_mem_usage=True)
    model.eval()

    # 向量(纯向量基线 + 排序用)
    from tms.embedding.backend import EmbeddingBackend
    be = EmbeddingBackend()
    texts = [m["text"] for m in mems] + [q["text"] for q in queries]
    V = be.normalize(be.encode(texts))
    mv, qv = V[:len(mems)], V[len(mems):]
    id2i = {m["id"]: i for i, m in enumerate(mems)}
    sim_for = {q["id"]: (qv[i] @ mv.T) for i, q in enumerate(queries)}

    pure_r1 = round(sum(1 for i, q in enumerate(queries)
                        if int(np.argmax(sim_for[q["id"]])) == id2i[q["gold"][0]]) / len(queries), 3)
    print(f"[纯向量基线] recall@1 = {pure_r1}\n")

    tiers = ["A", "C"] if args.tier == "all" else [args.tier]
    all_out = {}

    for tier in tiers:
        v = vocab if tier == "A" else None
        sm = sys_mem_closed(vocab) if tier == "A" else SYS_MEM_OPEN
        sq = sys_query_closed(vocab) if tier == "A" else SYS_QUERY_OPEN
        print(f"{'='*66}\n档 {tier}（{'完美概念图=语料词汇表' if tier=='A' else '无概念图=自由归纳'}）\n{'='*66}")
        parents = {c["name"] for c in corpus["concepts"] if c["parent"] is None and
                   any(x["parent"] == c["name"] for x in corpus["concepts"])}
        print("  抽记忆侧...")
        ex_mem = extract(tok, model, mems, sm, DEMO_MEM, v, "mem", tier, parents)
        print("  抽 query 侧...")
        ex_qry = extract(tok, model, queries, sq, DEMO_QRY, v, "qry", tier, parents)

        # 抽取准确率(对 gold)
        mem_acc = sum(1 for m in mems if ex_mem[m["id"]]["concept"] == m["concept"]) / len(mems)
        q_acc = sum(1 for q in queries if ex_qry[q["id"]]["concept"] == q["concepts"][0]) / len(queries)
        st_acc = sum(1 for m in mems
                     if ex_mem[m["id"]]["state"] == m.get("state")) / len(mems)
        print(f"\n  [抽取准确率] 记忆 concept={mem_acc:.3f}  state={st_acc:.3f}   "
              f"query concept={q_acc:.3f}")

        g_con = lambda m: m["concept"]
        g_st = lambda m: m.get("state", "current")
        g_su = lambda m: m.get("subject", "我")
        a_con = lambda m: ex_mem[m["id"]]["concept"]
        a_st = lambda m: ex_mem[m["id"]]["state"] or "current"
        a_su = lambda m: ex_mem[m["id"]]["subject"] or "我"

        def qry_src(use_ai: bool, fb: bool = False):
            return {
                "concept": (lambda q: ex_qry[q["id"]]["concept"]) if use_ai
                           else (lambda q: q["concepts"][0]),
                "state": (lambda q: (ex_qry[q["id"]]["state"]
                                     if ex_qry[q["id"]]["state"] in ("current", "past") else None)) if use_ai
                         else (lambda q: None),
                "sims": lambda q: sim_for[q["id"]],
                "fallback": fb,
            }

        # 2x2 噪声分解 + 回退对照（mem: concept 访问器 / state 访问器 / subject 访问器）
        conds = [
            ("① 全gold",             g_con, g_st, g_su, qry_src(False),     "gold"),
            ("② 仅state/subject AI", g_con, a_st, a_su, qry_src(False),     "gold"),
            ("③ 仅concept AI",       a_con, g_st, g_su, qry_src(False),     "gold"),
            ("④ 全端到端",           a_con, a_st, a_su, qry_src(True),      "e2e"),
            ("⑤ ④+候选空回退",       a_con, a_st, a_su, qry_src(True, True), "e2e"),
        ]
        res = {}
        for name, mf, sf, uf, qf, rule in conds:
            full = evaluate(corpus, mf, qf, rule, id2i, state_of=sf, subject_of=uf)
            excl = evaluate(corpus, mf, qf, rule, id2i, exclude=SUBJECT_ANSWER_QUERIES,
                            state_of=sf, subject_of=uf)
            res[name] = {"all18": full, "ex15": excl}
            nfb = sum(1 for r in full["rows"] if r.get("fallback"))
            print(f"  {name:<20} recall@1 全18={full['recall1']:.3f}"
                  f"  15题={excl['recall1']:.3f}"
                  f"  候选空={sum(1 for r in full['rows'] if r['cand']==0)}"
                  f"  回退={nfb}")

        all_out[tier] = {"vocab": v, "mem_acc": round(mem_acc, 3), "q_acc": round(q_acc, 3),
                         "state_acc": round(st_acc, 3), "pure_vector": pure_r1,
                         "conditions": {k: {kk: {x: y for x, y in vv.items() if x != "rows"}
                                            for kk, vv in kv.items()} for k, kv in res.items()},
                         "extract_mem": ex_mem, "extract_qry": ex_qry,
                         "detail": {k: {kk: vv["rows"] for kk, vv in kv.items()} for k, kv in res.items()}}
        dst = PROJECT_ROOT / "data" / "eval" / f"l0_e2e_{tier}.json"
        dst.write_text(json.dumps(all_out[tier], ensure_ascii=False, indent=2), "utf-8")
        print(f"  [落盘] {dst}\n")

    print("=" * 70)
    print(f"{'条件':<22}{'A(有概念图)':>14}{'C(无概念图)':>14}")
    for name in ["① 全gold", "② 仅state/subject AI", "③ 仅concept AI",
                 "④ 全端到端", "⑤ ④+候选空回退"]:
        a = all_out.get("A", {}).get("conditions", {}).get(name, {}).get("all18", {}).get("recall1")
        c = all_out.get("C", {}).get("conditions", {}).get(name, {}).get("all18", {}).get("recall1")
        fa = "n/a" if a is None else f"{a:.3f}"
        fc = "n/a" if c is None else f"{c:.3f}"
        print(f"  {name:<20}{fa:>14}{fc:>14}")
    print(f"  {'纯向量基线':<19}{pure_r1:>14.3f}{pure_r1:>14.3f}")


if __name__ == "__main__":
    main()
