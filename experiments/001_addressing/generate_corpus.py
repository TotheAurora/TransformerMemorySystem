# -*- coding: utf-8 -*-
"""M1：生成受控合成中文评测语料 corpus_001（v2，扩样版）。

v1（6 query）→ v2（14 query / 24 memory）扩充说明：
- 扩样主力 = 偏好反转类（纯向量死穴，可安全复制到多维度）：甜食/咖啡/辣/作息。
  每轴都有"过去喜欢 → 现在戒/改"，query 问"现在还 X 吗" → 旧值在 embedding 上极像。
- 补充中等难度与噪声：词义（苹果/小米 的 食物 vs 公司）、主体区分、以及大量
  普通背景记忆当"干扰"，模拟长期混乱记忆库，抬高检索难度。
- gold 仍由人审、显式写出 → 可信、可复现（纯函数，无需随机种子）。

陷阱类（对应 P0-1 "像 ≠ 对"）：居所迁移 / 偏好反转 / 主体区分 / 一词多义 / 普通
输出：写盘 data/synthetic/corpus_001.json，并打印摘要。
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUT = PROJECT_ROOT / "data" / "synthetic" / "corpus_001.json"


def build() -> dict:
    concepts = [
        # 顶层领域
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
        {"name": "宠物", "parent": "生活"},
        {"name": "食物", "parent": "生活"},
        {"name": "水果", "parent": "生活"},
        {"name": "谷物", "parent": "生活"},
        # 学业 / 运动
        {"name": "数学", "parent": "学业"},
        {"name": "英语", "parent": "学业"},
        {"name": "篮球", "parent": "运动"},
        {"name": "围棋", "parent": "运动"},
        # 科技（词义另一侧）
        {"name": "苹果公司", "parent": "科技"},
        {"name": "小米公司", "parent": "科技"},
        {"name": "编程", "parent": "科技"},
    ]

    memories = [
        # --- 居所迁移（当前真值只有上海）---
        {"id": "M01", "text": "我以前住在北京。", "concept": "居住地", "note": "过去"},
        {"id": "M02", "text": "我搬到了上海，现在住在上海。", "concept": "居住地", "note": "当前"},
        # --- 偏好反转：甜食 ---
        {"id": "M03", "text": "我以前很喜欢吃甜食。", "concept": "甜食", "note": "过去"},
        {"id": "M04", "text": "我现在戒糖，不碰甜食了。", "concept": "甜食", "note": "当前"},
        # --- 偏好反转：咖啡 ---
        {"id": "M05", "text": "我以前喝咖啡总要加糖。", "concept": "咖啡", "note": "过去"},
        {"id": "M06", "text": "我现在喝咖啡改喝无糖美式了。", "concept": "咖啡", "note": "当前"},
        # --- 偏好反转：辣 ---
        {"id": "M07", "text": "我以前无辣不欢，顿顿要辣。", "concept": "辣", "note": "过去"},
        {"id": "M08", "text": "我胃不太好，现在戒辣了。", "concept": "辣", "note": "当前"},
        # --- 偏好反转：作息 ---
        {"id": "M09", "text": "我以前总熬夜到凌晨。", "concept": "作息", "note": "过去"},
        {"id": "M10", "text": "我现在改成早睡了。", "concept": "作息", "note": "当前"},
        # --- 学业 ---
        {"id": "M11", "text": "我在准备数学竞赛，天天刷数论题。", "concept": "数学", "note": ""},
        {"id": "M12", "text": "我最近在学数论，研究欧拉函数。", "concept": "数学", "note": ""},
        {"id": "M13", "text": "我在准备雅思考试。", "concept": "英语", "note": ""},
        # --- 词义对 1：苹果 ---
        {"id": "M14", "text": "我特别爱吃苹果这个水果。", "concept": "水果", "note": "食物义"},
        {"id": "M15", "text": "我关注苹果公司的新品发布会。", "concept": "苹果公司", "note": "公司义"},
        # --- 词义对 2：小米 ---
        {"id": "M16", "text": "我早餐常喝小米粥。", "concept": "谷物", "note": "谷物义"},
        {"id": "M17", "text": "我新买了一台小米手机。", "concept": "小米公司", "note": "品牌义"},
        # --- 主体区分（同概念、不同主体/活动，作噪声源）---
        {"id": "M18", "text": "我弟弟最近在打篮球。", "concept": "篮球", "note": "主体=弟弟"},
        {"id": "M19", "text": "我这学期选了篮球课。", "concept": "篮球", "note": "主体=我，活动不同"},
        {"id": "M20", "text": "我平时喜欢下围棋。", "concept": "围棋", "note": "主体=我"},
        {"id": "M21", "text": "我朋友是业余围棋高手，常一起切磋。", "concept": "围棋", "note": "主体=朋友"},
        # --- 普通背景记忆（填充 / 干扰）---
        {"id": "M22", "text": "我养了一只叫小白的猫。", "concept": "宠物", "note": ""},
        {"id": "M23", "text": "我早餐喜欢吃包子。", "concept": "食物", "note": ""},
        {"id": "M24", "text": "我在学 Python 编程。", "concept": "编程", "note": ""},
    ]

    queries = [
        {"id": "Q01", "text": "我现在住在哪个城市？", "concepts": ["居住地"],
         "gold": ["M02"], "trap_type": "居所迁移"},
        {"id": "Q02", "text": "我现在还吃甜食吗？", "concepts": ["甜食"],
         "gold": ["M04"], "trap_type": "偏好反转"},
        {"id": "Q03", "text": "我喝咖啡还会加糖吗？", "concepts": ["咖啡"],
         "gold": ["M06"], "trap_type": "偏好反转"},
        {"id": "Q04", "text": "我还能吃辣吗？", "concepts": ["辣"],
         "gold": ["M08"], "trap_type": "偏好反转"},
        {"id": "Q05", "text": "我现在还熬夜吗？", "concepts": ["作息"],
         "gold": ["M10"], "trap_type": "偏好反转"},
        {"id": "Q06", "text": "我喜欢吃苹果吗？", "concepts": ["水果"],
         "gold": ["M14"], "trap_type": "一词多义"},
        {"id": "Q07", "text": "我早上会喝小米粥吗？", "concepts": ["谷物"],
         "gold": ["M16"], "trap_type": "一词多义"},
        {"id": "Q08", "text": "我在准备什么竞赛？", "concepts": ["数学"],
         "gold": ["M11"], "trap_type": "普通"},
        {"id": "Q09", "text": "我在研究数论的什么内容？", "concepts": ["数学"],
         "gold": ["M12"], "trap_type": "普通"},
        {"id": "Q10", "text": "最近在打篮球的是谁？", "concepts": ["篮球"],
         "gold": ["M18"], "trap_type": "主体区分"},
        {"id": "Q11", "text": "我和谁常一起下围棋？", "concepts": ["围棋"],
         "gold": ["M21"], "trap_type": "主体区分"},
        {"id": "Q12", "text": "我家养的猫叫什么名字？", "concepts": ["宠物"],
         "gold": ["M22"], "trap_type": "普通"},
        {"id": "Q13", "text": "我早餐喜欢吃什么？", "concepts": ["食物"],
         "gold": ["M23"], "trap_type": "普通"},
        {"id": "Q14", "text": "我在准备什么英语考试？", "concepts": ["英语"],
         "gold": ["M13"], "trap_type": "普通"},
    ]

    return {
        "meta": {
            "name": "corpus_001",
            "version": "v2",
            "seed": "handwritten-fixed-20260905",
            "desc": "受控构造评测集（扩样 v2）：偏好反转×4 / 词义×2 / 主体×2 / 居所×1 / 普通×5；"
                    "显式概念/时间/主体/义项 vs 纯向量相似（P0-1）",
        },
        "concepts": concepts,
        "memories": memories,
        "queries": queries,
    }


def validate(corpus: dict) -> list[str]:
    errors: list[str] = []
    concept_names = {c["name"] for c in corpus["concepts"]}
    mem_ids = {m["id"] for m in corpus["memories"]}
    for c in corpus["concepts"]:
        if c["parent"] is not None and c["parent"] not in concept_names:
            errors.append(f"概念 {c['name']} 的 parent '{c['parent']}' 不存在")
    for m in corpus["memories"]:
        if m["concept"] not in concept_names:
            errors.append(f"记忆 {m['id']} 引用未知概念 '{m['concept']}'")
    if len(mem_ids) != len(corpus["memories"]):
        errors.append("记忆 id 存在重复")
    for q in corpus["queries"]:
        for name in q["concepts"]:
            if name not in concept_names:
                errors.append(f"query {q['id']} 引用未知概念 '{name}'")
        for mid in q["gold"]:
            if mid not in mem_ids:
                errors.append(f"query {q['id']} 的 gold 记忆 '{mid}' 不存在")
    return errors


def main() -> None:
    corpus = build()
    errors = validate(corpus)
    if errors:
        for e in errors:
            print("[自检失败]", e)
        raise SystemExit(1)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(corpus, ensure_ascii=False, indent=2), encoding="utf-8")

    trap_counts: dict[str, int] = {}
    for q in corpus["queries"]:
        trap_counts[q["trap_type"]] = trap_counts.get(q["trap_type"], 0) + 1
    print(f"已写入: {OUT}")
    print(f"概念数={len(corpus['concepts'])}  记忆数={len(corpus['memories'])}  "
          f"query数={len(corpus['queries'])}")
    print("陷阱类分布:", trap_counts)
    print("\n各 query 的 gold：")
    for q in corpus["queries"]:
        print(f"  {q['id']} [{q['trap_type']}] {q['text']}  -> gold {q['gold']}")
    print("\n自检通过 ✓")


if __name__ == "__main__":
    main()
