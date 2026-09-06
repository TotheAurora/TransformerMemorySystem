# -*- coding: utf-8 -*-
"""L0-A2：用 Qwen2.5-1.5B(本地/CPU) 对受控句做概念归纳的全量评测。

对照：同一批受控句(与 l0_rule.py 的 A1 完全一致 = AXES 轨道句×2 + 3 主体句,共43句),
把 state/subject/concept 交给 Qwen 抽取,测准确率。目标:对比 A1 规则(concept≈.186)与 oracle 1.0。
诚实口径:concept 用"精确字符串==gold"打分(与 A1 同口径可对比);
同时把全部非精确命中的概念**逐条打印**,供人肉判断是真错还是"措辞不同但同轴"(避免 A1 的口径污染再现)。
state/subject:精确比对。

跑法(在项目根): uv run python experiments/001_addressing/l0_qwen_eval.py
"""
from __future__ import annotations

import json
import os
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

os.environ.setdefault("HF_HUB_OFFLINE", "1")  # 权重已本地

from l0_rule import build_evalset  # 复用 A1 评测集,保证同批句子

MODEL = "models/qwen15"

SYS = (
    "你是记忆整理助手。我给你一句用户的话,请判断它围绕哪个'概念/维度',并输出 JSON:"
    '{"concept":"用一个简短名词命名这句话谈论的那个维度(如:作息/居住地/甜食/跑步/奶茶/篮球/宠物),'
    '只要概括准确,不必用固定词表","state":"current(现在)或past(过去)",'
    '"subject":"句子主语是谁(如:我/弟弟/朋友)"}。只输出 JSON,不要其它文字。'
)


def load():
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, dtype=torch.float16, low_cpu_mem_usage=True
    )
    model.eval()
    print(f"[加载] tokenizer+model {time.time()-t0:.1f}s", flush=True)
    return tok, model


def ask(tok, model, text: str) -> str:
    msgs = [
        {"role": "system", "content": SYS},
        {"role": "user", "content": text},
    ]
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(prompt, return_tensors="pt").input_ids
    with torch.no_grad():
        out = model.generate(ids, max_new_tokens=80, do_sample=False)
    return tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True).strip()


def parse(ans: str) -> dict | None:
    try:
        # 去掉可能的 ```json 包裹或前后杂字,只取第一个 {..}
        s = ans[ans.index("{"): ans.rindex("}") + 1]
        d = json.loads(s)
        return {k: str(d.get(k, "")).strip() for k in ("concept", "state", "subject")}
    except Exception:
        return None


def main():
    tok, model = load()
    items = build_evalset()
    n = len(items)
    st = {"state": 0, "subject": 0, "concept": 0}
    parse_fail = 0
    concept_miss = []  # 非精确命中,供人肉判断口径
    t_all = 0.0
    rows = []
    for i, it in enumerate(items, 1):
        t0 = time.time()
        ans = ask(tok, model, it["text"])
        dt = time.time() - t0
        t_all += dt
        p = parse(ans)
        if p is None:
            parse_fail += 1
            rows.append({**it, "raw": ans, "parse": False})
            continue
        hit = {k: (p[k] == it[k]) for k in ("state", "subject", "concept")}
        for k in ("state", "subject", "concept"):
            st[k] += hit[k]
        if not hit["concept"]:
            concept_miss.append((it["text"], it["concept"], p["concept"]))
        rows.append({**it, "pred_state": p["state"], "pred_subject": p["subject"],
                     "pred_concept": p["concept"], "hit": hit})
        if i % 8 == 0 or i == n:
            print(f"[{i}/{n}] 累计概念精确命中 {st['concept']}  平均{dt:.1f}s/句", flush=True)

    print(f"\nL0-A2 Qwen 概念归纳评测 (受控句={n})  [{t_all/n:.1f}s/句, 总{t_all:.0f}s]")
    print(f"  state   精确 = {st['state']}/{n} = {st['state']/n:.3f}   (A1规则≈.953)")
    print(f"  subject 精确 = {st['subject']}/{n} = {st['subject']/n:.3f}   (A1规则=1.0)")
    print(f"  concept 精确 = {st['concept']}/{n} = {st['concept']/n:.3f}   (A1规则≈.186, oracle=1.0)")
    if parse_fail:
        print(f"  [警告] {parse_fail} 条输出未能解析成 JSON")

    print("\n=== concept 非精确命中逐条(判断:真错 vs 措辞不同但同轴)===")
    for text, gold, pred in concept_miss:
        print(f"  gold={gold:<6} pred={pred or '<空>':<10} | {text}")

    # 落盘:每句预测(论文可复现)
    import json as _json
    from pathlib import Path
    out = Path("data/eval/l0_qwen_evalset.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        _json.dumps({"n": n, "items": rows,
                     "acc": {k: f"{st[k]}/{n}" for k in st}}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(f"\n[已落盘] {out}")


if __name__ == "__main__":
    main()
