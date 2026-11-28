#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""voice.py — 文字层：检测「AI 味」，给可改的具体句子。

不是风格偏好，是可枚举的坏习惯。每条都能定位到行号、给出改法。

检测项（按证据强度排序）：
  1 空泛词      赋能/助力/打造/一站式/无缝/极致/业界领先/重新定义/让…更…
  2 三连排比    更A、更B、更C ／ 又A又B又C ／ 三个同尾短词
  3 假对比      「不是 A，是 B」当口号
  4 钩子句      「你是不是也…」「你是否…」
  5 情景段      「你的一天」「想象一下」「设想这样一个场景」
  6 感叹号
  7 长句        平均句长 > 45 字（中文）／ > 28 词（英文）
  8 第三人称自指  「本产品」「该工具」「我们的产品」
  9 抽象名词堆砌  能力/方案/体系/生态/矩阵/维度/链路/闭环
 10 数字密度    每千字具体数字（带单位）少于 2 个 → 全篇没有可验证事实

用法:
  python3 scripts/voice.py README.md
  python3 scripts/voice.py README.md --max-score 85   # CI 用，低于阈值退出 1
  python3 scripts/voice.py README.md --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FILLER = [
    "赋能", "助力", "打造", "一站式", "全方位", "无缝", "极致", "业界领先",
    "行业领先", "革命性", "颠覆", "重新定义", "完美", "轻松搞定", "一键搞定",
    "让世界", "改变世界", "引领", "深耕", "闭环赋能",
    "empower", "revolutionize", "seamless", "all-in-one", "best-in-class",
    "cutting-edge", "game-changer", "redefine",
]
TRIADIC = [
    r"更[\u4e00-\u9fff]{1,4}[、，]更[\u4e00-\u9fff]{1,4}[、，]更[\u4e00-\u9fff]{1,4}",
    r"又[\u4e00-\u9fff]{1,4}又[\u4e00-\u9fff]{1,4}又[\u4e00-\u9fff]{1,4}",
    r"既[\u4e00-\u9fff]{1,4}又[\u4e00-\u9fff]{1,4}还[\u4e00-\u9fff]{1,4}",
]
NOT_A_BUT_B = r"不是[^，。；\n]{1,24}[，,]\s*是[^，。；\n]{1,24}"
SECOND_PERSON = r"你是否也|你是不是也|你是不是曾经|有没有想过"
SCENE = r"你的一天|你的日常|想象一下|设想这样|设想一个场景|闭上眼睛"
THIRD_PERSON = r"本产品|本工具|该工具|该产品|我们的产品|本公司"
ABSTRACT = ["能力", "方案", "体系", "生态", "矩阵", "维度", "层面", "链路",
            "闭环", "抓手", "颗粒度", "组合拳"]
NUM_UNIT = re.compile(
    r"\d+(?:\.\d+)?\s*(?:%|％|ms|毫秒|秒|s\b|分钟|小时|天|个|项|条|倍|次|"
    r"万|千|亿|MB|GB|KB|MB/s|token|tokens|行|星|star|stars|files|users)")


def strip_md(text: str) -> str:
    """去掉代码块、HTML、表格、链接地址，只留人读的正文。"""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"^\|.*$", "", text, flags=re.M)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.M)
    return text


