# -*- coding: utf-8 -*-
"""M5-b-v1：规模有效性研究（相关混淆）——证明"随记忆库体量升高，显式结构仍有效"。

关键修正（v0 教训）：无关噪声不改变相似度排序。要让纯向量随规模下跌，必须加
"相关混淆"——同一话题内的历史旧值 + 他人同话题陈述（会抢占纯向量 top1）。

规模轴：每个话题概念追加的混淆条数 confounder/概念 c∈{0,1,2,3,5} → 库大小随之增大。
query 混合：反转题(难, state 决定) + 主题题(易, subject 决定)。

指标：recall@1（均值±std，多 seed）——纯向量 vs 显式(概念 + state/subject 过滤)。

跑法：uv run python experiments/001_addressing/scale_study.py
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np

from tms.embedding.backend import EmbeddingBackend
from scale_generate import AXES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "eval" / "scale_study.json"

TOPIC = [
    ("数学", "我在准备数学竞赛。", "我最近在准备什么竞赛？"),
    ("雅思", "我在准备雅思考试。", "我在准备什么英语考试？"),
    ("Python", "我在自学Python编程。", "我在自学哪门编程语言？"),
    ("摄影", "我在学摄影。", "我在学什么爱好？"),
    ("篮球课", "我这学期选了篮球课。", "我这学期上了什么体育课？"),
    ("写作", "我在写一部小说。", "我最近在写什么？"),
]

# 相关混淆：用话题词 w 嵌入的"他人/其他陈述"，会与 query 语义相近
OTHER_SUBJECTS = ["我爸妈", "我弟", "我妹", "我同学", "我室友", "我朋友", "邻居", "表哥"]
CONF_TEMPLATES = [
    "{s}经常买{w}回来。", "{s}也总提起{w}。", "{s}说{w}对身体不好。",
    "{s}最近也在弄{w}。", "{s}不太喜欢{w}。", "{s}收藏了不少{w}的东西。",
]


def topic_words() -> list[str]:
    # 反转话题词 = AXES 的 concept 名；主题话题词 = TOPIC 概念名
    return [a[0] for a in AXES] + [t[0] for t in TOPIC]


def confounder_pool(w: str) -> list[tuple[str, str, str]]:
    """返回该话题的 (文本, concept, subject) 混淆候选池。"""
    out = []
    for s in OTHER_SUBJECTS:
        for t in CONF_TEMPLATES:
            out.append((t.format(s=s, w=w), w, s))
    return out


def build_base():
    mems, queries = [], []
    nq = 0
    def addm(text, concept, state, subject):
        mems.append({"id": f"M{len(mems)+1:03d}", "text": text, "concept": concept,
                     "state": state, "subject": subject})
        return mems[-1]["id"]
    def addq(text, concept, gold, target):
        nonlocal nq
        nq += 1
        queries.append({"id": f"Q{nq:03d}", "text": text, "concepts": [concept],
                        "gold": [gold], "target": target})
    # 反转轨道
    for concept, old_t, cur_t, q_text in AXES:
        addm(old_t, concept, "past", "我")
        cur = addm(cur_t, concept, "current", "我")
        addq(q_text, concept, cur, {"state": "current", "subject": "我"})
    # 主题题
    for concept, text, q_text in TOPIC:
        gold = addm(text, concept, "current", "我")
        addq(q_text, concept, gold, {"subject": "我"})
    return mems, queries


def run_scale():
    base_mems, queries = build_base()
    base_ids = [m["id"] for m in base_mems]
    gold_by_query = [q["gold"][0] for q in queries]
    pools = {w: confounder_pool(w) for w in topic_words()}

    backend = EmbeddingBackend()
    qV = backend.normalize(backend.encode([q["text"] for q in queries]))

    levels = [0, 1, 2, 3, 5]
    rows = []
    for c in levels:
        pure_all, emo_all = [], []
        for seed in range(3):
            rng = random.Random(1000 + seed)
            extra = []
            for w, pool in pools.items():
                chosen = rng.sample(pool, min(c, len(pool)))
                for text, concept, subject in chosen:
                    extra.append((text, concept, subject))
            mems = list(base_mems)
            for i, (text, concept, subject) in enumerate(extra):
                mems.append({"id": f"X{i:04d}", "text": text, "concept": concept,
                             "state": "current", "subject": subject})
            ids = [m["id"] for m in mems]
            V = backend.normalize(backend.encode([m["text"] for m in mems]))
            id2i = {x: i for i, x in enumerate(ids)}
            cm = {}
            for m in mems:
                cm.setdefault(m["concept"], []).append(m["id"])
            ph = eh = 0
            for qi, q in enumerate(queries):
                sims = qV[qi] @ V.T
                gold = gold_by_query[qi]
                if ids[int(np.argmax(sims))] == gold:
                    ph += 1
                cand = cm.get(q["concepts"][0], [])
                sel = None
                for mid in cand:
                    mm = next(x for x in mems if x["id"] == mid)
                    if mm["state"] == q["target"].get("state", mm["state"]) and \
                       mm["subject"] == q["target"].get("subject", mm["subject"]):
                        sel = mid
                        break
                if sel == gold:
                    eh += 1
            pure_all.append(ph / len(queries))
            emo_all.append(eh / len(queries))
        rows.append({
            "confound_per_concept": c, "library_size": len(base_mems) + sum(
                min(c, len(pools[w])) for w in pools),
            "pure_recall": round(float(np.mean(pure_all)), 3),
            "pure_std": round(float(np.std(pure_all)), 3),
            "emo_recall": round(float(np.mean(emo_all)), 3),
            "emo_std": round(float(np.std(emo_all)), 3),
        })
    return {"n_query": len(queries), "results": rows}


def main():
    study = run_scale()
    OUT.write_text(json.dumps(study, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"规模有效性（相关混淆），query={study['n_query']} 条：")
    print(f"{'混淆/概念':<8}{'库大小':<8}{'纯向量':<16}{'显式EMO':<16}")
    for r in study["results"]:
        print(f"{r['confound_per_concept']:<8}{r['library_size']:<8}"
              f"{r['pure_recall']}±{r['pure_std']:<10}"
              f"{r['emo_recall']}±{r['emo_std']}")
    print(f"\n已写入: {OUT}")


if __name__ == "__main__":
    main()
