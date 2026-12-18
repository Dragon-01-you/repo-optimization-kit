---
name: repo-optimization-kit
description: "把 GitHub 仓库优化到顶尖开源项目标准的五层方法：L1 定位（对谁说、竞争替代品、四真四伪判定，必须由项目所有者确认、AI 不得自定）、L2 信息架构（一句话→三支柱→证据→异议）、L3 可得性（README/SEO/GEO/llms.txt/配图/宣传片/品牌资产）、L4 分发运营（发布时序、渠道、发布后复利、社区装置）、L5 度量（star 之外的六个指标与快照对比）。用于新仓库发布前包装、既有仓库改造、README 重写、定位诊断、demo GIF、social preview、对标顶尖仓库，或用户问「为什么没人用/没 star」「怎么让 AI 搜索引用我」。"
license: MIT
compatibility: "需要 Python 3.10+。positioning/message/voice/launch 零依赖离线可跑；audit/benchmark/metrics 需网络与 GITHUB_TOKEN 才能查远端；SVG 渲染需 headless Chrome（可降级 rsvg-convert）。"
metadata:
  author: xh-forensics
  version: "3.1.0"
  updated: "2026-12-18"
---

# Repo Optimization Kit · v3.1

把仓库包装成「值得点 star」的样子。**五层顺序不能反**：先定人群，再定话术，再谈被看见，最后谈持续。

> **v3.1 硬闸门**：L1 定位由**项目所有者**确认，AI 不得自行拍板。见下面「L1 闸门」。

## When to use

- 「帮我包装 / 优化 README / 加徽章和演示」
- 「这个仓库为什么没人用 / 没 star」「这个产品给谁用」
- 「怎么让 AI 搜索引用我的项目」（GEO / AEO / llms.txt）
- 「做一个 30 秒宣传片 / 终端 GIF / 社交预览图」
- 「对标 XX 仓库，我们差在哪」
- 「发布前检查一遍，别丢人」

## 五层模型

| 层 | 问题 | 脚本 | 手册 |
|---|---|---|---|
| **L1 定位** | 对谁说？不用你会用什么？ | `positioning.py` | [10-positioning.md](references/10-positioning.md) |
| **L2 信息架构** | 一句话怎么说？三根支柱是什么？ | `message.py` | [11-message.md](references/11-message.md) |
| **L3 可得性** | 被找到吗？被认出吗？ | `discoverability.py` / `audit.py` / `benchmark.py` / `render_svg.py` | 01–09 各篇 |
| **L4 分发运营** | 发在哪？发完呢？ | `launch.py` | [12-distribution.md](references/12-distribution.md) |
| **L5 度量** | 除了 star 看什么？ | `metrics.py` | [13-metrics.md](references/13-metrics.md) |

文字层横跨：`voice.py` 扫 AI 味（空泛词 / 三连排比 / 假对比 / 无主语句）。

## L1 闸门：定位由项目所有者确认，AI 不得自定

**这是硬约束，先于任何改写。** 定位（群体 / 约束 / 需求 / 品类）是项目所有者的决定，不是 AI 的推断。
AI 在 L1 只能做三件事：**问 → 整理 → 校验**。

1. **先问，别猜**：按 [10-positioning.md](references/10-positioning.md) 的五问向项目所有者提问
   （用 AskUserQuestion 或直接停下来等回复）。所有者的回答逐字记进 brief，不要替他改写成「更像定位」的话。
2. **停一次**：把 brief + 四真四伪结果 + 候选定位摆给所有者，**停下来等一句明确确认**（「确认」/「改 X」）。
   没有这句确认，不得写 `POSITIONING.md`，不得改 README。
3. **确认后才落盘**：在 brief 的 `confirmation` 里填 `confirmed_by` / `confirmed_at` / `note`（所有者原话），
   再 `--out`。`positioning.py --check` 与 `--lint` 都会校验这一行——缺确认直接判不通过。

AI 自定定位的典型症状（出现即停，退回 L1）：

- 替所有者写了「群体」，或把身份大类改写成「更像群体」的句子来凑通过；
- 在 brief 里自己填 `confirmation`；
- 没问过所有者就宣布「四真四伪 4/4 通过」并开始改 README。

## 人机分工（哪些步骤必须停下来等人）

| 步骤 | 谁做 | 是否必须停下来 |
|---|---|---|
| L1 定位（群体 / 约束 / 需求 / 品类） | **项目所有者回答**，AI 提问 + 整理 + 校验 | **必须**：等所有者一句确认 |
| L2 一句话 / 三支柱 | AI 起草，基于已确认的 L1 | 给所有者过目 |
| L3 README / SEO / GEO / 配图 | AI 执行 | 不用停，但改动前说明 |
| 社交预览上传、DNS、付费服务 | **只能人做** | 写进「人工步骤」清单 |
| L4 发布渠道与时机 | 所有者决定 | **必须**：AI 只给候选 |

## 确定性触发映射

