# -*- coding: utf-8 -*-
"""L0（Q1）规则抽取 baseline：从单句抽 EMO 的 state/subject/concept，评测 vs gold。

阶段 A-1：规则/启发式（零下载、CPU 秒级）。先建"抽取质量基线"，暴露规则在
"概念归纳"上的短板，为阶段 A-2（本地小 LLM 泛化到自由句）提供对比数字。

state   ：中文时间信号词（以前/现在/最近/戒/改成…）
subject ：亲属/他人词，否则"我"
concept ：关键词/别名词典触发（启发式；"熬夜/早睡→作息"这类归一会失效，
          正是概念归纳难点 → 留模型阶段）

评测：对受控句（自带 gold）跑抽取，输出各字段准确率。
跑法：uv run python experiments/001_addressing/l0_rule.py
"""
from __future__ import annotations

import re

from scale_generate import AXES

# ---- 规则 ----
PAST_TRIG = ["以前", "以前总", "曾经", "顿顿", "总熬夜", "一直", "过去"]
CUR_TRIG = ["现在", "最近", "开始", "戒", "改成", "改", "搬到", "现在改", "不", "了"]
# 注：当前句常用"…了/不…了"，故这里放宽以 current 优先
SUBJ_MAP = {"弟弟": "弟弟", "妹妹": "妹妹", "朋友": "朋友", "爸爸": "爸爸",
            "妈妈": "妈妈", "同学": "同学", "室友": "室友", "表哥": "表哥",
            "邻居": "邻居"}
# concept：名字直接出现 + 别名触发
ALIAS = {
    "居住地": ["住", "搬", "北京", "上海"], "作息": ["熬夜", "早睡"],
    "运动习惯": ["跑步", "游泳"], "阅读习惯": ["纸质书", "电子书"],
    "甜食": ["甜食"], "咖啡": ["咖啡"], "辣": ["辣"],
    "运动习惯": ["跑步", "游泳"],
}
TOPIC_FALLBACK = ["数学", "雅思", "Python", "摄影", "写作", "英语", "编程"]


def extract_state(text: str) -> str:
    if any(t in text for t in CUR_TRIG):
        return "current"
    if any(t in text for t in PAST_TRIG):
        return "past"
    return "current"


def extract_subject(text: str) -> str:
    for k, v in SUBJ_MAP.items():
        if k in text:
            return v
    return "我"


def extract_concept(text: str) -> str | None:
    # 先名字直接匹配各轴 concept（AXES concept 名多不在句中，走 alias 为主）
    for concept, triggers in ALIAS.items():
        if any(t in text for t in triggers):
            return concept
    for name in TOPIC_FALLBACK:
        if name.lower() in text.lower():
            return name
    return None


# ---- 评测集：由 AXES 轨道句构造（自带 gold）+ 若干主体句 ----
def build_evalset():
    items = []
    for concept, old_t, cur_t, _ in AXES:
        items.append({"text": old_t, "concept": concept, "state": "past", "subject": "我"})
        items.append({"text": cur_t, "concept": concept, "state": "current", "subject": "我"})
    # 主体句
    items += [
        {"text": "我弟弟最近在打篮球。", "concept": "篮球", "state": "current", "subject": "弟弟"},
        {"text": "我朋友是业余围棋高手。", "concept": "围棋", "state": "current", "subject": "朋友"},
        {"text": "我的猫叫小白。", "concept": "宠物", "state": "current", "subject": "我"},
    ]
    return items


def main():
    items = build_evalset()
    stat = {"state": 0, "subject": 0, "concept": 0}
    n = len(items)
    state_fail = []
    for it in items:
        stat["state"] += (extract_state(it["text"]) == it["state"])
        stat["subject"] += (extract_subject(it["text"]) == it["subject"])
        pred_c = extract_concept(it["text"])
        hit = (pred_c == it["concept"])
        stat["concept"] += hit
        if not hit:
            state_fail.append((it["text"], it["concept"], pred_c))
    print(f"L0 规则抽取基线（句数={n}）：")
    for k in ("state", "subject", "concept"):
        print(f"  {k:>7} 准确率 = {stat[k]}/{n} = {stat[k]/n:.3f}")
    print("\nconcept 判错示例（暴露规则/归一短板）：")
    for text, gold, pred in state_fail[:12]:
        print(f"  gold={gold:<5} pred={pred}  | {text}")


if __name__ == "__main__":
    main()
