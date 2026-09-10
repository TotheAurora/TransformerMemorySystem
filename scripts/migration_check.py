# -*- coding: utf-8 -*-
"""换机迁移检查 —— 确认"带走什么、到新机重建什么、有无遗漏/风险"。

用途：到机 / 换机前跑一次，输出可带走清单 + 需重建清单 + **实测风险项**。

⚠️ 设计原则（2026-09-10 修订）：
    风险项一律**运行时探测**（.git / remote / 网络），**不写死结论**。
    原因：本脚本曾硬编码"无 .git / GitHub 不通"，在换机后全部过期，
    导致同一次运行里 [1] 说"有 .git"、[7] 说"无 .git"自相矛盾。

用法: uv run python scripts/migration_check.py
      uv run python scripts/migration_check.py --no-net   # 跳过联网探测（离线时用）
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".venv", "models", "__pycache__", ".git"}
SKIP_EXT = {".7z", ".zip", ".pyc"}
QWEN_BYTES = 3087467144


def _fix_stdout() -> None:
    """Windows 控制台默认 GBK，打印 ✅/🔴 会 UnicodeEncodeError。"""
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    except (AttributeError, OSError):
        pass


def _git(*args: str, timeout: int = 12) -> tuple[int, str]:
    """跑一条 git 命令，返回 (returncode, 输出)。失败不抛异常。"""
    try:
        r = subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, timeout=timeout
        )
    except subprocess.TimeoutExpired:
        return 124, "超时"
    except FileNotFoundError:
        return 127, "git 未安装"
    out = (r.stdout or b"").decode("utf-8", "replace").strip()
    err = (r.stderr or b"").decode("utf-8", "replace").strip()
    return r.returncode, out or err


def main() -> None:
    _fix_stdout()
    no_net = "--no-net" in sys.argv

    print("=" * 74)
    print("换机迁移检查")
    print("=" * 74)

    # ---------- 1. 本机 git 状态（探测）----------
    print("\n[1] 本机 git 状态（实测）")
    has_git = (ROOT / ".git").exists()
    print(f"  .git 存在: {'✅ 是' if has_git else '🔴 否（无版本历史 → 快照是唯一备份）'}")
    if has_git:
        rc, head = _git("log", "-1", "--format=%h %ad %s", "--date=short")
        print(f"  HEAD: {head if rc == 0 else f'读取失败(exit={rc})'}")
        rc, br = _git("rev-parse", "--abbrev-ref", "HEAD")
        print(f"  分支: {br if rc == 0 else '未知'}")
        rc, remote = _git("remote", "get-url", "origin")
        print(f"  remote origin: {remote if rc == 0 else '🔴 未配置'}")
        rc, dirty = _git("status", "--porcelain")
        if rc == 0:
            n = len([x for x in dirty.splitlines() if x.strip()])
            flag = "🔴 有未提交产出" if n else "✅ 干净"
            print(f"  未提交变更: {n} 项  {flag}")
        rc, cnt = _git("rev-list", "--left-right", "--count", "origin/main...HEAD")
        if rc == 0 and cnt:
            behind, ahead = (cnt.split() + ["?", "?"])[:2]
            print(f"  与 origin/main 差异: 落后 {behind} / 领先 {ahead}")
            if ahead not in ("0", "?"):
                print("    ⚠️ 有未推送提交 → 试验机 clone 不到它们")

    # ---------- 2. 可带走（进仓库/快照）----------
    carried, carry_bytes = [], 0
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.suffix in SKIP_EXT:
            continue
        carried.append(p.relative_to(ROOT))
        carry_bytes += p.stat().st_size
    print(f"\n[2] 可带走（仓库内）: {len(carried)} 文件 / {carry_bytes/1e6:.2f} MB")
    bydir: dict[str, int] = {}
    for r in carried:
        top = r.parts[0] if len(r.parts) > 1 else "(根)"
        bydir[top] = bydir.get(top, 0) + 1
    for k in sorted(bydir, key=lambda x: -bydir[x]):
        print(f"    {k:<16} {bydir[k]:>4} 文件")

    # ---------- 3. 新机需重建 ----------
    print("\n[3] 需在新机重建（不入库）")
    for d in ("models", ".venv"):
        p = ROOT / d
        if p.exists():
            sz = sum(f.stat().st_size for f in p.rglob("*") if f.is_file())
            print(f"    {d:<10} {sz/1e6:>9.1f} MB")
        else:
            print(f"    {d:<10} {'不存在（新机正常）':>12}")
    print("    ↑ models: 按 SETUP §5.1 重下 | .venv: uv sync（仅在缺失/损坏时）")
    legacy = ROOT / "models" / "qwen"   # llama-cpp 时代残留目录（gguf + 未完成下载残档）
    if legacy.exists():
        gb = sum(f.stat().st_size for f in legacy.rglob("*") if f.is_file()) / 1e9
        inc = list(legacy.rglob("*.incomplete"))
        print(f"    🗑 死重: models/qwen/ 共 {gb:.2f} GB —— llama-cpp 已弃用，**整目录可删**"
              f"（含 {len(inc)} 个 .incomplete 残档）")

    # ---------- 4. 关键文件核对 ----------
    print("\n[4] 关键文件核对（缺一不可）")
    critical = {
        "pyproject.toml": "依赖声明",
        "uv.lock": "依赖锁定（版本可复现）",
        "uv.toml": "清华镜像源配置",
        "scripts/sitecustomize_net_fix.py": "网络修复（venv 内那份会丢）",
        "scripts/download_qwen15_chunked.ps1": "Qwen 分块下载",
        "scripts/migration_check.py": "本脚本",
        "docs/principles/PRINCIPLES.md": "🔴 最高原则",
        "docs/principles/OPEN_ISSUES.md": "遗留问题清单",
        "docs/handoff/HANDOFF.md": "交接文档",
        "docs/env/SETUP_env_rebuild.md": "换机指引",
        "docs/env/MIGRATION_CHECKLIST.md": "迁移清单",
        "docs/spec/memory_unit_spec.md": "Memory Unit 定稿 v1.0",
        "README.md": "项目入口",
        "ROADMAP.md": "路线图",
        "EXPERIMENT_LOG.md": "实验记录",
    }
    miss = []
    for rel, why in critical.items():
        ok = (ROOT / rel).exists()
        print(f"    {'✅' if ok else '❌'} {rel:<48} {why}")
        if not ok:
            miss.append(rel)

    # ---------- 5. 模型权重 ----------
    print("\n[5] 模型权重（新机需重下）")
    q = ROOT / "models" / "qwen15" / "model.safetensors"
    if q.exists():
        b = q.stat().st_size
        print(f"    qwen15: {b} / {QWEN_BYTES} {'✅ 精确匹配' if b == QWEN_BYTES else '⚠️ 不匹配'}")
    else:
        print("    qwen15: 未下载（新机按 SETUP §5.1 脚本重下）")
    if (ROOT / "models").exists():
        n = len(list((ROOT / "models").rglob("*.onnx")))
        print(f"    bge: {'✅ 已缓存' if n else '首次运行自动下（~90MB）'}")

    # ---------- 6. 两机操作步骤 ----------
    print("\n[6] 操作步骤（按你在哪台机器选）")
    print("  ▸ 试验机(i5，从 GitHub 拉，用完即弃)：")
    print("      1) git clone https://github.com/Cloudtrace0/TransformerMemorySystem.git REPO_ROOT")
    print("      2) git log --oneline -3        ← 🔴 先确认是最新提交，别拿旧版跑实验")
    print("      3) uv sync")
    print("      4) uv run python scripts\\migration_check.py")
    print("      5) uv run python experiments\\001_addressing\\l0_e2e_selftest.py   （须 = 1.000）")
    print("      6) 需 Qwen：powershell -File scripts\\download_qwen15_chunked.ps1")
    print("      7) 🔴 跑完回传：git add -A && git commit && git push（不通则 U 盘拷回 data/ docs/）")
    print("  ▸ 固定机(i3，数据之家，本地已有仓库)：")
    print("      1) cd D:\\Project\\TransformerMemorySystem\\Workplace\\TransformerMemorySystem")
    print("      2) git status && git log --oneline -3")
    print("      3) git pull origin main        （拿试验机回传的产出）")
    print("      4) uv sync                     （仅当 .venv 丢失/损坏）")
    print("      5) uv run python scripts\\migration_check.py")
    print("      ⚠️ 别在这台跑 Qwen（~52s/句）；只跑分析类脚本")

    # ---------- 7. 风险（运行时探测，不写死）----------
    print("\n[7] 风险项（实测）")
    risks = 0

    if not has_git:
        print("    🔴 无 .git：本机内容全靠快照，**务必确认快照是最新的**")
        risks += 1
    else:
        rc, dirty = _git("status", "--porcelain")
        n = len([x for x in dirty.splitlines() if x.strip()]) if rc == 0 else -1
        if n > 0:
            print(f"    🔴 有 {n} 项未提交：换机/开工前先 commit + push（否则试验机拿不到）")
            risks += 1
        else:
            print("    ✅ git 干净，无未提交产出")

    if no_net:
        print("    ⏭ 网络探测已跳过（--no-net）")
    else:
        print("    ⏳ 探测 GitHub 可达性…（最多 12s）")
        rc, out = _git("ls-remote", "--exit-code", "--quiet", "origin", "HEAD")
        if rc == 0:
            print("    ✅ GitHub 直连可达（git ls-remote exit=0）→ 可 push/pull")
        elif rc == 124:
            print("    ⚠️ GitHub 探测超时：网络可能受限 → 用 U 盘回传（MIGRATION §3.5）")
            risks += 1
        else:
            print(f"    ⚠️ GitHub 不可达（exit={rc}）→ 用 U 盘回传（MIGRATION §3.5）")
            risks += 1

    sc = ROOT / ".venv" / "Lib" / "site-packages" / "sitecustomize.py"
    if sc.exists():
        print("    ℹ️ sitecustomize.py 已装（网络补丁生效中）")
    else:
        print("    ℹ️ sitecustomize.py 未装 —— **当前不需要就别装**（SETUP §5.2.1 是旧机症状）")

    # Cherry 会话目录名 = 会话启动时的工作目录转义（":" 和 "\" 都换成 "-"）
    cherry_root = Path.home() / "AppData/Roaming/CherryStudio/Data/Agents/.claude/projects"
    if cherry_root.exists():
        escaped = str(ROOT.parent).replace(":", "-").replace("\\", "-")
        proj = cherry_root / escaped
        if proj.exists():
            n = len(list(proj.rglob("*.jsonl")))
            print(f"    ⚠️ 本项目会话 transcript 在仓库外（{proj.name} 下 {n} 个）：换机前须导出到 docs/sessions/")
            risks += 1
        else:
            print(f"    ℹ️ 未找到本项目会话目录（{escaped}）——如在别的 agent 下跑，请自行确认导出")

    print("\n" + "=" * 74)
    if miss:
        print(f"❌ 缺失关键文件 {len(miss)} 个: {miss}")
    else:
        print("✅ 关键文件齐全")
    print(f"   风险项：{risks} 项需处理" if risks else "   风险项：无")
    print("=" * 74)


if __name__ == "__main__":
    main()