def sentences(text: str) -> list[str]:
    parts = re.split(r"[。！？；!?;\n]+|(?<=[.])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def line_of(text: str, needle: str) -> int:
    for i, ln in enumerate(text.splitlines(), 1):
        if needle in ln:
            return i
    return 0


def scan(raw: str) -> dict:
    body = strip_md(raw)
    issues: list[dict] = []
    zh = len(re.findall(r"[\u4e00-\u9fff]", body)) or 1
    sents = sentences(body)
    n_sent = max(len(sents), 1)

    for w in FILLER:
        for _ in range(len(re.findall(re.escape(w), body, re.I))):
            issues.append({"kind": "空泛词", "hit": w, "line": line_of(raw, w),
                           "fix": f"删掉「{w}」，用一个数字或一个具体动作替代"})

    for pat in TRIADIC:
        for m in re.finditer(pat, body):
            issues.append({"kind": "三连排比", "hit": m.group(0),
                           "line": line_of(raw, m.group(0)[:6]),
                           "fix": "只留最硬的一条，其余删掉——三连排比读起来像文案"})

    for m in re.finditer(NOT_A_BUT_B, body):
        issues.append({"kind": "假对比", "hit": m.group(0)[:30],
                       "line": line_of(raw, m.group(0)[:8]),
                       "fix": "改成陈述句：直接说它是什么，不借助否定"})

    for m in re.finditer(SECOND_PERSON, body):
        issues.append({"kind": "钩子句", "hit": m.group(0),
                       "line": line_of(raw, m.group(0)),
                       "fix": "删掉提问式开头，直接陈述事实"})

    for m in re.finditer(SCENE, body):
        issues.append({"kind": "情景段", "hit": m.group(0),
                       "line": line_of(raw, m.group(0)),
                       "fix": "删掉虚构情景；要举例就用真实发生的一次"})

    for m in re.finditer(THIRD_PERSON, body):
        issues.append({"kind": "第三人称自指", "hit": m.group(0),
                       "line": line_of(raw, m.group(0)),
                       "fix": "用「我」讲作者做的事，或直接用产品名"})

    n_excl = body.count("！") + body.count("!")
    for _ in range(n_excl):
        issues.append({"kind": "感叹号", "hit": "！", "line": line_of(raw, "！"),
                       "fix": "换成句号——技术文档不需要喊"})

    avg_len = zh / n_sent
    if avg_len > 45:
        issues.append({"kind": "长句", "hit": f"平均 {avg_len:.0f} 字/句",
                       "line": 0, "fix": "拆句：一句一件事，超过 40 字就断"})

    n_abs = sum(body.count(w) for w in ABSTRACT)
    if n_abs / zh * 1000 > 8:
        issues.append({"kind": "抽象名词堆砌",
                       "hit": f"{n_abs} 处 / {zh} 字",
                       "line": 0, "fix": "抽象名词换成具体对象：把「能力体系」换成「三个检测项」"})

    n_num = len(NUM_UNIT.findall(body))
    if n_num / zh * 1000 < 2:
        issues.append({"kind": "缺数字",
                       "hit": f"{n_num} 个 / {zh} 字",
                       "line": 0,
                       "fix": "全篇没有一个带单位的数字——换成可验证的量化事实"})

    # ---- 扣分 ----
    penalty = {
        "空泛词": (6, 30), "三连排比": (5, 15), "假对比": (4, 12),
        "钩子句": (5, 10), "情景段": (8, 16), "第三人称自指": (5, 10),
        "感叹号": (3, 9), "长句": (10, 10), "抽象名词堆砌": (10, 10),
        "缺数字": (10, 10),
    }
    score = 100
    by_kind: dict[str, int] = {}
    for i in issues:
        by_kind[i["kind"]] = by_kind.get(i["kind"], 0) + 1
    for kind, cnt in by_kind.items():
        per, cap = penalty.get(kind, (3, 9))
        score -= min(cnt * per, cap)
    score = max(0, score)

    return {
        "score": score,
        "chars": zh,
        "sentences": n_sent,
        "avg_sentence_len": round(avg_len, 1),
        "numbers": n_num,
        "by_kind": by_kind,
        "issues": issues[:40],
        "n_issues": len(issues),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="检测文字里的「AI 味」")
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-score", type=int, default=None,
                    help="低于该分数退出 1（CI 用）")
    args = ap.parse_args()
    p = Path(args.file)
    if not p.exists():
        print(f"文件不存在: {p}", file=sys.stderr)
        return 2
    raw = p.read_text(encoding="utf-8")
    r = scan(raw)

    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"# 文字体检 · {p.name}\n")
        print(f"**AI 味得分 {r['score']}/100**（越高越像人写的）\n")
        print(f"- 正文 {r['chars']} 字 / {r['sentences']} 句，"
              f"平均 {r['avg_sentence_len']} 字/句")
        print(f"- 带单位数字 {r['numbers']} 个")
        print(f"- 问题 {r['n_issues']} 处\n")
        if r["by_kind"]:
            print("| 类型 | 处数 |")
            print("|---|---:|")
            for k, v in sorted(r["by_kind"].items(), key=lambda x: -x[1]):
                print(f"| {k} | {v} |")
            print()
        if r["issues"]:
            print("## 具体位置\n")
            print("| 行 | 类型 | 命中 | 改法 |")
            print("|---:|---|---|---|")
            for i in r["issues"]:
                hit = str(i["hit"]).replace("|", "\\|")[:24]
                print(f"| {i['line']} | {i['kind']} | `{hit}` | {i['fix']} |")

    if args.max_score is not None and r["score"] < args.max_score:
        print(f"\n[x] 得分 {r['score']} < 阈值 {args.max_score}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
