# -*- coding: utf-8 -*-
"""M4-B''：多用户语料生成（探索性分支）。

形态：助手为 6 位用户各自记忆（多租户）。语义概念（咖啡/甜食/居住/编程…）跨用户
共享——多位用户都学 Python / 都爱咖啡 → 在共享池里形成跨用户干扰。query 点名某用户，
目标 = 该用户"当前"的事实。

用途：试探"显式(user隔离) + 概念 + EMO状态"机制在多租户形态下是否仍站得住；
若好，则为多用户体系单开一条研究路径（记录见 EXPERIMENT_LOG）。

跑法：uv run python experiments/001_addressing/generate_corpus_multi.py
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUT = PROJECT_ROOT / "data" / "synthetic" / "corpus_multi.json"

# 全局共享概念树
CONCEPTS = [
    {"name": "咖啡", "parent": "生活"}, {"name": "甜食", "parent": "生活"},
    {"name": "辣", "parent": "生活"}, {"name": "居住地", "parent": "生活"},
    {"name": "宠物", "parent": "生活"},
    {"name": "生活", "parent": None}, {"name": "学业", "parent": None},
    {"name": "数学", "parent": "学业"}, {"name": "编程", "parent": "学业"},
    {"name": "英语", "parent": "学业"}, {"name": "历史", "parent": "学业"},
]

# 每位用户的画像（咖啡/甜食 现在是否"已戒"制造偏好反转陷阱）
PROFILES = [
    # name, 咖啡现状, 甜食现状(现在是否还吃), 居住, 学业主题(concept), 宠物名
    {"name": "小明", "coffee": "喝美式无糖", "sweets_now": False, "live": "深圳",
     "topic": "编程", "pet": "旺财"},
    {"name": "阿静", "coffee": "喝拿铁加糖", "sweets_now": True, "live": "杭州",
     "topic": "数学", "pet": "咪咪"},
    {"name": "老周", "coffee": "喝美式无糖", "sweets_now": False, "live": "北京",
     "topic": "历史", "pet": "来福"},
    {"name": "小敏", "coffee": "喝奶茶当水", "sweets_now": False, "live": "成都",
     "topic": "编程", "pet": "雪球"},
    {"name": "大刘", "coffee": "只喝黑咖啡", "sweets_now": False, "live": "广州",
     "topic": "英语", "pet": "阿黄"},
    {"name": "彤彤", "coffee": "爱喝甜咖啡", "sweets_now": True, "live": "上海",
     "topic": "数学", "pet": "布丁"},
]


def add(mems, n, text, concept, user, state="current"):
    n[0] += 1
    mid = f"M{n[0]:02d}"
    mems.append({"id": mid, "text": text, "concept": concept,
                 "user": user, "state": state})
    return mid


def build_multi() -> dict:
    mems: list[dict] = []
    queries: list[dict] = []
    qid = [0]

    def q(text, concepts, gold, user, trap, state=None):
        qid[0] += 1
        target = {"user": user}
        if state:
            target["state"] = state
        queries.append({"id": f"Q{qid[0]:02d}", "text": text, "concepts": concepts,
                        "gold": gold, "trap_type": trap, "target": target})

    for p in PROFILES:
        n = p["name"]
        # 咖啡偏好反转
        old_coffee = "加糖奶咖" if "无糖" in p["coffee"] or "黑咖啡" in p["coffee"] else "奶咖少甜"
        m_old = add(mems, qid, f"{n}以前喝咖啡总要加糖。", "咖啡", n, "past")
        # 生成与现状一致/相反的当前句
        if "加糖" in p["coffee"] or "甜" in p["coffee"]:
            m_new = add(mems, qid, f"{n}现在喝{p['coffee']}，依然爱甜。", "咖啡", n, "current")
        else:
            m_new = add(mems, qid, f"{n}现在喝{p['coffee']}，不加糖了。", "咖啡", n, "current")
        q(f"{n}现在喝咖啡还会加糖吗？", ["咖啡"], [m_new], n, "偏好反转", "current")

        # 甜食（是否还吃）
        m_old = add(mems, qid, f"{n}以前很喜欢吃甜食。", "甜食", n, "past")
        if p["sweets_now"]:
            m_new = add(mems, qid, f"{n}现在仍然很喜欢吃甜食。", "甜食", n, "current")
        else:
            m_new = add(mems, qid, f"{n}现在戒糖，不吃甜食了。", "甜食", n, "current")
        q(f"{n}现在还吃甜食吗？", ["甜食"], [m_new], n, "偏好反转", "current")

        # 居住
        add(mems, qid, f"{n}以前住在外地。", "居住地", n, "past")
        m_new = add(mems, qid, f"{n}现在住在{p['live']}。", "居住地", n, "current")
        q(f"{n}现在住在哪个城市？", ["居住地"], [m_new], n, "居所迁移", "current")

        # 学业主题（多位用户共用 concept → 跨用户干扰）
        m_t = add(mems, qid, f"{n}在学{p['topic']}。", p["topic"], n, "current")
        q(f"{n}现在主要学什么？", [p["topic"]], [m_t], n, "普通")

        # 宠物
        m_p = add(mems, qid, f"{n}养了一只叫{p['pet']}的宠物。", "宠物", n, "current")
        q(f"{n}养的宠物叫什么？", ["宠物"], [m_p], n, "普通")

    return {"meta": {"name": "corpus_multi", "desc": "B'' 多用户探索：6 用户共享概念池，跨用户干扰"},
            "concepts": CONCEPTS, "memories": mems, "queries": queries}


def validate(corpus):
    errs = []
    cn = {c["name"] for c in corpus["concepts"]}
    ids = {m["id"] for m in corpus["memories"]}
    for m in corpus["memories"]:
        if m["concept"] not in cn:
            errs.append(f"{m['id']} 概念 '{m['concept']}' 不存在")
    for q in corpus["queries"]:
        for c in q["concepts"]:
            if c not in cn:
                errs.append(f"{q['id']} 概念 '{c}' 不存在")
        for g in q["gold"]:
            if g not in ids:
                errs.append(f"{q['id']} gold '{g}' 不存在")
    return errs


def main():
    multi = build_multi()
    errs = validate(multi)
    if errs:
        for e in errs:
            print("[自检失败]", e)
        raise SystemExit(1)
    OUT.write_text(json.dumps(multi, ensure_ascii=False, indent=2), encoding="utf-8")
    from collections import Counter
    print(f"已写入: {OUT}")
    print(f"记忆={len(multi['memories'])}  query={len(multi['queries'])}")
    users = sorted({m['user'] for m in multi['memories']})
    print(f"用户数={len(users)}: {users}")
    print("陷阱类:", dict(Counter(q['trap_type'] for q in multi['queries'])))
    print("自检通过 ✓")


if __name__ == "__main__":
    main()
