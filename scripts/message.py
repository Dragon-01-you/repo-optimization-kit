#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""message.py — L2 信息架构：一句话 → 三支柱 → 每条一证据 → 每个异议一回应。

为什么需要这一层：
  README 有 19 个 H2 不等于有信息架构。读者（和 AI）需要一个**可复述的骨架**：
  一句话记住、三句话解释、每个 claim 挂着证据、每个怀疑有答案。

三层梯度（message ladder）：
  L1 一句话    ≤25 汉字 / ≤12 英文词，能独立复述
  L2 三支柱    每根一句话，各自挂一个可验证证据
  L3 一段      把三支柱连起来说，80–150 字

用法:
  python3 scripts/message.py --brief message.json --out MESSAGE.md
  python3 scripts/message.py --lint MESSAGE.md
  python3 scripts/message.py --template > message.template.json

退出码: 0 通过 / 1 有阻塞问题 / 2 用法错误
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MAX_PILLARS = 3
MIN_OBJECTIONS = 5
PROOF_TYPES = {
    "benchmark": "自测基准（附命令，可复跑）",
    "third-party": "第三方评测 / 外部引用",
    "reproducible": "可复现案例（附原始数据）",
    "audit": "审计 / 安全报告",
    "none": "无证据（不合格）",
}
REQUIRED_SECTIONS = ["一句话", "三支柱", "异议回应", "不是什么", "复述测试"]


def cjk_len(s: str) -> int:
    """中文按字计，英文按词计，取较大值作为「记忆成本」。"""
    s = s or ""
    zh = len(re.findall(r"[\u4e00-\u9fff]", s))
    en = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))
    return max(zh, en)


def check(b: dict) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []

    one = b.get("one_sentence") or ""
    if not one:
        errs.append("缺一句话")
    else:
        n = cjk_len(one)
        if n > 25:
            errs.append(f"一句话 {n} 个单位，超过 25——记不住。砍到只留最硬的一点")
        elif n > 18:
            warns.append(f"一句话 {n} 个单位，偏长（目标 ≤18）")

    pillars = b.get("pillars") or []
    if len(pillars) < 2:
        errs.append("支柱少于 2 根——说不清差异")
    if len(pillars) > MAX_PILLARS:
        errs.append(f"支柱 {len(pillars)} 根，超过 {MAX_PILLARS}——读者只能记住三根")
    titles = [p.get("title", "") for p in pillars]
    if len(set(titles)) != len(titles):
        errs.append("支柱标题重复")
    for i, p in enumerate(pillars, 1):
        if not p.get("claim"):
            errs.append(f"支柱 {i} 缺 claim（一句话说清它凭什么）")
        pt = (p.get("proof_type") or "none").lower()
        if pt not in PROOF_TYPES:
            errs.append(f"支柱 {i} 的 proof_type「{pt}」不在 {list(PROOF_TYPES)} 内")
        if pt == "none" or not p.get("proof"):
            errs.append(f"支柱 {i}「{p.get('title', '?')}」没有证据——"
                        "claim 没有证据只是宣称")
        if p.get("claim") and cjk_len(p["claim"]) > 30:
            warns.append(f"支柱 {i} 的 claim 偏长（{cjk_len(p['claim'])}），一句话更好")

    obs = b.get("objections") or []
    if len(obs) < MIN_OBJECTIONS:
        errs.append(f"异议少于 {MIN_OBJECTIONS} 条——真实怀疑不止两三条")
    for i, o in enumerate(obs, 1):
        if not o.get("q") or not o.get("a"):
            errs.append(f"异议 {i} 缺问题或回答")

    if len(b.get("not_this") or []) < 1:
        warns.append("没写「不是什么」——读者会用错误的品类理解你")
    return errs, warns


def ladder(b: dict) -> dict:
    """三级梯度：一句话 / 三句话 / 一段。"""
    one = b.get("one_sentence") or ""
    claims = [p.get("claim", "") for p in (b.get("pillars") or [])]
    three = "；".join(c for c in claims if c)
    para = f"{one} {three}。" if three else one
    return {"one": one, "three": three, "para": para}


