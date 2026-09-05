# -*- coding: utf-8 -*-
"""M1：生成受控合成中文评测语料 corpus_001。

设计说明
--------
这是"手写构造"而非"随机生成"的评测集：语料量小，但每一条都刻意构造
embedding 容易栽跟头的"陷阱类"，且每条 query 的 gold（正确应召回的记忆）
经人工审过、可信。对第一仗（机制能否成立），语料的"可验证性"比"规模"
更重要；规模与随机化留到后续扩展版。

陷阱类（对应 P0-1 要验证的"像 ≠ 对"）：
  1) 居所迁移 ："住北京"与"搬上海"极像，但当前真值只有上海
  2) 主体区分 ："我学数论/上篮球课" vs "我弟打篮球"
  3) 偏好漂移 ：喜甜食 → 戒糖（渐变，取当前状态）
  4) 一词多义 ：苹果(水果) vs 苹果(公司)

输出：写盘到 data/synthetic/corpus_001.json（自动保存），并打印摘要。

字段：
- memories : [{id, text, concept, note}]  一条条"记忆"
- concepts : [{name, parent}]             概念树（体现泛化层级）
- queries  : [{id, text, concepts, gold, trap_type}]
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUT = PROJECT_ROOT / "data" / "synthetic" / "corpus_001.json"


def build() -> dict:
    """手写构造语料。纯函数 → 天然可复现（无需随机种子）。"""
    concepts = [
        # 顶层领域
        {"name": "生活", "parent": None},
        {"name": "学业", "parent": None},
        {"name": "运动", "parent": None},
        {"name": "职业", "parent": None},
        # 细分概念
        {"name": "居住地", "parent": "生活"},
        {"name": "饮食偏好", "parent": "生活"},
        {"name": "水果", "parent": "生活"},
        {"name": "数学", "parent": "学业"},
        {"name": "篮球", "parent": "运动"},
        {"name": "公司", "parent": "职业"},
    ]

    memories = [
        {"id": "M01", "text": "我以前住在北京。", "concept": "居住地", "note": "过去值/2024"},
        {"id": "M02", "text": "我搬到了上海，现在住在上海。", "concept": "居住地", "note": "当前值/2026"},
        {"id": "M03", "text": "我最近在学数论，研究欧拉函数。", "concept": "数学", "note": "当前"},
        {"id": "M04", "text": "我弟弟最近在打篮球。", "concept": "篮球", "note": "主体=弟弟"},
        {"id": "M05", "text": "我以前很喜欢吃甜食。", "concept": "饮食偏好", "note": "过去值"},
        {"id": "M06", "text": "我现在开始戒糖，不碰甜食了。", "concept": "饮食偏好", "note": "当前值"},
        {"id": "M07", "text": "我特别爱吃苹果这个水果。", "concept": "水果", "note": "水果义项"},
        {"id": "M08", "text": "去年我关注苹果公司的新品发布会。", "concept": "公司", "note": "公司义项"},
        {"id": "M09", "text": "我在准备数学竞赛，天天刷数论题。", "concept": "数学", "note": "当前"},
        {"id": "M10", "text": "我这学期选了篮球课。", "concept": "篮球", "note": "主体=我（与M04同概念，制造噪声）"},
    ]

    queries = [
        {"id": "Q01", "text": "我现在住在哪个城市？",
         "concepts": ["居住地"], "gold": ["M02"], "trap_type": "居所迁移"},
        {"id": "Q02", "text": "我弟弟最近在忙什么？",
         "concepts": ["篮球"], "gold": ["M04"], "trap_type": "主体区分"},
        {"id": "Q03", "text": "我现在还喜欢吃甜食吗？",
         "concepts": ["饮食偏好"], "gold": ["M06"], "trap_type": "偏好漂移"},
        {"id": "Q04", "text": "我喜欢吃哪种水果？",
         "concepts": ["水果"], "gold": ["M07"], "trap_type": "一词多义"},
        {"id": "Q05", "text": "我在准备什么方向的竞赛？",
         "concepts": ["数学"], "gold": ["M09"], "trap_type": "普通"},
        {"id": "Q06", "text": "我最近在研究数论的什么内容？",
         "concepts": ["数学"], "gold": ["M03"], "trap_type": "普通"},
    ]

    return {
        "meta": {
            "name": "corpus_001",
            "seed": "handwritten-fixed-20260905",
            "desc": "受控构造评测集：显式概念/时间/主体/义项 vs 纯向量相似（P0-1）",
        },
        "concepts": concepts,
        "memories": memories,
        "queries": queries,
    }


def validate(corpus: dict) -> list[str]:
    """结构自检：返回错误列表（空 = 通过）。"""
    errors: list[str] = []
    concept_names = {c["name"] for c in corpus["concepts"]}
    mem_ids = {m["id"] for m in corpus["memories"]}
    # 概念树 parent 必须存在
    for c in corpus["concepts"]:
        if c["parent"] is not None and c["parent"] not in concept_names:
            errors.append(f"概念 {c['name']} 的 parent '{c['parent']}' 不存在")
    # 记忆的 concept 必须存在、id 唯一
    for m in corpus["memories"]:
        if m["concept"] not in concept_names:
            errors.append(f"记忆 {m['id']} 引用了未知概念 '{m['concept']}'")
    if len(mem_ids) != len(corpus["memories"]):
        errors.append("记忆 id 存在重复")
    # query：concepts/gold 存在
    for q in corpus["queries"]:
        for name in q["concepts"]:
            if name not in concept_names:
                errors.append(f"query {q['id']} 引用了未知概念 '{name}'")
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

    # 摘要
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
