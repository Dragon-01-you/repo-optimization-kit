#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""positioning.py — L1 定位：四真四伪自检 + 竞争替代品地图 + 定位文档生成与校验。

理论来源（顺序即方法，不可调换）：
  1. April Dunford《Obviously Awesome》五步：竞争替代品 → 独有属性 → 价值 → 谁最在意 → 市场品类
  2. Seth Godin 最小可行市场：只对一群人说，别的人照样能用
  3. Ehrenberg-Bass 双重危机：定位收窄，分发放宽——收窄不等于只服务一小撮

四个判定（全部通过才算「真」）：
  A 群体真实  有人自称、有聚集地、会互相说「我们这种人」
  B 约束不可选  身体特性、平台规则、期限、法规——不是偏好/态度/愿望
  C 需求独立  一句话、有具体后果、把产品拿掉这句话仍成立
  D 现状难受  现在正用某种笨办法凑合，且受不了

人工确认闸门（v3.1，硬约束）：
  定位归项目所有者，不归 AI。brief 必须带 confirmation.confirmed_by 与
  confirmation.confirmed_at（YYYY-MM-DD）：
  - --check 缺确认判不通过（exit 1）
  - --out 未确认直接拒绝写 POSITIONING.md
  - --lint 要求文档里有 `> 确认：<所有者> 于 <YYYY-MM-DD> 确认` 一行

用法:
  python3 scripts/positioning.py --brief brief.json --out POSITIONING.md
  python3 scripts/positioning.py --lint POSITIONING.md
  python3 scripts/positioning.py --brief brief.json --check      # 四真四伪 + 确认闸门，不写文件
  python3 scripts/positioning.py --template > brief.template.json

退出码: 0 通过 / 1 有阻塞问题 / 2 用法错误
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# ---- 身份大类词：不是群体，出现即判伪 ----
CATEGORY_WORDS = [
    "所有人", "任何人", "大家", "用户", "开发者", "程序员", "企业", "团队",
    "小白", "新手", "学生", "上班族", "有需求的人", "感兴趣的人",
    "everyone", "anyone", "users", "developers", "teams", "businesses",
]

# ---- 伪场景 ----
FAKE_SCENARIOS = ["随时随地", "anywhere", "anytime", "在各种场景", "全场景"]

# ---- 伪需求 ----
FAKE_NEEDS = [
    "更好", "更快", "更方便", "更高效", "更智能", "更优雅", "更简单",
    "提升效率", "降本增效", "一站式", "全方位", "无缝", "极致",
    "better", "faster", "easier", "seamless", "all-in-one",
]

# ---- 态度/愿望（不是不可选约束）----
ATTITUDES = ["在意", "重视", "关注", "希望", "想要", "追求", "崇尚", "喜欢",
             "care about", "value", "want", "prefer"]

REQUIRED_SECTIONS = [
    "一句话定位",
    "竞争替代品",
    "独有属性与价值",
    "谁最在意",
    "市场品类",
    "四真四伪自检",
    "不是给谁的",
]


def _hits(text: str, words: list[str]) -> list[str]:
    low = (text or "").lower()
    return [w for w in words if w.lower() in low]


def _fill(value) -> bool:
    return bool(value) and str(value).strip() not in ("", "{}", "TBD", "待填")


