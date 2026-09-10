# -*- coding: utf-8 -*-
"""Qwen 权重可加载性 + 本机 CPU 推理速度实测(不跑评测,只验环境)。

用法:uv run python experiments/001_addressing/l0_a3_loadcheck.py
"""
from __future__ import annotations

import os
import time

os.environ["HF_HUB_OFFLINE"] = "1"

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "models/qwen15"


def main() -> None:
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(MODEL)
    print(f"[1] tokenizer  {time.time()-t0:.1f}s  vocab={tok.vocab_size}")

    t1 = time.time()
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, dtype=torch.float16, low_cpu_mem_usage=True)
    model.eval()
    dt_load = time.time() - t1
    print(f"[2] 模型加载   {dt_load:.1f}s  dtype={next(model.parameters()).dtype}")

    n = sum(p.numel() for p in model.parameters())
    mem = sum(p.numel() * p.element_size() for p in model.parameters()) / 1e9
    print(f"[3] 参数量     {n/1e9:.3f}B   权重内存 {mem:.2f} GB   "
          f"torch threads={torch.get_num_threads()}")

    # 单句推理计时(与 l0_qwen_scenario 同参:贪心,260 tokens 上限)
    msgs = [
        {"role": "system", "content": "你是私人记忆整理助手。只输出 JSON 数组。"},
        {"role": "user", "content": "我以前总熬夜到凌晨，最近开始十一点就睡了。"},
    ]
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(prompt, return_tensors="pt").input_ids
    print(f"[4] prompt tokens={ids.shape[1]}")

    # 先预热 1 次(排除首次 kernel 选择开销)
    with torch.no_grad():
        _ = model.generate(ids, max_new_tokens=16, do_sample=False)
    print("[5] 预热完成")

    for i in range(3):
        t = time.time()
        with torch.no_grad():
            out = model.generate(ids, max_new_tokens=160, do_sample=False)
        dt = time.time() - t
        n_new = out.shape[1] - ids.shape[1]
        print(f"[6] 第{i+1}次 160tok: {dt:.1f}s  ({n_new/dt:.1f} tok/s)")

    txt = tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True)
    print(f"[7] 输出示例: {txt[:200]}")


if __name__ == "__main__":
    main()
