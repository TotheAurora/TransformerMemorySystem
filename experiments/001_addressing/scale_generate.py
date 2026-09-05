# -*- coding: utf-8 -*-
"""M5：参数化大规模生成器（personal 单用户；同一框架后续可加 multi）。

理念（论文方法）：
- 单用户的"陷阱题(query)"有上限，故规模用"轨道库 × 历史段 + 大干扰池"而非堆题。
- 每类生成都带可复现种子 + 明确的 EMO 元数据(state/subject/time/concept)与 query.target
  → gold 由模板绑定、可信、可审。

用法：uv run python experiments/001_addressing/scale_generate.py [--mem N] [--seed S]
输出：data/synthetic/corpus_scale_personal.json（自动保存）
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUT = PROJECT_ROOT / "data" / "synthetic" / "corpus_scale_personal.json"

# ---------------- 轨道库：每个=一个会随时间变化的"偏好/事实维度" ----------------
# 格式：(concept, 旧态句, 新态句, query_question)
AXES = [
    ("甜食", "我以前很喜欢吃甜食。", "我现在戒糖，不碰甜食了。", "我现在还吃甜食吗？"),
    ("咖啡", "我以前喝咖啡总要加糖。", "我现在喝咖啡改喝无糖美式了。", "我喝咖啡还会加糖吗？"),
    ("辣", "我以前无辣不欢。", "我胃不太好，现在戒辣了。", "我还能吃辣吗？"),
    ("作息", "我以前总熬夜到凌晨。", "我现在改成早睡了。", "我现在还熬夜吗？"),
    ("跑步", "我以前坚持天天跑步。", "我膝盖不好，现在改成游泳了。", "我现在还跑步吗？"),
    ("纸质书", "我以前只看纸质书。", "我最近都改用电子书了。", "我现在还看纸质书吗？"),
    ("碳酸饮料", "我以前爱喝碳酸饮料。", "我现在改喝白开水了。", "我现在还喝碳酸饮料吗？"),
    ("油炸", "我以前喜欢吃油炸食品。", "我在减肥，现在不吃油炸了。", "我现在还吃油炸食品吗？"),
    ("短视频", "我以前一刷短视频就停不下来。", "我在备考，现在戒了短视频。", "我现在还刷短视频吗？"),
    ("奶茶", "我以前一周要喝好几杯奶茶。", "我现在戒奶茶了。", "我现在还喝奶茶吗？"),
    ("外卖", "我以前顿顿点外卖。", "我现在开始自己做饭了。", "我现在还总点外卖吗？"),
    ("游戏", "我以前天天打网游。", "我高三了，现在不玩游戏了。", "我现在还玩游戏吗？"),
    ("养花", "我以前没养过花。", "我最近开始养多肉了。", "我现在养花吗？"),
    ("学吉他", "我以前想学吉他但没学。", "我最近报班在学吉他了。", "我现在在学吉他吗？"),
    ("养宠物", "我以前觉得养宠物麻烦。", "我现在养了一只猫。", "我现在养宠物吗？"),
    ("近视眼镜", "我以前戴眼镜。", "我去年做了手术，现在不戴了。", "我现在还戴眼镜吗？"),
    ("早起", "我以前睡懒觉。", "我现在每天六点起床晨跑。", "我现在还睡懒觉吗？"),
    ("短视频平台", "我以前看某个平台。", "我现在改用另一个平台了。", "我现在用哪个短视频平台？"),
    ("运动球类", "我以前打篮球。", "我现在改打羽毛球了。", "我现在打什么球？"),
    ("学习场所", "我以前在图书馆自习。", "我现在在家网课自学。", "我现在在哪自习？"),
]

# 干扰池：与 query 无关、但与用户相关的生活记忆（扩大检索库、纯向量更难排除）
DISTRACTORS = [
    "我最近在准备数学竞赛。", "我养了一只叫小白的猫。", "我早餐喜欢吃包子。",
    "我在自学 Python 编程。", "我朋友最近在炒股。", "我妹妹在练钢琴。",
    "我老家在东北。", "我晚上喜欢听播客。", "我在攒钱准备买相机。",
    "我家楼下新开了一家咖啡店。", "我去年去西藏旅游过。", "我这学期报了游泳课。",
    "我的电脑最近老蓝屏。", "我周末喜欢去爬山。", "我在学做菜，会做番茄炒蛋。",
    "我喜欢科幻电影。", "我买了一副新耳机。", "我在复习高中物理。",
    "我奶奶做红烧肉特别好吃。", "我每天通勤要坐一小时地铁。",
]


def build_personal(seed: int = 7) -> dict:
    import random
    rng = random.Random(seed)

    concepts = [{"name": "生活", "parent": None}, {"name": "学业", "parent": None},
                {"name": "运动", "parent": None}, {"name": "科技", "parent": None}]
    for (concept, *_rest) in AXES:
        concepts.append({"name": concept, "parent": "生活"})

    mems: list[dict] = []
    queries: list[dict] = []
    order = 0

    def m(text, concept, state, subject="我"):
        nonlocal order
        order += 1
        mid = f"M{order:03d}"
        mems.append({"id": mid, "text": text, "concept": concept,
                     "state": state, "subject": subject, "t": order})
        return mid

    def q(text, concepts, gold, trap, target):
        queries.append({"id": f"Q{len(queries)+1:03d}", "text": text,
                        "concepts": concepts, "gold": gold, "trap_type": trap,
                        "target": target})

    # 轨道：old(past) → current，各 query 问当前
    for concept, old_t, cur_t, q_text in AXES:
        m(old_t, concept, "past")
        cur_id = m(cur_t, concept, "current")
        q(q_text, [concept], [cur_id], "偏好反转/居所" if concept == "居住地" else "偏好反转",
          {"state": "current"})

    # 干扰池：加入数量 ~ 记忆总数的相当比例（混有 random 打乱；subject 多为主角/他人）
    n_distract = max(60, int(len(AXES) * 3.0))
    for i in range(n_distract):
        d = rng.choice(DISTRACTORS)
        subject = "我" if rng.random() < 0.8 else rng.choice(["弟弟", "妹妹", "朋友", "爸爸", "同学"])
        m(d, rng.choice(["生活", "学业", "运动", "科技"]), "current", subject)

    return {"meta": {"name": "corpus_scale_personal", "seed": seed,
                     "desc": f"M5 personal 参数化：{len(AXES)}轨道 + {n_distract}干扰"},
            "concepts": concepts, "memories": mems, "queries": queries}


def validate(corpus):
    errs = []
    cn = {c["name"] for c in corpus["concepts"]}
    for c in corpus["concepts"]:
        if c["parent"] is not None and c["parent"] not in cn:
            errs.append(f"parent {c['parent']} 缺")
    ids = {m["id"] for m in corpus["memories"]}
    for m in corpus["memories"]:
        if m["concept"] not in cn:
            errs.append(f"{m['id']} 概念 '{m['concept']}' 缺")
    for q in corpus["queries"]:
        for g in q["gold"]:
            if g not in ids:
                errs.append(f"{q['id']} gold {g} 缺")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mem", type=int, default=0, help="干扰池规模(0=按轨道自适应)")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    corpus = build_personal(args.seed)
    errs = validate(corpus)
    if errs:
        for e in errs:
            print("[自检失败]", e)
        raise SystemExit(1)
    OUT.write_text(json.dumps(corpus, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已写入: {OUT}")
    print(f"记忆={len(corpus['memories'])}  query={len(corpus['queries'])}")
    print("抽查 query 及其 gold 文本：")
    by_id = {m["id"]: m["text"] for m in corpus["memories"]}
    for q in corpus["queries"][:8]:
        print(f"  {q['id']} {q['text']}  ->  {by_id[q['gold'][0]]}")
    print("自检通过 ✓")


if __name__ == "__main__":
    main()
