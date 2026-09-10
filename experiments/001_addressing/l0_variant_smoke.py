# -*- coding: utf-8 -*-
"""变体提示词单段冒烟:确认 v1/v2/v3 都能跑通 + JSON 可解析,再投全量。

用法:uv run python experiments/001_addressing/l0_variant_smoke.py
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, str(Path(__file__).parent))

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

import l0_prompt_variants as M

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL = "models/qwen15"

TEXT = "我以前总熬夜到凌晨，最近开始十一点就睡了。"
GOLD = "作息 / past+current"


def main() -> None:
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16, low_cpu_mem_usage=True)
    model.eval()
    print(f"输入: {TEXT}\ngold: {GOLD}\n" + "=" * 60)

    for v in ("v1", "v2", "v3"):
        t0 = time.time()
        if v == "v3":
            first = M.gen(tok, model, [{"role": "system", "content": M.SYS_V0},
                                       {"role": "user", "content": M.DEMO_Q},
                                       {"role": "assistant", "content": M.DEMO_A},
                                       {"role": "user", "content": TEXT}])
            u0 = M.parse_array(first)
            print(f"[v3 第一遍] {first[:110]}")
            if u0 is not None:
                ans = M.gen(tok, model, [{"role": "system", "content": M.SYS_V3_REFINE},
                                         {"role": "user", "content": json.dumps(u0, ensure_ascii=False)}])
                units = M.parse_array(ans)
            else:
                ans, units = first, None
        else:
            ans = M.gen(tok, model, [{"role": "system", "content": M.VARIANTS[v]},
                                     {"role": "user", "content": M.DEMO_Q},
                                     {"role": "assistant", "content": M.DEMO_A},
                                     {"role": "user", "content": TEXT}])
            units = M.parse_array(ans)
        dt = time.time() - t0
        flag = "✅" if units is not None else "❌ 解析失败"
        print(f"[{v}] {dt:.0f}s  {flag}")
        if units:
            for u in units:
                print(f"     {u.get('concept')} | {u.get('state')} | {u.get('subject')}")
        else:
            print(f"     原始: {ans[:200]}")
        print("-" * 60)


if __name__ == "__main__":
    main()
