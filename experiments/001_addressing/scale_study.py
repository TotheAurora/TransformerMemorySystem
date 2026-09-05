# -*- coding: utf-8 -*-
"""M5-b：规模有效性研究（scaling）——证明"随记忆库体量升高，显式结构仍有效"。

做法：固定 20 条"事实轨道"（=固定 20 个 query），把记忆库从几十扩到几百（不断
插入程序化生成的生活干扰句）。对每个规模档跑多个随机种子，测：
  pure  = 纯向量全库 top1 recall@1
  emo   = 概念定位(gold concept) + EMO state=current 选择 recall@1
输出 规模 → recall 均值±std，画出"纯向量随规模下跌、显式结构保持高位"的曲线。

跑法：uv run python experiments/001_addressing/scale_study.py [--scales 60,120,240,480] [--seeds 3]
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import numpy as np

from tms.embedding.backend import EmbeddingBackend
from scale_generate import AXES  # 复用 20 条事实轨道

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "eval" / "scale_study.json"

# ---- 干扰句程序化生成（主体 × 谓词 × 宾语），去重、可复现 ----
SUBJECTS = ["我", "我朋友", "我同学", "我室友", "我表哥", "我同事", "我邻居"]
VERBS = [
    "最近喜欢上了", "讨厌吃", "在学", "在准备", "刚买了", "去过", "养了一只",
    "会做", "爱看", "常去", "想学", "正在减肥，忌口", "上周看了", "一直记得",
    "家里养了", "每天都在练", "今年暑假去了", "最近在找", "很久没吃",
]
OBJECTS = [
    "古典吉他", "北京烤鸭", "数学建模", "雅思考试", "一台单反相机", "云南旅游",
    "叫豆豆的狗", "红烧肉", "科幻纪录片", "巷口的面馆", "素描", "甜味零食",
    "一部老电影", "小时候外婆家的院子", "一缸金鱼", "书法", "青海湖",
    "新款机械键盘", "妈妈做的饺子", "深夜的烤串", "咖啡馆写作业", "爵士乐",
]


def make_distractors(n: int, seed: int, rng_extra: random.Random) -> list[tuple[str, str]]:
    """返回 n 条 (句子文本, concept='生活')，尽可能不重复。"""
    rng = random.Random(seed)
    texts: set[str] = set()
    out: list[tuple[str, str]] = []
    attempts = 0
    while len(out) < n and attempts < n * 40:
        attempts += 1
        s = rng.choice(SUBJECTS); v = rng.choice(VERBS); o = rng.choice(OBJECTS)
        t = f"{s}{v}{o}。"
        if t in texts:
            continue
        texts.add(t); out.append((t, "生活"))
    return out


def run_scales(scales: list[int], n_seeds: int) -> dict:
    # 轨道记忆与 query（固定 20）
    track_mems: list[dict] = []
    track_queries: list[dict] = []
    n = 0
    def m(text, concept, state):
        nonlocal n
        n += 1
        track_mems.append({"id": f"T{n:03d}", "text": text, "concept": concept,
                           "state": state, "subject": "我"})
        return track_mems[-1]["id"]
    for concept, old_t, cur_t, q_text in AXES:
        m(old_t, concept, "past")
        cur = m(cur_t, concept, "current")
        track_queries.append({"id": f"Q{len(track_queries)+1:03d}", "text": q_text,
                              "concepts": [concept], "gold": [cur],
                              "target": {"state": "current"}})

    backend = EmbeddingBackend()
    q_texts = [q["text"] for q in track_queries]
    qV = backend.normalize(backend.encode(q_texts))
    q_gold = [q["gold"][0] for q in track_queries]

    results = []
    for total in scales:
        pure_all, emo_all = [], []
        n_dist = max(0, total - len(track_mems))
        for s in range(n_seeds):
            distract = make_distractors(n_dist, seed=1000 + s, rng_extra=None)
            mems = list(track_mems)
            for i, (txt, con) in enumerate(distract):
                mems.append({"id": f"D{i:04d}", "text": txt, "concept": con,
                             "state": "current", "subject": "我"})
            ids = [x["id"] for x in mems]
            V = backend.normalize(backend.encode([x["text"] for x in mems]))
            memV = V
            id2i = {x: i for i, x in enumerate(ids)}
            # 概念索引（EMO 走轨道 concept）
            cm: dict[str, list[str]] = {}
            for x in mems:
                cm.setdefault(x["concept"], []).append(x["id"])
            def cand(q):
                return [mid for mid in cm.get(q["concepts"][0], [])]

            pure_hit = emo_hit = 0
            for qi, q in enumerate(track_queries):
                sims = qV[qi] @ memV.T
                gold = q_gold[qi]
                # pure：全库 top1
                if ids[int(np.argmax(sims))] == gold:
                    pure_hit += 1
                # emo：候选内 state==current 优先
                c = cand(q)
                c_cur = [mid for mid in c if next(x["state"] for x in mems if x["id"] == mid) == "current"]
                sel = c_cur[0] if c_cur else (c[0] if c else None)
                if sel == gold:
                    emo_hit += 1
            pure_all.append(pure_hit / len(track_queries))
            emo_all.append(emo_hit / len(track_queries))
        results.append({
            "library_size": len(track_mems) + n_dist,
            "pure_recall": round(float(np.mean(pure_all)), 3),
            "pure_std": round(float(np.std(pure_all)), 3),
            "emo_recall": round(float(np.mean(emo_all)), 3),
            "emo_std": round(float(np.std(emo_all)), 3),
        })
    return {"results": results, "n_query": len(track_queries)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scales", default="60,120,240,480")
    ap.add_argument("--seeds", type=int, default=3)
    args = ap.parse_args()
    scales = [int(x) for x in args.scales.split(",")]
    study = run_scales(scales, args.seeds)
    OUT.write_text(json.dumps(study, ensure_ascii=False, indent=2), encoding="utf-8")
    print("规模有效性（recall@1，均值±std，query 固定 "
          f"{study['n_query']} 条）：")
    print(f"{'库大小':<8}{'纯向量':<18}{'显式(EMO)':<18}")
    for r in study["results"]:
        print(f"{r['library_size']:<8}"
              f"{r['pure_recall']}±{r['pure_std']:<12}"
              f"{r['emo_recall']}±{r['emo_std']}")
    print(f"\n已写入: {OUT}")


if __name__ == "__main__":
    main()