def render(b: dict) -> str:
    L: list[str] = []
    a = L.append
    lad = ladder(b)
    a(f"# 信息架构 · {b.get('product', '?')}")
    a("")
    a("> 一个人的记忆容量是三根支柱。超过三根，等于没有重点。")
    a("")

    a("## 一句话")
    a("")
    a(f"**{lad['one']}**")
    a("")
    a(f"记忆成本：{cjk_len(lad['one'])} 个单位（目标 ≤18，上限 25）")
    a("")

    a("## 三支柱")
    a("")
    for i, p in enumerate(b.get("pillars") or [], 1):
        pt = (p.get("proof_type") or "none").lower()
        a(f"### {i}. {p.get('title', '?')}")
        a("")
        a(f"- **主张**：{p.get('claim', '—')}")
        a(f"- **证据**：{p.get('proof', '—')}")
        a(f"- **证据类型**：{PROOF_TYPES.get(pt, pt)}")
        a("")

    a("## 异议回应")
    a("")
    a("客户不买，通常不是没被说服，而是有一个没说出口的疑问。")
    a("")
    a("| # | 他们的疑问 | 我们的回答 |")
    a("|---|---|---|")
    for i, o in enumerate(b.get("objections") or [], 1):
        a(f"| {i} | {o.get('q', '—')} | {o.get('a', '—')} |")
    a("")

    a("## 不是什么")
    a("")
    for x in b.get("not_this") or ["{写 2–3 条明确的误解，主动纠正}"]:
        a(f"- 不是 {x}")
    a("")

    a("## 复述测试")
    a("")
    a("把上面三样拿给一个没参加过讨论的人，30 秒后让他复述：")
    a("")
    a("1. 这是给谁的？")
    a("2. 它解决什么？")
    a("3. 它跟别的有什么不同？")
    a("")
    a("三问全中才算通过。命中率 <2/3 就回到「一句话」重写。")
    a("")
    return "\n".join(L)


def lint(path: Path) -> tuple[list[str], list[str]]:
    text = path.read_text(encoding="utf-8")
    errs, warns = [], []
    heads = re.findall(r"^##\s+(.+)$", text, re.M)
    for sec in REQUIRED_SECTIONS:
        if not any(sec in h for h in heads):
            errs.append(f"缺章节：## {sec}")
    if re.search(r"\{[^}\n]{4,}\}", text):
        errs.append("有未填的 {占位}")
    n_pillar = len(re.findall(r"^###\s+\d+\.", text, re.M))
    if n_pillar > MAX_PILLARS:
        errs.append(f"文档里有 {n_pillar} 根支柱，超过 {MAX_PILLARS}")
    if "证据：—" in text or "证据**：—" in text:
        errs.append("有支柱没有证据")
    return errs, warns


def main() -> int:
    ap = argparse.ArgumentParser(description="L2 信息架构：一句话 → 三支柱 → 证据 → 异议")
    ap.add_argument("--brief", help="输入 message.json")
    ap.add_argument("--out", help="输出 MESSAGE.md")
    ap.add_argument("--lint", metavar="FILE")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--template", action="store_true")
    args = ap.parse_args()

    if args.template:
        print(json.dumps({
            "product": "你的项目名",
            "one_sentence": "给 {群体} 的 {是什么}：它 {最硬的一点}",
            "pillars": [
                {"title": "支柱一", "claim": "一句话说清凭什么",
                 "proof": "可验证证据（数字/链接/命令）", "proof_type": "benchmark"},
                {"title": "支柱二", "claim": "…", "proof": "…", "proof_type": "reproducible"},
                {"title": "支柱三", "claim": "…", "proof": "…", "proof_type": "third-party"},
            ],
            "objections": [
                {"q": "真实疑问 1", "a": "直接回答"},
            ],
            "not_this": ["某个容易混淆的东西"],
        }, ensure_ascii=False, indent=2))
        return 0

    if args.lint:
        p = Path(args.lint)
        if not p.exists():
            print(f"文件不存在: {p}", file=sys.stderr)
            return 2
        errs, warns = lint(p)
        for e in errs:
            print(f"[x] {e}")
        for w in warns:
            print(f"[!] {w}")
        if not errs and not warns:
            print("[+] 信息架构通过")
        return 0 if not errs else 1

    if not args.brief:
        ap.print_help()
        return 2
    b = json.loads(Path(args.brief).read_text(encoding="utf-8"))
    errs, warns = check(b)
    if args.check:
        print(json.dumps({"errors": errs, "warnings": warns,
                          "ready": not errs}, ensure_ascii=False, indent=2))
        return 0 if not errs else 1
    for e in errs:
        print(f"[x] {e}")
    for w in warns:
        print(f"[!] {w}")
    if not errs and not warns:
        print("[+] 信息架构通过")
    if args.out:
        Path(args.out).write_text(render(b), encoding="utf-8")
        print(f"\n[+] 已写入 {args.out}")
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