def _is_category(name: str) -> list[str]:
    """判断是不是「身份大类」。

    有实质限定语的短语不算大类：「接海外单的独立开发者」是群体，
    「开发者」才是大类。判据是「的」之前是否有 ≥4 个字的限定。
    """
    n = (name or "").strip()
    if not n:
        return []
    hits = _hits(n, CATEGORY_WORDS)
    if not hits:
        return []
    if "的" in n:
        prefix = n.split("的")[0]
        if len(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", prefix)) >= 4:
            return []
    return hits


# ----------------------------------------------------------------------
# 四真四伪
# ----------------------------------------------------------------------
def run_tests(b: dict) -> list[dict]:
    aud = b.get("audience") or {}
    need = b.get("need") or {}
    quo = b.get("status_quo") or {}
    out: list[dict] = []

    # A 群体真实
    name = aud.get("name") or ""
    problems = []
    cat = _is_category(name)
    if cat:
        problems.append(f"「{name}」是身份大类，不是群体（命中 {cat}）")
    if not aud.get("self_label"):
        problems.append("没有自称——说不出他们怎么称呼自己")
    if len(aud.get("gathering_places") or []) < 2:
        problems.append("聚集地少于 2 处——无法证明这群人在哪出现")
    out.append({
        "id": "A", "name": "群体真实", "pass": not problems,
        "detail": problems or [f"「{name}」自称「{aud['self_label']}」"],
    })

    # B 约束不可选
    cons = aud.get("unavoidable_constraint") or ""
    problems = []
    if not cons:
        problems.append("没写约束")
    att = _hits(cons, ATTITUDES)
    if att:
        problems.append(f"「{cons}」是态度/愿望，不是不可选约束（命中 {att}）")
    out.append({
        "id": "B", "name": "约束不可选", "pass": not problems,
        "detail": problems or [cons],
    })

    # C 需求独立
    sent = need.get("sentence") or ""
    problems = []
    fake = _hits(sent, FAKE_NEEDS) + _hits(sent, FAKE_SCENARIOS)
    if fake:
        problems.append(f"需求句含空泛词 {fake}")
    if not need.get("consequence"):
        problems.append("没写不解决的具体后果")
    prod = (b.get("product") or "").lower()
    if prod and prod in sent.lower():
        problems.append("需求句里出现了产品名——把产品拿掉这句话就不成立了")
    if len(sent) > 80:
        problems.append(f"需求句 {len(sent)} 字，太长记不住（建议 <50）")
    out.append({
        "id": "C", "name": "需求独立", "pass": not problems,
        "detail": problems or [sent],
    })

    # D 现状难受
    problems = []
    if not quo.get("current_workaround"):
        problems.append("没写现在用什么笨办法")
    if quo.get("tolerable") is not False:
        problems.append("现状被标为「还行」或未表态——不是痛点，是锦上添花")
    out.append({
        "id": "D", "name": "现状难受", "pass": not problems,
        "detail": problems or [quo["current_workaround"]],
    })
    return out


def check_confirmation(b: dict) -> list[str]:
    """人工确认闸门：定位由项目所有者确认，AI 只提问、整理、校验。"""
    errs: list[str] = []
    c = b.get("confirmation") or {}
    by = str(c.get("confirmed_by") or "").strip()
    at = str(c.get("confirmed_at") or "").strip()
    if not by:
        errs.append("缺人工确认：confirmation.confirmed_by 为空——"
                    "定位必须由项目所有者确认，AI 不得自行拍板（先停下来问所有者）")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", at):
        errs.append("缺人工确认日期：confirmation.confirmed_at 要写成 YYYY-MM-DD")
    return errs


def check_attributes(b: dict) -> list[str]:
    errs = []
    attrs = b.get("attributes") or []
    if len(attrs) < 2:
        errs.append("独有属性少于 2 条——差异化不足")
    for i, a in enumerate(attrs, 1):
        if not a.get("attribute"):
            errs.append(f"属性 {i} 没写是什么")
        if not a.get("value"):
            errs.append(f"属性 {i}「{a.get('attribute')}」没有价值——属性没有价值只是事实")
        if not a.get("proof"):
            errs.append(f"属性 {i}「{a.get('attribute')}」没有证据——价值没有属性只是宣称")
    alts = b.get("alternatives") or []
    if len(alts) < 3:
        errs.append("竞争替代品少于 3 条（必须包含「什么都不做」这类非产品替代）")
    if not any(("不做" in a or "手工" in a or "nothing" in a.lower()
                or "excel" in a.lower() or "脚本" in a) for a in alts):
        errs.append("竞争替代品里没有非产品替代（手工/Excel/什么都不做）——"
                    "这是最常见的真实替代品")
    if not (b.get("category") or "").strip():
        errs.append("没写市场品类——客户不知道拿你跟什么比")
    return errs


# ----------------------------------------------------------------------
# 生成
# ----------------------------------------------------------------------
def render(b: dict) -> str:
    aud = b.get("audience") or {}
    need = b.get("need") or {}
    quo = b.get("status_quo") or {}
    tests = run_tests(b)
    L: list[str] = []
    a = L.append

    conf = b.get("confirmation") or {}
    a(f"# 定位 · {b.get('product', '?')}")
    a("")
    a(f"> 生成时间：{b.get('_generated', '')}　理论：Dunford 五步 + Godin 最小可行市场")
    a(f"> 确认：{conf.get('confirmed_by', '待确认')} 于 {conf.get('confirmed_at', '待确认')} 确认"
      + (f"；{conf['note']}" if conf.get("note") else ""))
    a("")
    a("## 一句话定位")
    a("")
    a(b.get("one_liner") or "{一句话：给 [谁] 的 [是什么]，它 [给什么]}")
    a("")
    a(f"> 给 **{aud.get('name', '?')}** 的 **{b.get('category', '?')}**："
      f"它让这一群人{need.get('sentence', '?')}")
    a("")

    a("## 竞争替代品")
    a("")
    a("客户如果不用我们，今天会做什么？**必须包含非产品替代。**")
    a("")
    a("| # | 替代方案 | 他们为什么先用这个 | 它的失效点 |")
    a("|---|---|---|---|")
    for i, alt in enumerate(b.get("alternatives") or [], 1):
        why = (b.get("alternative_notes") or {}).get(alt, {})
        a(f"| {i} | {alt} | {why.get('why', '—')} | {why.get('fails', '—')} |")
    a("")

    a("## 独有属性与价值")
    a("")
    a("**属性没有价值只是事实，价值没有属性只是宣称。** 每条必须成对，并挂证据。")
    a("")
    a("| 属性（别人没有的） | 价值（客户得到什么） | 证据（可验证） |")
    a("|---|---|---|")
    for it in b.get("attributes") or []:
        a(f"| {it.get('attribute', '—')} | {it.get('value', '—')} | {it.get('proof', '—')} |")
    a("")

    a("## 谁最在意")
    a("")
    a(f"- **群体**：{aud.get('name', '?')}")
    a(f"- **他们怎么称呼自己**：{aud.get('self_label', '—')}")
    a(f"- **聚集地**：{'、'.join(aud.get('gathering_places') or []) or '—'}")
    a(f"- **逃不开的约束**：{aud.get('unavoidable_constraint', '—')}")
    a(f"- **需求（他们自己会说的一句话）**：{need.get('sentence', '—')}")
    a(f"- **不解决的后果**：{need.get('consequence', '—')}")
    a(f"- **现在的笨办法**：{quo.get('current_workaround', '—')}")
    a("")

    a("## 市场品类")
    a("")
    a(f"- **品类**：{b.get('category', '?')}")
    a(f"- **品类定位句**：{b.get('category_sentence', '—')}")
    a("")
    a("> 客户必须知道拿你跟什么比。没有品类，他就只能拿你跟「什么都不做」比。")
    a("")

    a("## 四真四伪自检")
    a("")
    a("| # | 判定 | 结果 | 说明 |")
    a("|---|---|:---:|---|")
    for t in tests:
        mark = "✅" if t["pass"] else "❌"
        a(f"| {t['id']} | {t['name']} | {mark} | {'；'.join(t['detail'])} |")
    a("")
    passed = sum(1 for t in tests if t["pass"])
    a(f"**{passed}/4 通过。** 四项全过才算定位成立；"
      "任一项不过，先别改 README——改的是定位。")
    a("")

    a("## 不是给谁的")
    a("")
    a("明写排除项，能显著提高「认出自己」的命中率。")
    a("")
    for x in b.get("not_for") or ["{写 2–3 类明确不服务的人，以及为什么}"]:
        a(f"- {x}")
    a("")

    a("## 定位收窄 ≠ 只服务一小撮")
    a("")
    a("Ehrenberg-Bass 的双重危机：小品牌买家少、忠诚度也低。所以：")
    a("")
    a("- **定位收窄**：第一句只对这群人说")
    a("- **分发放宽**：渠道、场景、语言尽量铺开，不设门槛")
    a("")
    a("只对一群人说，别的人照样能用，不会被挡在外面；"
      "对所有人说，谁都不觉得在说自己，一群都没有。")
    a("")
    return "\n".join(L)


# ----------------------------------------------------------------------
# lint
# ----------------------------------------------------------------------
def lint(path: Path) -> tuple[list[str], list[str]]:
    text = path.read_text(encoding="utf-8")
    errs: list[str] = []
    warns: list[str] = []
    heads = re.findall(r"^##\s+(.+)$", text, re.M)
    for sec in REQUIRED_SECTIONS:
        if not any(sec in h for h in heads):
            errs.append(f"缺章节：## {sec}")
    if re.search(r"\{[^}\n]{4,}\}", text):
        errs.append("有未填的 {占位}——定位文档不能留占位")

    # 人工确认闸门：定位归项目所有者，AI 不得自定
    cm = re.search(r"^>\s*确认：\s*(.+?)\s+于\s+(\d{4}-\d{2}-\d{2})\s+确认", text, re.M)
    if not cm:
        errs.append("缺人工确认行：> 确认：<项目所有者> 于 YYYY-MM-DD 确认——"
                    "定位归项目所有者，AI 不得自定（见 SKILL.md 的 L1 闸门）")
    elif re.search(r"待确认|未确认|草稿|AI", cm.group(1)):
        errs.append(f"定位尚未由项目所有者确认（「{cm.group(1)}」）——先让所有者确认，再改 README")

    # 只检查「群体」与「需求」两行，不扫全文（避免章节名与正文误报）
    def field(label: str) -> str:
        m = re.search(rf"^-\s*\*\*{label}\*\*：(.+)$", text, re.M)
        return m.group(1).strip() if m else ""

    group = field("群体")
    if group:
        cat = _is_category(group)
        if cat:
            errs.append(f"「群体」是身份大类（命中 {cat}）")
    need_line = field("需求（他们自己会说的一句话）")
    if need_line:
        fake = _hits(need_line, FAKE_NEEDS) + _hits(need_line, FAKE_SCENARIOS)
        if fake:
            errs.append(f"「需求」含空泛词 {fake}")
    cons = field("逃不开的约束")
    if cons:
        att = _hits(cons, ATTITUDES)
        if att:
            errs.append(f"「逃不开的约束」是态度/愿望（命中 {att}）")

    if "不是给谁的" in text:
        seg = text.split("不是给谁的")[-1]
        if len(re.findall(r"^-\s+\S", seg, re.M)) < 2:
            warns.append("「不是给谁的」少于 2 条")
    return errs, warns


def main() -> int:
    ap = argparse.ArgumentParser(description="L1 定位：四真四伪自检 + 定位文档生成")
    ap.add_argument("--brief", help="输入 brief.json")
    ap.add_argument("--out", help="输出 POSITIONING.md")
    ap.add_argument("--lint", metavar="FILE", help="校验已有定位文档")
    ap.add_argument("--check", action="store_true", help="只跑四真四伪，不写文件")
    ap.add_argument("--template", action="store_true", help="打印 brief 模板")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出检查结果")
    args = ap.parse_args()

    if args.template:
        print(json.dumps({
            "product": "你的项目名",
            "category": "市场品类（客户拿你跟什么比）",
            "category_sentence": "the open source alternative to X（可选，最快给上下文）",
            "one_liner": "给 {群体} 的 {是什么}：它 {给什么}",
            "audience": {
                "name": "具体群体（不是身份大类）",
                "self_label": "他们怎么称呼自己",
                "gathering_places": ["具体版块/话题/群", "第二处"],
                "unavoidable_constraint": "身体特性/平台规则/期限/法规",
            },
            "need": {"sentence": "他们自己会说的一句话（<50 字）",
                     "consequence": "不解决的具体后果"},
            "status_quo": {"current_workaround": "现在的笨办法", "tolerable": False},
            "alternatives": ["手工/脚本", "某个已知工具", "什么都不做"],
            "alternative_notes": {"手工/脚本": {"why": "不用装东西", "fails": "每次都要重做"}},
            "attributes": [{"attribute": "别人没有的能力", "value": "客户得到什么",
                            "proof": "可验证的证据链接或数字"}],
            "not_for": ["明确不服务的一类人及原因"],
            "confirmation": {"confirmed_by": "", "confirmed_at": "",
                             "note": "项目所有者的确认原话/方式（由人确认后才填）"},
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
            print("[+] 定位文档通过")
        return 0 if not errs else 1

    if not args.brief:
        ap.print_help()
        return 2
    brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))

    tests = run_tests(brief)
    errs = check_attributes(brief) + check_confirmation(brief)
    failed = [t for t in tests if not t["pass"]]

    if args.json or args.check:
        print(json.dumps({
            "tests": tests,
            "errors": errs,
            "confirmed": not check_confirmation(brief),
            "ready": not failed and not errs,
        }, ensure_ascii=False, indent=2))
        if args.check:
            return 0 if (not failed and not errs) else 1
    else:
        for t in tests:
            print(f"[{'✓' if t['pass'] else '✗'}] {t['id']} {t['name']}：{'；'.join(t['detail'])}")
        for e in errs:
            print(f"[x] {e}")

    if args.out:
        conf_errs = check_confirmation(brief)
        if conf_errs:
            for e in conf_errs:
                print(f"[x] {e}")
            print("[!] 定位未经项目所有者确认——拒绝写 POSITIONING.md。"
                  "先停下来问所有者，把确认写进 brief 的 confirmation。")
            return 1
        import datetime
        brief["_generated"] = datetime.date.today().isoformat()
        Path(args.out).write_text(render(brief), encoding="utf-8")
        print(f"\n[+] 已写入 {args.out}")
        if failed or errs:
            print("[!] 定位尚未成立——先改定位，再改 README。")
    return 0 if (not failed and not errs) else 1


if __name__ == "__main__":
    raise SystemExit(main())