| 用户说的 | 走哪条 | 必读 |
|---|---|---|
| 优化这个仓库 / 发布前检查 | L1→L5 全跑（**L1 先停下来问所有者**） | 本文全部 |
| 为什么没人用 / 没 star / 给谁用 | **只跑 L1**，别急着改 README | 10-positioning |
| 没有定位文档 / 定位是 AI 写的 | 只跑 L1 闸门：向所有者提问、确认、重写 | 10-positioning |
| 重写 README / 改文案 | L2 + L3，先确认 L1 已完成 | 11-message、03-readme |
| 让 AI 搜索收录 / GEO / AEO | L3 | 02-geo |
| 做演示 / 宣传片 / 配图 | L3 | 04-visuals、05-promo-video |
| 对标顶流仓库 | `benchmark.py` | 08-archetypes |
| 要发布 / 发版 / 发了没反应 | L4 | 12-distribution |
| 数据怎么样 / 要不要投广告 | L5 | 13-metrics |

## Commands

```bash
# ---- L1 定位（先做这个；brief 填完先给所有者确认，再把确认写进 confirmation）----
python3 scripts/positioning.py --template > brief.json
python3 scripts/positioning.py --brief brief.json --check      # 四真四伪 + 确认闸门
python3 scripts/positioning.py --brief brief.json --out POSITIONING.md   # 未确认会拒绝写
python3 scripts/positioning.py --lint POSITIONING.md

# ---- L2 信息架构 ----
python3 scripts/message.py --template > message.json
python3 scripts/message.py --brief message.json --out MESSAGE.md
python3 scripts/message.py --lint MESSAGE.md

# ---- 文字体检 ----
python3 scripts/voice.py README.md
python3 scripts/voice.py README.md --max-score 85              # CI 用

# ---- L3 可得性 ----
python3 scripts/discoverability.py --repo owner/repo --keywords "obsidian,json canvas,mcp"
python3 scripts/audit.py /path/to/repo --artifacts ./out        # 评分卡 + 行动清单
python3 scripts/benchmark.py owner/repo                         # 对标顶流
python3 scripts/render_svg.py art.svg art.png --scale 2
python3 scripts/make_terminal_gif.py --lines-json '[...]' --out assets/demo.gif
python3 scripts/crop_social_preview.py in.png assets/social_preview.jpg

# ---- L4 分发 ----
python3 scripts/launch.py --brief launch.json --out LAUNCH.md
python3 scripts/launch.py --audit /path/to/repo                 # 社区装置体检

# ---- L5 度量 ----
python3 scripts/metrics.py --repo owner/repo --pypi your-pkg \
    --snapshot .metrics/2026-11.json --out METRICS.md
python3 scripts/metrics.py --diff .metrics/2026-10.json .metrics/2026-11.json
```

## Workflow

### Stage 0 · 定档（结构决策，不是定位决策）

| 档位 | 特征 | README 策略 |
|---|---|---|
| **路由器** | 有独立文档站 | 20–40 行：一句话 + Hero + 文档链接 + 贡献 + 协议 |
| **手册** | README 是唯一入口 | 完整黄金结构 |
| **研究型** | 论文 / 模型 / 实验产物 | 结果先行：指标表 + 图 + 复现命令 + 引用 |

判错档位的代价：手册写成路由器 → 用户装不起来；路由器写成手册 → 首屏被目录淹没。
详见 [08-archetypes.md](references/08-archetypes.md)。

### Stage 1 · L1 定位（唯一必须停下来问人的一步）

**先停：向项目所有者提问，不要自己给定位**（见上面「L1 闸门」）。
五问逐条问、逐条记原话 → 整理进 brief → 把四真四伪结果与候选定位摆给所有者 → **等一句明确确认** →
把确认写进 `confirmation` → 才能 `--out` 与 `--lint`。

四真四伪必须全过：群体真实 / 约束不可选 / 需求独立 / 现状难受。
**「加验证」意味着 A 项要有证据**：这群人在哪出现、怎么自称、有没有 ≥3 个帖子在讨论这个痛。

结论只有两个：**改产品**，或**改文字**。两个都要的，先改产品。

只要出现身份大类（「开发者」「企业」「有需求的人」）、伪场景（「随时随地」）、
伪需求（「更好更快更方便」），一律打回。

### Stage 2 · L2 信息架构

一句话 ≤18 个单位（上限 25）；支柱 2–3 根；每根必须挂证据；
异议 ≥5 条；明写「不是什么」。

### Stage 3 · L3 可得性

- 元数据：描述、topics、命名、社交预览 → [01-repo-seo.md](references/01-repo-seo.md)
- GEO：llms.txt、问答表、事实表、机读数据 → [02-geo.md](references/02-geo.md)
- README 结构 → [03-readme.md](references/03-readme.md)
- 品牌资产与物理入口 → [09-brand-assets.md](references/09-brand-assets.md)
- 配图 / GIF / 宣传片 → [04-visuals.md](references/04-visuals.md)、[05-promo-video.md](references/05-promo-video.md)

### Stage 3 闸门：搜不到就不算做完

**GitHub 默认搜索只索引 `name` / `description` / `topics`，不索引 README。**
所以「README 写得很漂亮」和「能被搜到」是两件事，前者不能推出后者。

