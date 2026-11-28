#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""launch.py — L4 分发与运营：发布时序、渠道清单、发布后复利、社区装置审计。

两个 kit 都只写到「去哪发」，没人写发完之后。这份脚本补的就是后半段：
  T-7  素材就绪（一句话 / demo / 截图 / 可引用数据）
  T-0  只发一个大地方，看一天反应
  T+7  awesome-list 提 PR、目录站收录
  T+14 把一次真实使用写成故事，链回仓库
  T+30 复测指标（交给 metrics.py）

用法:
  python3 scripts/launch.py --brief launch.json --out LAUNCH.md
  python3 scripts/launch.py --audit /path/to/repo        # 社区装置体检
  python3 scripts/launch.py --template > launch.template.json

退出码: 0 通过 / 1 有阻塞问题 / 2 用法错误
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

TIMELINE = [
    ("T-7", "素材就绪", "一句话（≤12 词）、30 秒演示、3 张截图、1 个可引用数字、作者头像"),
    ("T-7", "落地页自检", "README 首屏能在 8 秒内说清「给谁、解决什么」"),
    ("T-3", "预演", "找 3 个目标用户看首屏，问「这是给谁的」，命中 <2/3 就重写"),
    ("T-1", "社区装置就位", "issue 模板、good-first-issue、Discussions 分类、SECURITY"),
    ("T-0", "主渠道发布", "标题用痛点开头，产品名放句尾；发布后 2 小时内逐条回评论"),
    ("T+1", "看反应", "先只看这一个渠道的数据；不好不急着补发，先改首屏"),
    ("T+3", "第二渠道", "换个受众角度重写标题，不复制粘贴同一段"),
    ("T+7", "复利启动", "awesome-list 提 PR、目录站收录、包管理器 keywords"),
    ("T+14", "内容沉淀", "把一次真实使用写成故事，链回仓库；发布 Release Notes"),
    ("T+30", "复测", "跑 metrics.py，对比基线快照，只看渗透不看忠诚"),
]

COMPOUND = [
    ("awesome-list", "找 3–5 个相关 awesome 仓库提 PR", "人工", "必须符合对方收录标准，别硬塞"),
    ("包管理器", "PyPI / NPM 的 README 与 keywords 也会被搜索到", "AI", "补 keywords、项目链接、长描述"),
    ("分发渠道", "Homebrew / Docker Hub / 镜像站，每个都是一个入口", "人工", "先确认有维护能力"),
    ("目录站", "libhunt / alternativeto / awesome-selfhosted 等", "人工", "按站点要求提交，不刷"),
    ("issue 索引", "建 3–5 个 roadmap issue，标题带用户会搜的词", "AI", "GitHub 会索引 issue 标题，这是免费阵地"),
    ("Discussions", "开 Announcements / Q&A / Ideas 三类", "人工", "需仓库设置里开启"),
    ("Release Notes", "每次发版写清解决什么，带关键名词", "AI", "Release 页也会被索引"),
    ("文档站", "GitHub Pages / 独立域名，承接长内容", "人工", "README 只做路由"),
    ("生态互链", "相邻项目的 issue 里有人提过这个需求 → 回帖告知", "人工", "不刷屏"),
]

AUDIT_ITEMS = [
    ("issue 模板", [".github/ISSUE_TEMPLATE"], "dir"),
    ("PR 模板", [".github/pull_request_template.md"], "file"),
    ("CONTRIBUTING", ["CONTRIBUTING.md", "CONTRIBUTING.md".lower()], "file_ci"),
    ("SECURITY", ["SECURITY.md"], "file_ci"),
    ("行为准则", ["CODE_OF_CONDUCT.md"], "file_ci"),
    ("CHANGELOG", ["CHANGELOG.md"], "file_ci"),
    ("更新日志规范", ["CHANGELOG.md"], "has_keepachangelog"),
]


def _exists(root: Path, names: list[str], kind: str) -> bool:
    for n in names:
        p = root / n
        if kind == "dir" and p.is_dir() and any(p.iterdir()):
            return True
        if kind != "dir" and p.exists():
            return True
    if kind == "file_ci":
        low = {f.name.lower() for f in root.iterdir() if f.is_file()}
        return any(n.lower() in low for n in names)
    if kind == "has_keepachangelog":
        p = root / "CHANGELOG.md"
        if not p.exists():
            return False
        return "Keep a Changelog" in p.read_text(encoding="utf-8", errors="ignore")
    return False


def audit(root: Path) -> list[dict]:
    out = []
    for label, names, kind in AUDIT_ITEMS:
        ok = _exists(root, names, kind)
        out.append({"item": label, "pass": ok,
                    "fix": "" if ok else f"补 {names[0]}",
                    "who": "AI"})
    out.append({"item": "Discussions 已开启", "pass": None,
                "fix": "仓库 Settings → Features → Discussions（本地无法检测）",
                "who": "人工"})
    out.append({"item": "good-first-issue 标签", "pass": None,
                "fix": "给 3–5 个入门 issue 打标，降低首次贡献门槛", "who": "人工"})
    out.append({"item": "首个 Release 已发布", "pass": None,
                "fix": "Release Notes 写「解决什么」而非文件清单", "who": "人工"})
    return out


