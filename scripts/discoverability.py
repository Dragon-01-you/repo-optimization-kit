#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""discoverability.py — L3 可得性：仓库到底能不能被搜到。

为什么需要这个脚本：
  01-repo-seo.md 里的规则如果只是纸上的字，AI 会写完 README 就宣布「已优化」，
  然后用户在搜索框里搜不到。这个脚本把三件事实测出来，不给自评留空间：

  1. 描述前 100 字符有没有目标检索词   （GitHub 搜索结果只显示前 ~100 字符）
  2. topics 里有没有低竞争的可争夺词   （topic:xxx 的 total_count < 100）
  3. 用目标词实际搜一遍，你在不在前 N   （唯一算数的验收标准）

用法:
  python3 scripts/discoverability.py --repo OWNER/NAME --keywords "obsidian,json canvas,mcp"
  python3 scripts/discoverability.py --repo OWNER/NAME --keywords-file keywords.txt --check
  python3 scripts/discoverability.py --desc "描述文本" --keywords "a,b"   # 离线只查描述

退出码: 0 通过 / 1 有阻塞问题 / 2 用法错误 / 3 缺少 gh 或无网络
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
import urllib.parse

DESC_VISIBLE = 100      # 搜索结果与 profile 卡片显示的描述字符数
TOP_N = 20              # 认定为「搜得到」的排名阈值
LOW_COMPETITION = 100   # topic 仓库数低于此值算可争夺
GH_INTERVAL = 2.2       # search API 限流：10 次/分钟


def have_gh() -> bool:
    return shutil.which("gh") is not None


def api(path: str, jq: str | None = None) -> tuple[int, str]:
    cmd = ["gh", "api", path]
    if jq:
        cmd += ["--jq", jq]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, (r.stdout or r.stderr).strip()


def get_repo(owner_name: str) -> dict:
    code, out = api(f"repos/{owner_name}")
    if code != 0:
        raise SystemExit(f"读取仓库失败: {out}")
    return json.loads(out)


def search_repos(q: str, per_page: int = TOP_N) -> tuple[int, list[str]]:
    u = "search/repositories?q=%s&per_page=%d" % (urllib.parse.quote(q), per_page)
    code, out = api(u, '[.items[] | .full_name] | @tsv')
    total_code, total_out = api(u.split("&")[0] + "&per_page=1", ".total_count")
    total = int(total_out) if total_code == 0 and total_out.isdigit() else -1
    items = out.split("\t") if code == 0 and out else []
    return total, items


def _hit(kw: str, text: str) -> bool:
    """关键词命中判定：英文按词边界，中文按子串。

    避免 "mcp" 命中 "mcp-server" 之外又误命中自造词内部片段的情况。
    """
    import re as _re
    low = text.lower()
    k = kw.lower()
    if _re.search(r"[\u4e00-\u9fff]", k):
        return k in low
    return _re.search(r"(?<![a-z0-9])" + _re.escape(k) + r"(?![a-z0-9])", low) is not None


def check_desc(desc: str, keywords: list[str]) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    if not desc:
        errs.append("description 为空——默认搜索完全不认你")
        return errs, warns

    head = desc[:DESC_VISIBLE]
    hits = [k for k in keywords if _hit(k, head)]
    late = [k for k in keywords if _hit(k, desc) and k not in hits]
    if not hits:
        errs.append(
            f"描述前 {DESC_VISIBLE} 字符内没有任何目标检索词——"
            f"搜索结果和仓库卡片只显示这一段，等于对搜索隐形。\n"
            f"      前 {DESC_VISIBLE} 字符：{head!r}"
        )
    else:
        print(f"[+] 前 {DESC_VISIBLE} 字符命中检索词：{', '.join(hits)}")
    if late:
        warns.append(
            f"这些词只出现在第 {DESC_VISIBLE} 字符之后，搜索/卡片看不到：{', '.join(late)}"
        )
    if len(desc) > 350:
        errs.append(f"描述 {len(desc)} 字符，超过 GitHub 上限 350")
    return errs, warns


