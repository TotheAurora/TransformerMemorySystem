# -*- coding: utf-8 -*-
"""L0-A3：段落级多-unit 提取(概念 + memory unit 原文)。

输入:data/synthetic/l0_scenarios_{tag}.json 里的一段段"情景"文本。
任务:Qwen 读一段,输出值得长期记住的多个记忆单元,每个 {concept,state,subject,text}。
刻意不告诉 Qwen "显式/隐式"——隐式 unit 是否被自发推出,是分析点。
落盘:data/eval/l0_scenarios_{tag}.out.json(逐段原文输出 + 解析后单元,供弱机分析)。

用法:uv run python experiments/001_addressing/l0_qwen_scenario.py --tag small
断点续跑(已有输出里跑过的段自动跳过,只补剩余):
    uv run python experiments/001_addressing/l0_qwen_scenario.py --tag big --resume
"""
from __future__ import annotations

import argparse
import json
import os
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

os.environ.setdefault("HF_HUB_OFFLINE", "1")
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL = "models/qwen15"

SYS = (
    "你是私人记忆整理助手。下面给你一段中文自述。请把其中关于'这个人'值得长期记住的稳定事实都整理出来，"
    "包括:习惯/偏好/常做的事、居住与工作、身体状况、与他人的关系，以及它们'过去 vs 现在'的状态变化。"
    "这里日常习惯和状态改变都算记忆，宁可多列也别漏。输出 JSON 数组,每一条是 "
    '{"concept":..., "state":..., "subject":..., "text":...}：'
    "concept 用最具体、可区分其他记忆的概念轴(如 作息/咖啡/甜食/居住地/篮球，避免'饮食/运动/娱乐'这类宽泛大类);"
    "state = current 或 past(说'以前/过去'用 past，'现在/最近'用 current);"
    "subject = 这句话主体是谁(我/弟弟/外婆/朋友等);"
    "text = 该记忆的一句话原文短句。允许多条。只输出 JSON 数组,不要其它文字。"
)


def load(tag: str):
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16, low_cpu_mem_usage=True)
    model.eval()
    print(f"[加载] {time.time()-t0:.1f}s", flush=True)
    scen = json.loads((PROJECT_ROOT / "data" / "synthetic" / f"l0_scenarios_{tag}.json").read_text("utf-8"))
    return tok, model, scen


# 仅演示"输出格式"的 few-shot 例子(与评测情景无关、且不含隐式,避免 cue 模型去推断隐式)
DEMO_Q = "我以前住在北京，去年搬到上海工作了。"
DEMO_A = ('[{"concept":"居住地","state":"past","subject":"我","text":"我以前住在北京"},'
          '{"concept":"居住地","state":"current","subject":"我","text":"去年搬到上海工作了"},'
          '{"concept":"工作","state":"current","subject":"我","text":"我在上海工作"}]')


def ask(tok, model, text: str) -> str:
    msgs = [
        {"role": "system", "content": SYS},
        {"role": "user", "content": DEMO_Q},
        {"role": "assistant", "content": DEMO_A},
        {"role": "user", "content": text},
    ]
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(prompt, return_tensors="pt").input_ids
    with torch.no_grad():
        out = model.generate(ids, max_new_tokens=260, do_sample=False)
    return tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True).strip()


def parse_array(ans: str):
    try:
        s = ans
        if "```" in s:
            s = s.split("```")[1].strip().lstrip("json").strip()
        i, j = s.index("["), s.rindex("]") + 1
        d = json.loads(s[i:j])
        if isinstance(d, list):
            return [u for u in d if isinstance(u, dict)]
        return None
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="small")
    ap.add_argument("--max", type=int, default=0, help="只跑前 N 段(0=全部)")
    ap.add_argument("--resume", action="store_true",
                    help="读取已有输出,跳过已跑过的段,只补剩余(结果按 gold 顺序合并)")
    args = ap.parse_args()
    tok, model, scen = load(args.tag)
    scenarios = scen["scenarios"]
    if args.max:
        scenarios = scenarios[:args.max]
    out = PROJECT_ROOT / "data" / "eval" / f"l0_scenarios_{args.tag}.out.json"

    # 断点续跑:已有结果的段直接复用,不再喂模型(避免全量重跑)
    prev: dict = {}
    if args.resume and out.exists():
        try:
            old = json.loads(out.read_text("utf-8"))
            prev = {r["id"]: r for r in old.get("results", []) if r.get("id")}
            print(f"[续跑] 已有 {len(prev)} 段,将跳过: {', '.join(sorted(prev))}", flush=True)
        except Exception as e:
            print(f"[续跑] 旧输出读取失败({e}),改为全量跑", flush=True)
            prev = {}

    results = []
    t_all = 0.0
    n_run = 0
    t_start = time.time()
    for k, sc in enumerate(scenarios, 1):
        sid = sc["id"]
        if sid in prev:
            results.append(prev[sid])  # 复用旧结果,保持 gold 顺序
            continue
        t0 = time.time()
        ans = ask(tok, model, sc["text"])
        dt = time.time() - t0
        t_all += dt
        n_run += 1
        units = parse_array(ans)
        results.append({"id": sid, "text": sc["text"],
                        "raw": ans, "units": units, "parse_ok": units is not None})
        print(f"[{k}/{len(scenarios)}] {sid}  ({dt:.0f}s)  累计{(time.time()-t_start)/60:.1f}min", flush=True)
        if units is None:
            print(f"  [解析失败] 原始: {ans[:120]}")
        else:
            for u in units:
                print(f"   -> {u.get('concept')} | {u.get('state')} | {u.get('subject')} | {u.get('text')}")
        # 增量落盘:每段写完即覆盖,防中断丢数据
        out.write_text(json.dumps({"tag": args.tag, "n": len(results),
                                   "results": results}, ensure_ascii=False, indent=2), "utf-8")
        print(flush=True)

    avg = f"{t_all/n_run:.0f}s/段" if n_run else "无新跑段"
    print(f"\n[完成] {out}  本次新跑{n_run}段, 平均{avg}, 总耗时{(time.time()-t_start)/60:.1f}min")


if __name__ == "__main__":
    main()