def render(b: dict) -> str:
    L: list[str] = []
    a = L.append
    a(f"# 发布计划 · {b.get('product', '?')}")
    a("")
    a(f"> 定位句：{b.get('positioning_sentence', '—')}")
    a("")
    a("## 一句话规则")
    a("")
    a("**只发一个大地方，看一天反应，再决定要不要铺开。** "
      "同时发五个渠道，等于每个都只发了一条没人回应的帖子。")
    a("")

    a("## 时序")
    a("")
    a("| 时间 | 动作 | 内容 |")
    a("|---|---|---|")
    for t, act, detail in TIMELINE:
        a(f"| {t} | {act} | {detail} |")
    a("")

    a("## 渠道清单")
    a("")
    a("渠道写具体版块 / 话题 / 群，不写平台名。「Reddit」不是渠道，「r/devops」才是。")
    a("")
    a("| # | 渠道 | 帖子标题 | 语言 | 顺序 |")
    a("|---|---|---|---|---:|")
    for c in b.get("channels") or []:
        a(f"| {c.get('order', '')} | {c.get('where', '—')} | "
          f"{c.get('title', '—')} | {c.get('language', '—')} | {c.get('order', '')} |")
    a("")
    a("标题模板：`{痛点}，我做了个 {是什么}`——产品名放句尾，或干脆不放。")
    a("")

    a("## 发布后复利")
    a("")
    a("发布只是第一天。下面这些是**持续**带来曝光的入口，大多数项目漏掉。")
    a("")
    a("| 入口 | 做什么 | 执行者 | 注意 |")
    a("|---|---|---|---|")
    for name, what, who, note in COMPOUND:
        a(f"| {name} | {what} | {who} | {note} |")
    a("")

    a("## 社区装置")
    a("")
    a("Nadia Eghbal：开源的瓶颈不是吸引用户，是维护。stadium 形态（海量用户 + 极少贡献者）"
      "最脆——所以装置要在 star 到来**之前**装好。")
    a("")
    a("- issue 模板（bug / feature 各一，含脱敏提醒）")
    a("- PR 模板（改了什么 / 怎么验证 / 是否含敏感数据）")
    a("- good-first-issue 标签 + 3–5 个入门任务")
    a("- Discussions 三类：Announcements / Q&A / Ideas")
    a("- SECURITY.md 私密报告渠道")
    a("")

    a("## 不做")
    a("")
    a("- 不刷 star、不互关、不买推广——GitHub 会清，且会毁掉可信度")
    a("- 不在不相关的仓库刷 issue")
    a("- 不复制粘贴同一段文案到多个渠道")
    a("")
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser(description="L4 分发：发布时序 + 渠道 + 复利 + 社区装置")
    ap.add_argument("--brief")
    ap.add_argument("--out")
    ap.add_argument("--audit", metavar="REPO", help="体检本地仓库的社区装置")
    ap.add_argument("--template", action="store_true")
    args = ap.parse_args()

    if args.template:
        print(json.dumps({
            "product": "你的项目名",
            "positioning_sentence": "给 {群体} 的 {是什么}：它 {最硬的一点}",
            "channels": [
                {"where": "具体版块 / 话题 / 群（不写平台名）",
                 "title": "{痛点}，我做了个 {是什么}",
                 "language": "zh", "order": 1},
            ],
        }, ensure_ascii=False, indent=2))
        return 0

    if args.audit:
        root = Path(args.audit).expanduser().resolve()
        if not root.is_dir():
            print(f"路径不存在: {root}", file=sys.stderr)
            return 2
        items = audit(root)
        ok = sum(1 for i in items if i["pass"] is True)
        todo = [i for i in items if i["pass"] is False]
        print(f"# 社区装置体检 · {root.name}\n")
        print("| 项 | 状态 | 处理 | 执行者 |")
        print("|---|:---:|---|---|")
        for i in items:
            mark = "✅" if i["pass"] is True else "❌" if i["pass"] is False else "⬜"
            print(f"| {i['item']} | {mark} | {i['fix'] or '—'} | {i['who']} |")
        print(f"\n**自动可查项：{ok}/{len([i for i in items if i['pass'] is not None])} 通过**；"
              f"另有 {len([i for i in items if i['pass'] is None])} 项需人工确认。")
        return 0 if not todo else 1

    if not args.brief:
        ap.print_help()
        return 2
    b = json.loads(Path(args.brief).read_text(encoding="utf-8"))
    if args.out:
        Path(args.out).write_text(render(b), encoding="utf-8")
        print(f"[+] 已写入 {args.out}")
    else:
        print(render(b))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