def check_topics(topics: list[str], keywords: list[str]) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    if not topics:
        errs.append("topics 为空——这是 GitHub 默认搜索的第二大入口，等于主动放弃")
        return errs, warns
    if len(topics) < 10:
        warns.append(f"topics 只有 {len(topics)} 个（上限 20，建议 ≥10）")

    covered = [k for k in keywords
               if any(w in k.lower() or k.lower() in w for w in topics)]
    missing = [k for k in keywords if k not in covered]
    if missing:
        errs.append(f"这些目标检索词没有任何 topic 覆盖：{', '.join(missing)}")

    print(f"[+] topics：{len(topics)} 个")
    return errs, warns


def measure_topics(topics: list[str]) -> None:
    print("\n=== topic 竞争量（total_count 越小越好挤）===")
    for t in topics:
        total, _ = search_repos(f"topic:{t}", per_page=1)
        tag = "可争夺" if 0 <= total < LOW_COMPETITION else "大池"
        print(f"  {t:<28} total={total:<8} {tag}")
        time.sleep(GH_INTERVAL)


def check_search(owner_name: str, keywords: list[str]) -> tuple[list[str], list[str]]:
    errs = []
    print(f"\n=== 实测搜索（前 {TOP_N} 名内算搜得到）===")
    for k in keywords:
        total, items = search_repos(k)
        rank = items.index(owner_name) + 1 if owner_name in items else 0
        if rank:
            print(f"  [+] {k:<34} 第 {rank} 名 / 共 {total}")
        else:
            print(f"  [x] {k:<34} 未进前 {TOP_N} / 共 {total}")
            errs.append(
                f"搜「{k}」未进前 {TOP_N}（该词共 {total} 个仓库）——"
                "这是唯一算数的验收标准，不通过就不要宣布已优化"
            )
        time.sleep(GH_INTERVAL)
    return errs, []


def main() -> int:
    ap = argparse.ArgumentParser(
        description="L3 可得性：实测仓库能否被 GitHub 搜到")
    ap.add_argument("--repo", help="OWNER/NAME")
    ap.add_argument("--desc", help="离线模式：直接检查一段描述文本")
    ap.add_argument("--keywords", help="逗号分隔的目标检索词")
    ap.add_argument("--keywords-file", help="每行一个目标检索词")
    ap.add_argument("--check", action="store_true", help="只输出 JSON 结论")
    args = ap.parse_args()

    if not args.keywords and not args.keywords_file:
        ap.print_help()
        return 2
    keywords = [k.strip() for k in (args.keywords or "").split(",") if k.strip()]
    if args.keywords_file:
        from pathlib import Path
        keywords += [l.strip() for l in Path(args.keywords_file).read_text(
            encoding="utf-8").splitlines() if l.strip()]
    if not keywords:
        print("没有有效的检索词", file=sys.stderr)
        return 2

    errs: list[str] = []
    warns: list[str] = []

    # 离线模式：只查描述
    if args.desc is not None:
        e, w = check_desc(args.desc, keywords)
        errs += e
        warns += w
        if args.check:
            print(json.dumps({"errors": errs, "warnings": warns,
                              "ready": not errs}, ensure_ascii=False, indent=2))
        else:
            for x in errs:
                print(f"[x] {x}")
            for x in warns:
                print(f"[!] {x}")
        return 0 if not errs else 1

    if not args.repo:
        print("需要 --repo 或 --desc", file=sys.stderr)
        return 2
    if not have_gh():
        print("缺少 gh CLI——无法实测搜索。装好 gh 或改用 --desc 离线检查",
              file=sys.stderr)
        return 3

    repo = get_repo(args.repo)
    desc = repo.get("description") or ""
    topics = repo.get("topics") or []

    print(f"=== {args.repo} ===")
    print(f"description: {desc!r}")
    print(f"topics     : {len(topics)} 个 {topics if len(topics) <= 8 else ''}")
    print()

    e, w = check_desc(desc, keywords)
    errs += e
    warns += w
    e, w = check_topics(topics, keywords)
    errs += e
    warns += w

    if topics:
        measure_topics(topics)

    e, w = check_search(args.repo, keywords)
    errs += e
    warns += w

    if args.check:
        print(json.dumps({"errors": errs, "warnings": warns,
                          "ready": not errs}, ensure_ascii=False, indent=2))
        return 0 if not errs else 1

    print("\n=== 结论 ===")
    for x in errs:
        print(f"[x] {x}")
    for x in warns:
        print(f"[!] {x}")
    if not errs and not warns:
        print("[+] 可得性通过——目标词都能搜到")
    elif not errs:
        print("[+] 无阻塞问题，但有可优化项")
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
