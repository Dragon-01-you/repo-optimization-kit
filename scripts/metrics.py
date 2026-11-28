#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""metrics.py — L5 度量：star 之外的六个指标 + 快照对比。

为什么不能只看 star：
  Evil Martians 对 1140 轮 devtools 融资的分析结论是
  「OSS 指标（star、下载）把你送到 A 轮；企业转化把你送到 B 轮」——
  star 是有经济含义的早期信号，但它衡量「被看见」，不衡量「被使用」。

六个指标（每个都能一次 API 拿到）：
  1 渗透      stars + forks + 下载量（PyPI / npm，可选）
  2 贡献者    contributors 数量
  3 未响应    零评论 open issue / open issue 总数
  4 发布节奏  近 90 天 release 数
  5 活跃度    距上次 push 天数
  6 议题压力  open issues + open PRs

用法:
  python3 scripts/metrics.py --repo owner/name
  python3 scripts/metrics.py --repo owner/name --snapshot .metrics/2026-11.json --out METRICS.md
  python3 scripts/metrics.py --repo owner/name --pypi your-package
  python3 scripts/metrics.py --diff .metrics/2026-10.json .metrics/2026-11.json

token 读 GITHUB_TOKEN / GH_TOKEN；无 token 也能跑（有速率限制）。
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

UA = "repo-optimization-kit/3.0"


def get(url: str, token: str | None = None, timeout: float = 20.0):
    headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers),
                                    timeout=timeout) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001
        return None, str(e)[:120]


def collect(repo: str, token: str | None, pypi: str | None,
            npm: str | None) -> dict:
    now = datetime.now(timezone.utc)
    out: dict = {"repo": repo, "ts": now.isoformat(timespec="seconds"),
                 "limitations": []}

    meta, err = get(f"https://api.github.com/repos/{repo}", token)
    if err:
        out["error"] = err
        return out
    out["stars"] = meta.get("stargazers_count", 0)
    out["forks"] = meta.get("forks_count", 0)
    out["watchers"] = meta.get("subscribers_count", 0)
    out["open_issues_total"] = meta.get("open_issues_count", 0)
    pushed = meta.get("pushed_at") or ""
    out["pushed_at"] = pushed[:10]
    if pushed:
        try:
            dt = datetime.fromisoformat(pushed.replace("Z", "+00:00"))
            out["days_since_push"] = (now - dt).days
        except ValueError:
            out["days_since_push"] = None
    out["license"] = (meta.get("license") or {}).get("spdx_id") or ""
    out["topics"] = len(meta.get("topics") or [])

    contrib, err = get(f"https://api.github.com/repos/{repo}/contributors"
                       "?per_page=100&anon=false", token)
    if isinstance(contrib, list):
        out["contributors"] = len(contrib)
    else:
        out["contributors"] = None
        out["limitations"].append(f"contributors 拉取失败：{err}")

    issues, err = get(f"https://api.github.com/repos/{repo}/issues"
                      "?state=open&per_page=100", token)
    if isinstance(issues, list):
        real = [i for i in issues if "pull_request" not in i]
        zero = [i for i in real if (i.get("comments") or 0) == 0]
        out["open_issues"] = len(real)
        out["unanswered_issues"] = len(zero)
        out["unanswered_ratio"] = (round(len(zero) / len(real), 3)
                                   if real else 0.0)
        out["open_prs"] = len(issues) - len(real)
    else:
        out["open_issues"] = None
        out["limitations"].append(f"issues 拉取失败：{err}")

    rel, err = get(f"https://api.github.com/repos/{repo}/releases?per_page=30",
                   token)
    if isinstance(rel, list):
        cutoff = now - timedelta(days=90)
        recent = 0
        for r in rel:
            t = (r.get("published_at") or "")[:10]
            if not t:
                continue
            try:
                if datetime.fromisoformat(t).replace(
                        tzinfo=timezone.utc) >= cutoff:
                    recent += 1
            except ValueError:
                pass
        out["releases_total"] = len(rel)
        out["releases_90d"] = recent
        out["last_release"] = (rel[0].get("published_at") or "")[:10] if rel else ""
    else:
        out["releases_total"] = None
        out["limitations"].append(f"releases 拉取失败：{err}")

    if pypi:
        d, err = get(f"https://pypistats.org/api/packages/{pypi}/recent")
        if d and "data" in d:
            out["downloads"] = d["data"].get("last_month")
            out["downloads_source"] = f"pypistats:{pypi}"
        else:
            out["limitations"].append(f"PyPI 下载量拉取失败：{err or '无数据'}")
    if npm:
        d, err = get(f"https://api.npmjs.org/downloads/point/last-month/{npm}")
        if d and "downloads" in d:
            out["downloads"] = d["downloads"]
            out["downloads_source"] = f"npm:{npm}"
        else:
            out["limitations"].append(f"npm 下载量拉取失败：{err or '无数据'}")

    out["limitations"].append(
        "流量数据（views / clones）需仓库 admin 权限，未采集——请手动看 Insights → Traffic")
    return out


# ----------------------------------------------------------------------
REACH_KEYS = ["stars", "forks", "downloads", "contributors",
              "unanswered_ratio", "releases_90d", "days_since_push",
              "open_issues", "open_prs"]