- 做完元数据改动后，**必须**跑 `discoverability.py` 实测，不能自评通过
- 只要目标词仍未进前 20，就只能报「已做 X，实测仍未命中，原因是 Y」，**不许写「已优化完成」**
- description / topics 属于 `administration:write` 权限，`ghu_` 令牌大概率 403。
  遇到 403 就**停下来交给人**，把待填内容整理成清单，不要反复重试或换端点硬绕
- 搜索引擎（Google/Bing）收录靠外链，`github.com` 不是用户域名，IndexNow 无从提交。
  这部分只能靠外部文章与 awesome-list 反链，属人工环节

### Stage 4 · L4 分发

只发一个大地方，看一天反应，再决定铺开。
发布后复利清单里最容易漏的是「issue 标题会被 GitHub 索引」。
社区装置要在 star 到来之前装好——Eghbal 说成功本身就是陷阱。

### Stage 5 · L5 度量

只看两个数：**渗透**（stars/下载）与**未响应率**。
前者涨、后者不涨 = 健康；两者都涨 = 在制造维护债。

### Stage 6 · 验收与交付

```bash
python3 scripts/audit.py /path/to/repo --artifacts ./out
bash scripts/verify_push.sh owner/repo
```

## 证据契约（每条发现都要长这样）

```
Finding    一句话说问题
Evidence   具体元素/指标/片段 + 来源（文件:行、API 字段、截图行号）
Impact     为什么影响获客/转化/被引用
Fix        可执行的一步（改哪个文件、改成什么）
Confidence Confirmed | Likely | Hypothesis
```

| 标签 | 什么时候用 |
|---|---|
| `Confirmed` | 有脚本输出 / API 返回 / 截图可直接证明 |
| `Likely` | 结构信号强但缺一环 |
| `Hypothesis` | 无法验证（无权限、无 API、需人工）——必须进「未完成项」 |

反例：「README 不够吸引人」——没有 Evidence、没有 Fix、无法验证。

## 交付物（固定两份，缺一不可）

1. **`REPO-AUDIT.md`** —— 评分卡：总分/等级、八维得分、逐项 ✅⚠️❌、置信标签
2. **`ACTION-PLAN.md`** —— 按「收益/成本」排序：做什么、改哪个文件、怎么验证、谁来做

L1/L2 另有 `POSITIONING.md` 与 `MESSAGE.md`。
模板：[templates/](templates/)。

## 评分规则

八维 100 分：策略层 14 / 门面 16 / SEO 14 / GEO 20 / 内容 14 / 社区 8 / 工程 8 / 安全 6。
rubric 是**唯一事实源** → [00-rubric.md](references/00-rubric.md)。

> v3.0 口径变更：新增策略层 14 分。没有定位文档的仓库拿不到 A。

## 硬约束

- **不虚构**：演示、案例、数字必须来自真实运行；估算标 `~`。数字要能在仓库里复算
- **环境失败 ≠ 仓库缺陷**：网络/权限/限流导致的失败标 `Environment limitation`，继续跑其余项
- **不堆词**：每个形容词都要能被一个事实替换
- **人工步骤必须显式列出**：社交预览上传、DNS、付费服务
- **一次 PR 一件事**：大改 README 前先开分支
- **定位没过不改文案**：改的是定位，不是措辞
- **定位不由 AI 拍板**：群体 / 约束 / 需求 / 品类必须来自项目所有者；`confirmation` 未填不得写 `POSITIONING.md`、不得改 README

## 参考索引

| 文件 | 层 | 内容 |
|---|---|---|
| [00-rubric.md](references/00-rubric.md) | — | 权重、等级锚点、证据格式、常见误判 |
| [10-positioning.md](references/10-positioning.md) | L1 | Dunford 五步、四真四伪、收窄≠只服务一小撮 |
| [11-message.md](references/11-message.md) | L2 | 一句话、三支柱、证据类型、异议、复述测试 |
| [01-repo-seo.md](references/01-repo-seo.md) | L3 | 描述 / topics / 命名 / 社交预览 |
| [02-geo.md](references/02-geo.md) | L3 | llms.txt / 问答结构 / 事实表 / 分发与度量 |
| [03-readme.md](references/03-readme.md) | L3 | 黄金结构、排版、锚点、双语 |
| [04-visuals.md](references/04-visuals.md) | L3 | SVG→PNG、GIF、社交图、风格规范 |
| [05-promo-video.md](references/05-promo-video.md) | L3 | 30 秒片全流水线 |
| [08-archetypes.md](references/08-archetypes.md) | L0 | 三档 README + uv/whisper/shadcn 拆解 |
| [09-brand-assets.md](references/09-brand-assets.md) | L3 | 双重危机、识别资产、物理可得性 7 入口 |
| [12-distribution.md](references/12-distribution.md) | L4 | 发布时序、渠道、复利、社区装置 |
| [13-metrics.md](references/13-metrics.md) | L5 | 六指标、怎么读两个数、快照对比 |
| [06-ci-release.md](references/06-ci-release.md) | — | CI / 测试 / Release / 社区文件 |
| [07-gotchas.md](references/07-gotchas.md) | — | 权限、渲染、Shell、视频、合规踩坑 |
