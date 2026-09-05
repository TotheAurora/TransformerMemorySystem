# -*- coding: utf-8 -*-
"""M4：参数化生成器 —— 更大规模 + 时间线演化语料（单用户 personal / 多用户 multi）。

设计（延续受控构造原则，gold 由模板绑定、可信，固定种子可复现）：
- personal：1 个用户（第一人称"我"），多条"事实轨道"，每条轨道含 旧值→当前值
  两个时间点（模拟长期记忆的时间线演化），外加大量干扰记忆（家人/朋友活动、
  普通事实、词义对）。规模：记忆 ~40，query ~24。
- multi  ：（下阶段）N 个用户，按用户名检索 + 用户内语义寻址。

输出：data/synthetic/corpus_personal.json（本文件先实现 personal）
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUT_PERSONAL = PROJECT_ROOT / "data" / "synthetic" / "corpus_personal.json"


# --------------------------------------------------------------------------
# personal 语料数据
# --------------------------------------------------------------------------
def build_personal() -> dict:
    # 概念树
    concepts = [
        {"name": "生活", "parent": None},
        {"name": "学业", "parent": None},
        {"name": "运动", "parent": None},
        {"name": "科技", "parent": None},
        # 生活细分
        {"name": "居住地", "parent": "生活"},
        {"name": "甜食", "parent": "生活"},
        {"name": "咖啡", "parent": "生活"},
        {"name": "辣", "parent": "生活"},
        {"name": "作息", "parent": "生活"},
        {"name": "运动习惯", "parent": "生活"},
        {"name": "阅读习惯", "parent": "生活"},
        {"name": "宠物", "parent": "生活"},
        {"name": "食物", "parent": "生活"},
        {"name": "水果", "parent": "生活"},
        {"name": "谷物", "parent": "生活"},
        # 学业 / 技能 / 主体
        {"name": "数学", "parent": "学业"},
        {"name": "英语", "parent": "学业"},
        {"name": "编程", "parent": "学业"},
        {"name": "篮球", "parent": "运动"},
        {"name": "围棋", "parent": "运动"},
        {"name": "游泳", "parent": "运动"},
        {"name": "钢琴", "parent": "学业"},
        # 词义另一侧
        {"name": "苹果公司", "parent": "科技"},
        {"name": "小米公司", "parent": "科技"},
    ]

    memories: list[dict] = []
    queries: list[dict] = []
    n_mem = 0
    n_q = 0

    def add_mem(text: str, concept: str, state: str, subject: str = "我") -> str:
        nonlocal n_mem
        n_mem += 1
        mid = f"M{n_mem:02d}"
        memories.append({"id": mid, "text": text, "concept": concept,
                         "state": state, "subject": subject})
        return mid

    def add_query(text: str, concepts, gold: list[str], trap: str,
                  target: dict | None = None) -> None:
        nonlocal n_q
        n_q += 1
        qid = f"Q{n_q:02d}"
        queries.append({"id": qid, "text": text, "concepts": concepts,
                        "gold": gold, "trap_type": trap,
                        "target": target if target is not None else {}})

    # ---- 事实轨道（旧 → 当前），各属独立概念 ----
    tracks = [
        # (concept, 旧值记忆句, 当前值记忆句, query, trap)
        ("居住地", "我以前住在北京。", "我搬到了上海，现在住在上海。",
         "我现在住在哪个城市？", "居所迁移"),
        ("甜食", "我以前很喜欢吃甜食。", "我现在戒糖，不碰甜食了。",
         "我现在还吃甜食吗？", "偏好反转"),
        ("咖啡", "我以前喝咖啡总要加糖。", "我现在喝咖啡改喝无糖美式了。",
         "我喝咖啡还会加糖吗？", "偏好反转"),
        ("辣", "我以前无辣不欢，顿顿要辣。", "我胃不太好，现在戒辣了。",
         "我还能吃辣吗？", "偏好反转"),
        ("作息", "我以前总熬夜到凌晨。", "我现在改成早睡了。",
         "我现在还熬夜吗？", "偏好反转"),
        ("运动习惯", "我以前坚持天天跑步。", "我膝盖不太好，现在改成游泳了。",
         "我现在还跑步锻炼吗？", "偏好反转"),
        ("阅读习惯", "我以前只看纸质书。", "我最近都改用电子书了。",
         "我现在还看纸质书吗？", "偏好反转"),
    ]
    for concept, old_t, cur_t, query_txt, trap in tracks:
        add_mem(old_t, concept, "past")
        add_mem(cur_t, concept, "current")
        add_query(query_txt, [concept], [memories[-1]["id"]], trap,
                  {"state": "current"})

    # ---- 主体区分（同一活动，不同人；"我"的记忆作干扰）----
    # 弟弟打篮球 / 我上篮球课
    add_mem("我弟弟最近在打篮球。", "篮球", "current", "弟弟")
    add_mem("我这学期选了篮球课。", "篮球", "current", "我")  # 干扰
    add_query("最近在打篮球的是谁？", ["篮球"], [memories[-2]["id"]],
              "主体区分", {"subject": "弟弟"})
    # 朋友下围棋 / 我也在学围棋
    add_mem("我朋友是业余围棋高手，常找我切磋。", "围棋", "current", "朋友")
    add_mem("我最近在学围棋。", "围棋", "current", "我")  # 干扰
    add_query("和我常切磋围棋的是谁？", ["围棋"], [memories[-2]["id"]],
              "主体区分", {"subject": "朋友"})
    # 妹妹练钢琴
    add_mem("我妹妹在练钢琴，准备考级。", "钢琴", "current", "妹妹")
    add_query("谁在准备钢琴考级？", ["钢琴"], [memories[-1]["id"]],
              "主体区分", {"subject": "妹妹"})

    # ---- 词义对 ----
    add_mem("我特别爱吃苹果这个水果。", "水果", "current")
    add_mem("我关注苹果公司的新品发布会。", "苹果公司", "current")
    add_mem("我早餐常喝小米粥。", "谷物", "current")
    add_mem("我新买了一台小米手机。", "小米公司", "current")
    add_query("我喜欢吃苹果吗？", ["水果"], [memories[-4]["id"]], "一词多义")
    add_query("我早上会喝小米粥吗？", ["谷物"], [memories[-2]["id"]], "一词多义")

    # ---- 普通/单值事实（可召回 + 干扰）----
    normal = [
        ("我在准备数学竞赛，天天刷数论题。", "数学"),
        ("我最近在学数论，研究欧拉函数。", "数学"),
        ("我在准备雅思考试。", "英语"),
        ("我在自学 Python 编程。", "编程"),
        ("我的同学也在学 Python。", "编程"),
        ("我养了一只叫小白的猫。", "宠物"),
        ("我早餐喜欢吃包子。", "食物"),
        ("我妹妹喜欢画画，不爱说话。", "生活"),  # 干扰
        ("我爸爸最近在炒股。", "生活"),  # 干扰
    ]
    for text, concept in normal:
        add_mem(text, concept, "current")
    # 普通 query
    normal_q = [
        ("我在准备什么竞赛？", ["数学"], "M? 竞赛"),
        ("我在研究数论的什么内容？", ["数学"], None),
        ("我在准备什么英语考试？", ["英语"], None),
        ("我的猫叫什么名字？", ["宠物"], None),
        ("我早餐喜欢吃什么？", ["食物"], None),
    ]
    # 手工把 normal 记忆 id 指过去
    ids = [m["id"] for m in memories]
    # 定位 normal 记忆
    def find(concept, text):
        for m in memories:
            if m["concept"] == concept and m["text"].startswith(text):
                return m["id"]
    add_query("我在准备什么竞赛？", ["数学"], [find("数学", "我在准备数学竞赛")], "普通")
    add_query("我在研究数论的什么内容？", ["数学"], [find("数学", "我最近在学数论")], "普通")
    add_query("我在准备什么英语考试？", ["英语"], [find("英语", "我在准备雅思")], "普通")
    add_query("我的猫叫什么名字？", ["宠物"], [find("宠物", "我养了一只")], "普通")
    add_query("我早餐喜欢吃什么？", ["食物"], [find("食物", "我早餐喜欢吃包子")], "普通")
    add_query("我每天去游泳还是跑步？", ["运动习惯"],
              [m["id"] for m in memories if m["concept"] == "运动习惯" and m["state"] == "current"],
              "普通", {"state": "current"})

    return {"meta": {"name": "corpus_personal", "seed": "handwritten-fixed-20260905",
                     "desc": "B′ 单用户时间线大库：多轨道旧→当前 + 主体/词义 + 大量干扰"},
            "concepts": concepts, "memories": memories, "queries": queries}


def validate(corpus: dict) -> list[str]:
    errors: list[str] = []
    concept_names = {c["name"] for c in corpus["concepts"]}
    mem_ids = {m["id"] for m in corpus["memories"]}
    for c in corpus["concepts"]:
        if c["parent"] is not None and c["parent"] not in concept_names:
            errors.append(f"概念 {c['name']} parent '{c['parent']}' 不存在")
    for m in corpus["memories"]:
        if m["concept"] not in concept_names:
            errors.append(f"记忆 {m['id']} 引用未知概念 '{m['concept']}'")
    if len(mem_ids) != len(corpus["memories"]):
        errors.append("记忆 id 重复")
    for q in corpus["queries"]:
        for name in q["concepts"]:
            if name not in concept_names:
                errors.append(f"query {q['id']} 引用未知概念 '{name}'")
        for mid in q["gold"]:
            if mid not in mem_ids:
                errors.append(f"query {q['id']} gold '{mid}' 不存在")
    return errors


def main() -> None:
    personal = build_personal()
    errs = validate(personal)
    if errs:
        for e in errs:
            print("[自检失败]", e)
        raise SystemExit(1)
    OUT_PERSONAL.parent.mkdir(parents=True, exist_ok=True)
    OUT_PERSONAL.write_text(json.dumps(personal, ensure_ascii=False, indent=2),
                            encoding="utf-8")
    mem = personal["memories"]
    qs = personal["queries"]
    n_state = sum(1 for m in mem if m["state"] == "past")
    n_subj = sum(1 for m in mem if m["subject"] != "我")
    from collections import Counter
    print(f"已写入: {OUT_PERSONAL}")
    print(f"记忆={len(mem)}（含 past 历史 {n_state} 条、非我主体 {n_subj} 条）  query={len(qs)}")
    print("陷阱类分布:", dict(Counter(q['trap_type'] for q in qs)))
    print("自检通过 ✓")


if __name__ == "__main__":
    main()
