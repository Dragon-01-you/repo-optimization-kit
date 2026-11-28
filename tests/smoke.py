#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""冒烟测试：不联网、不依赖第三方库（PIL/Chrome 相关脚本只测 --help）。

用法: python3 tests/smoke.py
退出码: 0 全过 / 1 有失败
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
CORE = ["positioning", "message", "voice", "launch", "metrics", "audit",
        "benchmark", "render_svg"]
# 这两个要 Pillow，是可选依赖：没装就跳过，不算失败（CI 里会装上，所以 CI 一定测到）
MEDIA = ["make_terminal_gif", "crop_social_preview"]

ok = 0
skipped = []
fail = []


def have_pil() -> bool:
    try:
        import PIL  # noqa: F401
    except ImportError:
        return False
    return True


def run(args, **kw):
    return subprocess.run([sys.executable, *args], capture_output=True,
                          text=True, timeout=60, **kw)


def check(name, cond, detail=""):
    global ok
    if cond:
        ok += 1
        print(f"  [PASS] {name}")
    else:
        fail.append(name)
        print(f"  [FAIL] {name}" + (f" — {detail}" if detail else ""))


def main() -> int:
    print("[1] 每个脚本都能 --help")
    pil = have_pil()
    for s in CORE:
        r = run([str(SCRIPTS / f"{s}.py"), "--help"])
        check(f"{s}.py --help", r.returncode == 0, r.stderr[-200:])
    for s in MEDIA:
        if not pil:
            skipped.append(s)
            print(f"  [SKIP] {s}.py --help — 需要 Pillow（可选依赖）")
            continue
        r = run([str(SCRIPTS / f"{s}.py"), "--help"])
        check(f"{s}.py --help", r.returncode == 0, r.stderr[-200:])

    print("[2] 模板都能输出合法 JSON")
    with tempfile.TemporaryDirectory() as tmp:
        for s in ("positioning", "message", "launch"):
            p = Path(tmp) / f"{s}.json"
            r = run([str(SCRIPTS / f"{s}.py"), "--template"])
            p.write_text(r.stdout, encoding="utf-8")
            try:
                json.loads(p.read_text(encoding="utf-8"))
                check(f"{s} --template", True)
            except Exception as e:  # noqa: BLE001
                check(f"{s} --template", False, str(e)[:120])

    print("[3] 示例文档通过各自的 lint")
    for name, script in (("examples/POSITIONING.xh.md", "positioning"),
                         ("examples/MESSAGE.xh.md", "message")):
        r = run([str(SCRIPTS / f"{script}.py"), "--lint", str(ROOT / name)])
        check(f"lint {name}", r.returncode == 0, r.stdout[-200:])

    print("[4] 错的输入必须判错（反向用例）")
    bad = {
        "product": "demo",
        "audience": {"name": "开发者", "self_label": "",
                     "gathering_places": []},
        "need": {"sentence": "希望有更高效的方案"},
        "status_quo": {"current_workaround": "", "tolerable": True},
        "alternatives": ["某个工具"],
        "attributes": [{"attribute": "能干活"}],
        "category": "",
    }
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "bad.json"
        p.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
        r = run([str(SCRIPTS / "positioning.py"), "--brief", str(p), "--check"])
        check("错误 brief 返回非零", r.returncode == 1)
        try:
            data = json.loads(r.stdout)
            check("四项全部判伪", not any(t["pass"] for t in data["tests"]))
        except Exception:  # noqa: BLE001
            check("四项全部判伪", False, "输出不是 JSON")

    print("[5] 文字体检能抓到 AI 味")
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "s.md"
        p.write_text("本产品赋能开发者，更高效、更稳定、更安全。"
                     "它不是工具，是伙伴！你有没有想过为什么？\n",
                     encoding="utf-8")
        r = run([str(SCRIPTS / "voice.py"), str(p), "--json"])
        try:
            data = json.loads(r.stdout)
            check("得分低于 80", data["score"] < 80, str(data["score"]))
            check("至少命中 3 类", len(data["by_kind"]) >= 3,
                  str(list(data["by_kind"])))
        except Exception:  # noqa: BLE001
            check("voice 输出 JSON", False)

    print(f"\n{ok} 通过，{len(fail)} 失败" + (f"，{len(skipped)} 跳过" if skipped else ""))
    if skipped:
        print("跳过项（需要 Pillow）：" + ", ".join(skipped))
    if fail:
        print("失败项：" + ", ".join(fail))
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main())
