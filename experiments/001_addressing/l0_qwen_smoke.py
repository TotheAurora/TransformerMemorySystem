"""Y 冒烟：加载 Qwen2.5-1.5B(CPU) 做概念归纳，测能不能跑 + 归得对不对 + 耗时。

验证 Y 路线可行性（对应 L0 的 concept 归纳）。小批受控句先测，别上全量。
内存提示：Qwen 1.5B fp16 约 3GB，CPU 加载需 ~3GB+；可用内存不足会 OOM，可先关程序。
"""
import os
import time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

os.environ.setdefault("HF_HUB_OFFLINE", "1")  # 权重已本地，断网可用

MODEL = "models/qwen15"

SYS = (
    "你是记忆整理助手。我给你一句用户的话，你判断它属于哪个'概念/维度'，并输出一个 JSON，"
    "格式：{\"concept\":\"所属概念，如 作息/居住地/饮食/运动/学习/健康\","
    "\"state\":\"current(现在) 或 past(过去)\",\"subject\":\"说话主体(如 我/弟弟/朋友)\"}。"
    "只输出 JSON，不要其它文字。"
)


def main() -> None:
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(MODEL)
    print(f"[tokenizer 加载] {time.time()-t0:.1f}s", flush=True)

    t0 = time.time()
    model = AutoModelForCausalLM.from_pretrained(
        MODEL,
        dtype=torch.float16,   # 省内存：fp16
        low_cpu_mem_usage=True,
    )
    model.eval()
    print(f"[模型加载] {time.time()-t0:.1f}s", flush=True)

    cases = [
        "我以前总熬夜到凌晨。",
        "我现在戒糖了，改喝无糖茶。",
        "我弟弟喜欢打篮球。",
    ]

    for text in cases[:1]:   # 先只测 1 句，确认可行与耗时
        msgs = [
            {"role": "system", "content": SYS},
            {"role": "user", "content": text},
        ]
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        input_ids = tok(prompt, return_tensors="pt").input_ids
        t0 = time.time()
        with torch.no_grad():
            out = model.generate(input_ids, max_new_tokens=60, do_sample=False)
        ans = tok.decode(out[0][input_ids.shape[1]:], skip_special_tokens=True)
        print(f"\n输入: {text}\n输出: {ans}\n耗时: {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
