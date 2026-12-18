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
        "benchmark", "render_svg", "discoverability"]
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

    print("[4b] 定位必须过人工确认闸门（项目所有者确认，AI 不得自定）")
    good = {
        "product": "demo",
        "one_liner": "给独立开发者的命令行验真工具",
        "category": "API 验真",
        "audience": {
            "name": "接海外单的独立开发者",
            "self_label": "接私活的",
            "gathering_places": ["r/LLMDevs", "V2EX 酷工作节点"],
            "unavoidable_constraint": "客户合同写死了模型名，自己没有海外信用卡",
        },
        "need": {"sentence": "客户指定用 GPT-5，我手上只有中转站的 key",
                 "consequence": "交付了掉包模型，返工退款丢客户"},
        "status_quo": {"current_workaround": "手打几道题试探、问群友", "tolerable": False},
        "alternatives": ["手打几道题试探", "问群友", "什么都不做"],
        "alternative_notes": {"什么都不做": {"why": "省事", "fails": "翻车赔钱"}},
        "attributes": [
            {"attribute": "本地探针", "value": "能拿出证据", "proof": "JSON 落盘"},
            {"attribute": "零遥测", "value": "key 不出本机", "proof": "只监听 127.0.0.1"},
        ],
        "not_for": ["想找最便宜中转站的人", "需要 7×24 监控的团队"],
    }
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "good.json"
        p.write_text(json.dumps(good, ensure_ascii=False), encoding="utf-8")
        r = run([str(SCRIPTS / "positioning.py"), "--brief", str(p), "--check"])
        check("未确认的定位 --check 返回非零", r.returncode == 1, r.stdout[-200:])
        out = Path(tmp) / "POSITIONING.md"
        r = run([str(SCRIPTS / "positioning.py"), "--brief", str(p), "--out", str(out)])
        check("未确认的定位拒绝写 POSITIONING.md", r.returncode == 1 and not out.exists())
        good["confirmation"] = {"confirmed_by": "测试所有者", "confirmed_at": "2026-12-18"}
        p.write_text(json.dumps(good, ensure_ascii=False), encoding="utf-8")
        r = run([str(SCRIPTS / "positioning.py"), "--brief", str(p), "--check"])
        check("已确认的定位 --check 通过", r.returncode == 0, r.stdout[-200:])
        r = run([str(SCRIPTS / "positioning.py"), "--brief", str(p), "--out", str(out)])
        check("已确认的定位能写出", r.returncode == 0 and out.exists())
        r = run([str(SCRIPTS / "positioning.py"), "--lint", str(out)])
        check("已确认的定位通过 lint", r.returncode == 0, r.stdout[-200:])
        no_confirm = Path(tmp) / "POSITIONING.noconfirm.md"
        no_confirm.write_text(out.read_text(encoding="utf-8").replace("> 确认：", "> 说明："),
                              encoding="utf-8")
        r = run([str(SCRIPTS / "positioning.py"), "--lint", str(no_confirm)])
        check("缺确认行的定位文档 lint 报错", r.returncode == 1, r.stdout[-200:])

    print("[4c] 可得性：描述前 100 字符必须有检索词（离线模式，不联网）")
    # 真实踩到的坑：描述里只有自造词，GitHub 默认搜索完全不认
    selfmade = "XH-思维稿桌 (xh-draftboard) · 本地优先思维画布（自由脚手架）"
    r = run([str(SCRIPTS / "discoverability.py"), "--desc", selfmade,
             "--keywords", "obsidian,json canvas,mcp"])
    check("自造词描述判不通过", r.returncode == 1, r.stdout[-200:])
    # 检索词压在开头才算通过
    good_desc = "JSON Canvas 1.0 + Obsidian compatible local-first thinking canvas. 思维画布"
    r = run([str(SCRIPTS / "discoverability.py"), "--desc", good_desc,
             "--keywords", "obsidian,json canvas"])
    check("检索词前置的描述通过", r.returncode == 0, r.stdout[-200:])
    # 词边界：不该把自造词内部片段当成命中
    late = "一个自造词产品 xmcpfoo"
    r = run([str(SCRIPTS / "discoverability.py"), "--desc", late,
             "--keywords", "mcp"])
    check("词边界不误命中", r.returncode == 1, r.stdout[-200:])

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
