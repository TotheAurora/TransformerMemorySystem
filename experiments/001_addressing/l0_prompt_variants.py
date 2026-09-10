# -*- coding: utf-8 -*-
"""L0 提示词迭代(待办 4):压概念粒度,看能否让 Qwen 少用大筐、多给可定位轴。

背景(2026-09-10 L0-A3 分析):基线 40 段 concept 可定位轴率 = 0.295,大筐率 = 0.705。
且现有 SYS 已明令禁止"饮食/运动/娱乐"这类大类,但模型吐的是
'常做的事/习惯/生活习惯' —— 禁令靶子与实际失效模式错位。

三个变体(只改 SYS,同一 40 段、同一贪心解码,便于对照):
  v1  扩充负例:明令禁止实测到的大筐词
  v2  schema 约束:给一份**手写**轴清单,要求从清单选,允许"其他"+自拟
      ⚠ 清单不取自测试集 gold(否则=答案泄漏)。这是"schema 约束抽取",
         与"从零归纳"是两个不同问题,须分开报(见 docs 报告)。
  v3  两遍自细化:第一遍照常抽 → 第二遍喂回,要求换成更具体轴名

用法:
    uv run python experiments/001_addressing/l0_prompt_variants.py --variant v1
    uv run python experiments/001_addressing/l0_prompt_variants.py --variant all
落盘:data/eval/l0_{variant}_big.out.json(不覆盖基线 l0_scenarios_big.out.json)
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL = "models/qwen15"

# ---------------- 基线 SYS(与 l0_qwen_scenario.py 逐字一致,勿改) ----------------
SYS_V0 = (
    "你是私人记忆整理助手。下面给你一段中文自述。请把其中关于'这个人'值得长期记住的稳定事实都整理出来，"
    "包括:习惯/偏好/常做的事、居住与工作、身体状况、与他人的关系，以及它们'过去 vs 现在'的状态变化。"
    "这里日常习惯和状态改变都算记忆，宁可多列也别漏。输出 JSON 数组,每一条是 "
    '{"concept":..., "state":..., "subject":..., "text":...}：'
    "concept 用最具体、可区分其他记忆的概念轴(如 作息/咖啡/甜食/居住地/篮球，避免'饮食/运动/娱乐'这类宽泛大类);"
    "state = current 或 past(说'以前/过去'用 past，'现在/最近'用 current);"
    "subject = 这句话主体是谁(我/弟弟/外婆/朋友等);"
    "text = 该记忆的一句话原文短句。允许多条。只输出 JSON 数组,不要其它文字。"
)

# ---------------- v1:把禁令的靶子换成"实测到的"大筐词 ----------------
SYS_V1 = (
    "你是私人记忆整理助手。下面给你一段中文自述。请把其中关于'这个人'值得长期记住的稳定事实都整理出来，"
    "包括:习惯/偏好/常做的事、居住与工作、身体状况、与他人的关系，以及它们'过去 vs 现在'的状态变化。"
    "这里日常习惯和状态改变都算记忆，宁可多列也别漏。输出 JSON 数组,每一条是 "
    '{"concept":..., "state":..., "subject":..., "text":...}：'
    "concept 必须是**具体到能区分不同记忆**的轴名。"
    "严禁使用这些笼统的筐:'常做的事'、'习惯'、'生活习惯'、'生活方式'、'爱好'、'身体状况'、"
    "'饮食'、'运动'、'娱乐'、'学习经历'、'教育'、'感受'。"
    "判断标准:如果这个 concept 也会被用来描述同一个人**另一件无关的事**，那它就太笼统，必须换掉。"
    "举例:'每天熬夜' → '作息'(不要写'常做的事');'爱喝咖啡' → '咖啡'(不要写'习惯');"
    "'每周去健身房' → '健身'(不要写'运动')。"
    "state = current 或 past(说'以前/过去'用 past，'现在/最近'用 current);"
    "subject = 这句话主体是谁(我/弟弟/外婆/朋友等);"
    "text = 该记忆的一句话原文短句。允许多条。只输出 JSON 数组,不要其它文字。"
)

# ---------------- v2:手写轴清单(schema 约束抽取) ----------------
# ⚠ 本清单为人工撰写,取自"常见的个人长期记忆领域"的通用划分,**不是**从测试集 gold 反推。
#   与 gold 概念存在不可避免的重叠(因为两者都在描述日常生活的轴),但清单不是由 gold 生成的。
AXES = [
    "睡眠作息", "起床时间", "午休", "饮食习惯", "主食偏好", "甜食", "零食", "碳酸饮料",
    "咖啡", "茶饮", "饮酒", "饮水", "外食", "烹饪", "饮食禁忌", "控糖", "体重",
    "运动项目", "健身", "跑步", "球类", "游泳", "滑雪", "太极", "户外活动", "身体状况",
    "视力", "慢性病", "就医", "职业", "工作单位", "职务", "学业阶段", "专业", "课程",
    "考试", "语言能力", "资格证书", "学习习惯", "阅读", "阅读载体", "研究方向",
    "居住地", "住所类型", "通勤", "出行方式", "驾驶", "旅行", "家庭成员", "朋友",
    "同事", "伴侣", "宠物", "社交活动", "游戏", "影视", "音乐", "乐器", "绘画",
    "摄影", "短视频", "收藏", "购物习惯", "理财", "电子设备", "目标计划", "情绪倾向",
]

SYS_V2 = (
    "你是私人记忆整理助手。下面给你一段中文自述。请把其中关于'这个人'值得长期记住的稳定事实都整理出来，"
    "包括:习惯/偏好/常做的事、居住与工作、身体状况、与他人的关系，以及它们'过去 vs 现在'的状态变化。"
    "这里日常习惯和状态改变都算记忆，宁可多列也别漏。输出 JSON 数组,每一条是 "
    '{"concept":..., "state":..., "subject":..., "text":...}：'
    "concept **必须从下面这份轴清单里挑一个最贴切的**(直接写清单里的词):\n"
    + "、".join(AXES) + "\n"
    "若清单里确实没有贴切的,才自拟一个同样具体的词,并保持与清单同等具体程度。"
    "禁止自己发明'常做的事/习惯/生活习惯/生活方式/爱好'这类笼统筐。"
    "state = current 或 past(说'以前/过去'用 past，'现在/最近'用 current);"
    "subject = 这句话主体是谁(我/弟弟/外婆/朋友等);"
    "text = 该记忆的一句话原文短句。允许多条。只输出 JSON 数组,不要其它文字。"
)

# ---------------- v3:第二遍自细化 ----------------
SYS_V3_REFINE = (
    "下面是一份从某段自述里整理出的记忆单元 JSON 数组。请**只修改 concept 字段**,"
    "把它换成一个**更具体、能区分不同记忆**的轴名(例如把'常做的事'改成'作息'或'健身',"
    "把'习惯'改成'咖啡'或'短视频');其余字段(state/subject/text)和条目数量**不要改动**。"
    "只输出修改后的 JSON 数组,不要其它文字。"
)

DEMO_Q = "我以前住在北京，去年搬到上海工作了。"
DEMO_A = ('[{"concept":"居住地","state":"past","subject":"我","text":"我以前住在北京"},'
          '{"concept":"居住地","state":"current","subject":"我","text":"去年搬到上海工作了"},'
          '{"concept":"工作","state":"current","subject":"我","text":"我在上海工作"}]')

VARIANTS = {"v1": SYS_V1, "v2": SYS_V2}


def parse_array(ans: str):
    try:
        s = ans
        if "```" in s:
            s = s.split("```")[1].strip().lstrip("json").strip()
        i, j = s.index("["), s.rindex("]") + 1
        d = json.loads(s[i:j])
        return [u for u in d if isinstance(u, dict)] if isinstance(d, list) else None
    except Exception:
        return None


def gen(tok, model, msgs, max_new: int = 260) -> str:
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(prompt, return_tensors="pt").input_ids
    with torch.no_grad():
        out = model.generate(ids, max_new_tokens=max_new, do_sample=False)
    return tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True).strip()


def run_variant(tok, model, scenarios, variant: str) -> list:
    out_path = PROJECT_ROOT / "data" / "eval" / f"l0_{variant}_big.out.json"
    results, t_all = [], 0.0
    t_start = time.time()
    for k, sc in enumerate(scenarios, 1):
        t0 = time.time()
        if variant == "v3":
            first = gen(tok, model, [{"role": "system", "content": SYS_V0},
                                     {"role": "user", "content": DEMO_Q},
                                     {"role": "assistant", "content": DEMO_A},
                                     {"role": "user", "content": sc["text"]}])
            units0 = parse_array(first)
            if units0 is None:
                ans, units = first, None
            else:
                ans = gen(tok, model, [{"role": "system", "content": SYS_V3_REFINE},
                                       {"role": "user", "content": json.dumps(units0, ensure_ascii=False)}])
                units = parse_array(ans)
                if units is None:          # 细化失败则退回第一遍,保留可用结果
                    ans, units = first, units0
        else:
            ans = gen(tok, model, [{"role": "system", "content": VARIANTS[variant]},
                                   {"role": "user", "content": DEMO_Q},
                                   {"role": "assistant", "content": DEMO_A},
                                   {"role": "user", "content": sc["text"]}])
            units = parse_array(ans)
        dt = time.time() - t0
        t_all += dt
        results.append({"id": sc["id"], "text": sc["text"], "raw": ans,
                        "units": units, "parse_ok": units is not None})
        print(f"[{variant} {k}/{len(scenarios)}] {sc['id']} ({dt:.0f}s) "
              f"累计{(time.time()-t_start)/60:.1f}min", flush=True)
        if units is None:
            print(f"   [解析失败] {ans[:100]}", flush=True)
        else:
            print("   -> " + " | ".join(f"{u.get('concept')}/{u.get('state')}/{u.get('subject')}"
                                        for u in units), flush=True)
        out_path.write_text(json.dumps({"tag": f"{variant}_big", "variant": variant,
                                        "sys": VARIANTS.get(variant, SYS_V0),
                                        "n": len(results), "results": results},
                                       ensure_ascii=False, indent=2), "utf-8")
    print(f"\n[{variant} 完成] {out_path}  平均{t_all/len(scenarios):.0f}s/段, "
          f"总{(time.time()-t_start)/60:.1f}min", flush=True)
    return results


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="v1", choices=["v1", "v2", "v3", "all"])
    args = ap.parse_args()

    scen = json.loads((PROJECT_ROOT / "data" / "synthetic" / "l0_scenarios_big.json")
                      .read_text("utf-8"))["scenarios"]
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16, low_cpu_mem_usage=True)
    model.eval()

    todo = ["v1", "v2", "v3"] if args.variant == "all" else [args.variant]
    for v in todo:
        run_variant(tok, model, scen, v)


if __name__ == "__main__":
    main()