def render(m: dict) -> str:
    def v(x):
        return "—" if x is None else x

    L = [f"# 度量快照 · `{m.get('repo', '?')}`", "",
         f"> 采集时间 {m.get('ts', '?')}　star 衡量「被看见」，不衡量「被使用」", ""]
    if m.get("error"):
        L += [f"**采集失败**：{m['error']}", "",
              "> 这是环境限制（速率限制 / 无权限），不代表仓库质量。", ""]
        return "\n".join(L)

    L += ["## 六项指标", "",
          "| 指标 | 值 | 为什么看它 |",
          "|---|---:|---|",
          f"| 渗透（stars） | {v(m.get('stars'))} | 被看见的广度 |",
          f"| 分发（forks） | {v(m.get('forks'))} | 被带走的程度 |",
          f"| 使用（下载/月） | {v(m.get('downloads', '未配置'))} | 真正装过的人 |",
          f"| 贡献者 | {v(m.get('contributors'))} | 从 stadium 走向 club 的迹象 |",
          f"| 未响应率 | {v(m.get('unanswered_ratio'))} | 维护负担的先行指标 |",
          f"| 发布节奏（90 天） | {v(m.get('releases_90d'))} | 项目是否活着 |",
          f"| 活跃度（距上次 push） | {v(m.get('days_since_push'))} 天 | 死项目的第一个信号 |",
          f"| 议题压力 | {v(m.get('open_issues'))} issue + "
          f"{v(m.get('open_prs'))} PR | 注意力被消耗的速度 |",
          ""]

    ratio = m.get("unanswered_ratio")
    if isinstance(ratio, (int, float)) and ratio > 0.5:
        L += [f"> ⚠️ 未响应率 {ratio:.0%}：超过一半的 issue 没人回。"
              "这是 stadium 形态崩坏的最早信号，先补 issue 模板与自动回复，再谈增长。", ""]
    days = m.get("days_since_push")
    if isinstance(days, int) and days > 60:
        L += [f"> ⚠️ 距上次 push 已 {days} 天：访问者会先看这个数字，再决定要不要 star。", ""]

    L += ["## 其他", "",
          f"- License：{m.get('license') or '无'}",
          f"- Topics：{v(m.get('topics'))} 个",
          f"- Release 总数：{v(m.get('releases_total'))}"
          f"（最近一次 {m.get('last_release') or '无'}）",
          ""]
    if m.get("limitations"):
        L += ["## 环境限制", ""] + [f"- {x}" for x in m["limitations"]] + [""]
    L += ["## 复测建议", "",
          "每月同一时间跑一次，比上一次：只看**渗透**（stars / 下载）与"
          "**未响应率**两个数。前者涨、后者不涨，说明增长健康；"
          "前者涨、后者也涨，说明在制造维护债。", ""]
    return "\n".join(L)


def diff(a: dict, b: dict) -> str:
    L = [f"# 度量对比 · {b.get('ts', '')}", "",
         f"基线 {a.get('ts', '?')} → 本期 {b.get('ts', '?')}", "",
         "| 指标 | 上期 | 本期 | 变化 |", "|---|---:|---:|---|"]
    for k in REACH_KEYS:
        va, vb = a.get(k), b.get(k)
        if va is None and vb is None:
            continue
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            d = vb - va
            pct = f"{d / va * 100:+.0f}%" if va else "—"
            arrow = "↑" if d > 0 else "↓" if d < 0 else "→"
            L.append(f"| {k} | {va} | {vb} | {arrow} {d:+g}（{pct}） |")
        else:
            L.append(f"| {k} | {va} | {vb} | — |")
    L.append("")
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser(description="L5 度量：star 之外的六个指标")
    ap.add_argument("--repo", help="owner/name")
    ap.add_argument("--pypi", default=None, help="PyPI 包名（可选）")
    ap.add_argument("--npm", default=None, help="npm 包名（可选）")
    ap.add_argument("--out", default=None, help="输出 METRICS.md")
    ap.add_argument("--snapshot", default=None, help="写入 JSON 快照路径")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--diff", nargs=2, metavar=("OLD", "NEW"))
    ap.add_argument("--token", default=os.environ.get("GITHUB_TOKEN")
                    or os.environ.get("GH_TOKEN"))
    args = ap.parse_args()

    if args.diff:
        a = json.loads(Path(args.diff[0]).read_text(encoding="utf-8"))
        b = json.loads(Path(args.diff[1]).read_text(encoding="utf-8"))
        print(diff(a, b))
        return 0

    if not args.repo:
        ap.print_help()
        return 2
    m = collect(args.repo, args.token, args.pypi, args.npm)
    if args.snapshot:
        p = Path(args.snapshot)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(m, ensure_ascii=False, indent=2),
                     encoding="utf-8")
        print(f"[+] 快照 {p}")
    if args.json:
        print(json.dumps(m, ensure_ascii=False, indent=2))
    else:
        md = render(m)
        print(md)
        if args.out:
            Path(args.out).write_text(md, encoding="utf-8")
            print(f"\n[+] 已写入 {args.out}")
    return 1 if m.get("error") else 0


if __name__ == "__main__":
    raise SystemExit(main())
