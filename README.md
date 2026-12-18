# Repo Optimization Kit · v3.1

[![CI](https://github.com/Dragon-01-you/repo-optimization-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/Dragon-01-you/repo-optimization-kit/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](#环境要求)
[![Dependencies](https://img.shields.io/badge/runtime%20deps-0-brightgreen.svg)](#环境要求)
[![Stars](https://img.shields.io/github/stars/Dragon-01-you/repo-optimization-kit?style=social)](https://github.com/Dragon-01-you/repo-optimization-kit)

把任意 GitHub 仓库包装到「值得点 star」的水准。**给 AI 用，不给人用。**

五层顺序不能反：**先定人群，再定话术，再谈被看见，最后谈持续。**

**L1 定位由项目所有者确认，AI 不得自定**：AI 只提问、整理、校验；brief 的 `confirmation` 没填，`positioning.py` 拒绝写 `POSITIONING.md`、`--lint` 判不通过。

[![30 秒宣传片](docs/promo/poster.jpg)](docs/promo/kit-promo-30s.mp4)

![30 秒片前 6.6 秒](docs/promo/teaser.gif)

30 秒说明为什么「门面满分」不等于「有人用」：策略层 4.9 / 14 的仓库，补上定位文档后同一项拿满。
片子用 [huashu-motion](https://github.com/alchaincyf/huashu-motion) 的 t2 语法做成，终端截图是真跑出来的。
→ **[看片](docs/promo/kit-promo-30s.mp4)** · [teaser](docs/promo/teaser.gif) · [制作说明](docs/promo/README.md)

- 1 个主技能 `SKILL.md`（触发映射 + 五层工作流 + 证据契约）
- 13 份参考手册（按需加载，不占上下文）
- 10 个可运行脚本（7 个零依赖 · 2 个要 Pillow · 1 个要 Chrome）
- 6 个模板 + 4 个示例

## 环境要求

| 依赖 | 版本 | 用于 |
|---|---|---|
| Python | ≥ 3.10 | 全部脚本 |
| Pillow | 任意 | `make_terminal_gif.py` / `crop_social_preview.py` |
| headless Chrome | 任意 | `render_svg.py`（缺库时可降级 rsvg-convert） |
| `GITHUB_TOKEN` | — | 仅 `audit.py --remote` / `benchmark.py` / `metrics.py` 读公开元数据 |

除上述两项外，其余脚本**零依赖**，不需要虚拟环境。

## 路线图

- [x] 五层模型与五个对应脚本
- [x] L1 人工确认闸门（v3.1：所有者确认后才写 POSITIONING.md）
- [x] 文字体检（`voice.py`）
- [x] `llms.txt` 模板与 GEO 检查
- [x] CI 四版本矩阵
- [ ] 英文 README（面向 build in public 的国际受众）
- [ ] `pyproject.toml` 与 pip 安装路径
- [ ] 失败样本库（高投入 0 star 的仓库，脱敏后）
- [ ] Node / Go 生态的等价脚本


## 目录

- [五层](#五层)
- [终端演示](#终端演示)
- [环境要求](#环境要求)
- [怎么交给别的 AI](#怎么交给别的-ai)
- [5 分钟上手](#5-分钟上手)
- [包含什么](#包含什么)
- [相比 v2 的关键变化](#相比-v2-的关键变化)
- [设计来源](#设计来源都可公开查证)
- [路线图](#路线图)
- [参与贡献](#参与贡献)

## 五层

| 层 | 一句话 | 脚本 |
|---|---|---|
| **L1 定位** | 对谁说？不用你会用什么？（**项目所有者确认**） | `positioning.py` |
| **L2 信息架构** | 一句话怎么记？三根支柱是什么？ | `message.py` |
| **L3 可得性** | 被找到吗？被认出吗？ | `audit.py` `benchmark.py` `render_svg.py` |
| **L4 分发运营** | 发在哪？发完呢？ | `launch.py` |
| **L5 度量** | 除了 star 看什么？ | `metrics.py` |

横跨：`voice.py` 扫正文的 AI 味（空泛词 / 三连排比 / 假对比 / 无主语句）。

## 怎么交给别的 AI

**方式一（推荐）**：整个 `repo-optimization-kit/` 放进它的 skills 目录。
`SKILL.md` 的 `name` 与目录名一致，符合 Agent Skills 规范。

**方式二**：上传 zip，配一句话：

> 用 `repo-optimization-kit` 优化这个仓库。**先跑 L1 闸门**：先向我提问、拿到我的确认后
> 再 `scripts/positioning.py` 出 `POSITIONING.md` 并通过 `--lint`，再做 L2/L3。
> 每阶段给我验证证据（curl 状态 / CI run / 截图 / 抽帧）；做不到的标 `Hypothesis` 并写进未完成项。

**方式三**：只复制 `SKILL.md` + `scripts/positioning.py` + `scripts/audit.py`，其余按需再取。

## 终端演示

![五层流水线演示](assets/demo.gif)

真实运行输出：定位自检四项全过 → 审计打出 86/B → 文字体检命中两处。

## 5 分钟上手

```bash
# L1 定位（先做这个；brief 先给项目所有者确认，把确认写进 confirmation 再落盘）
python3 scripts/positioning.py --template > brief.json
python3 scripts/positioning.py --brief brief.json --check      # 四真四伪 + 确认闸门
python3 scripts/positioning.py --brief brief.json --out POSITIONING.md   # 未确认会拒绝写

# L2 信息架构
python3 scripts/message.py --template > message.json
python3 scripts/message.py --brief message.json --out MESSAGE.md

# 文字体检
python3 scripts/voice.py README.md

# L3 评分 + 对标
python3 scripts/audit.py /path/to/repo --artifacts ./out
python3 scripts/benchmark.py owner/repo

# L4 / L5
python3 scripts/launch.py --audit /path/to/repo
python3 scripts/metrics.py --repo owner/repo --pypi your-pkg
```

评分：策略层 14 / 门面 16 / SEO 14 / **GEO 20** / 内容 14 / 社区 8 / 工程 8 / 安全 6。
`>=80` 返回 0，可接 CI 做「门面不许退步」。

## 包含什么

```
SKILL.md                  主入口：五层 / 触发映射 / 命令表 / 证据契约
references/
  00-rubric.md            八维权重、等级锚点、证据格式（唯一事实源）
  10-positioning.md       L1 先停：所有者确认闸门；Dunford 五步、四真四伪、收窄≠只服务一小撮
  11-message.md           L2 一句话、三支柱、证据类型、异议、复述测试
  01-repo-seo.md          L3 描述 / topics / 命名 / 社交预览
  02-geo.md               L3 llms.txt / 问答结构 / 事实表 / 分发与度量
  03-readme.md            L3 黄金结构 / 排版 / 锚点 / 双语
  04-visuals.md           L3 SVG→PNG / GIF / 社交图 / 风格
  05-promo-video.md       L3 30 秒片：八镜 / 母版 / 三件套 / 抽帧 QA
  08-archetypes.md        三档 README + uv / whisper / shadcn 拆解
  09-brand-assets.md      L3 双重危机、识别资产、物理可得性 7 入口
  12-distribution.md      L4 发布时序、渠道、复利、社区装置
  13-metrics.md           L5 六指标、怎么读两个数、快照对比
  06-ci-release.md        CI / 测试 / Release / 社区文件
  07-gotchas.md           权限、渲染、Shell、视频、合规踩坑表
scripts/
  positioning.py          四真四伪自检 + 人工确认闸门 + 竞争替代品地图 + 生成/lint
  message.py              一句话 → 三支柱 → 证据 → 异议 + 层级 lint
  voice.py                AI 味扫描，定位到行号并给改法
  launch.py               发布时序 + 渠道 + 复利 + 社区装置审计
  metrics.py              star 之外六指标 + 快照 diff
  audit.py                八维 100 分 + --artifacts 双产物
  benchmark.py            远程对标，判档后再比
  render_svg.py           SVG → 2x PNG（Chrome，可降级）
  make_terminal_gif.py    纯 PIL 终端演示 GIF
  crop_social_preview.py  16:9 → 1280×640
  verify_push.sh          推送前后敏感信息检查
templates/                REPO-AUDIT / ACTION-PLAN / README 骨架 / llms.txt /
                          repo-metadata / film-outline
examples/                 真实评分卡 + 行动清单 + 一份完整定位（xh-forensics）
```

## 相比 v2 的关键变化

| 变化 | 为什么 |
|---|---|
| 新增 **L1 定位**（四真四伪 + Dunford 五步） | v2 从「档位」开始，那是结构决策，跳过了「给谁看」 |
| 新增 **L2 信息架构**（一句话 → 三支柱） | README 有 19 个 H2 不等于有信息架构 |
| 新增 **L4 分发**（含发布后复利） | 同类 kit 只写到「去哪发」，没人写发完呢 |
| 新增 **L5 度量**（六指标 + 快照） | star 衡量被看见，不衡量被使用 |
| 新增 **`voice.py`** | 句级反 AI 味，可定位到行号 |
| 评分加「策略层」14 分 | 没有定位文档就够不到 A |
| 明确「环境失败 ≠ 仓库缺陷」 | 限流、无权限标 `Hypothesis`，不误伤 |
| v3.1：**L1 必须项目所有者确认**（`confirmation` 闸门 + `> 确认：` 行） | v3.0 的漏洞：AI 自己给定位、自己宣布 4/4，定位错了后面全白做 |

## 设计来源（都可公开查证）

- [Agent Skills 规范](https://agentskills.io/specification)：frontmatter、正文 <500 行、渐进披露、引用一层深
- **April Dunford《Obviously Awesome》**：竞争替代品 → 独有属性 → 价值 → 谁最在意 → 市场品类（顺序固定）
- **Seth Godin**：最小可行市场；只对一群人说，别的人照样能用
- **Nadia Eghbal《Working in Public》**：开源是注意力经济；stadium 形态；「成功本身就是陷阱」
- **Ehrenberg-Bass（Byron Sharp）**：双重危机、心智/物理可得性、识别资产
- **Heavybit / DevGuild**：OSS go-to-market 与商业化课程
- **Evil Martians**：1140 轮 devtools 融资分析（star 到 A 轮、企业转化到 B 轮）
- [star-magnet](https://github.com/Tasihi89/star-magnet)：四真四伪判定、猜测隔离、四问预算
- [Agentic SEO Skill](https://github.com/Bhanunamikaze/Agentic-SEO-Skill)：确定性触发映射、证据格式、固定交付物
- [astral-sh/uv](https://github.com/astral-sh/uv) / [openai/whisper](https://github.com/openai/whisper) / [shadcn-ui/ui](https://github.com/shadcn-ui/ui)：三档 README 的真实样本

## 它不做什么

- 不替你编造功能、案例或数据
- 不替你决定定位——定位归项目所有者，AI 只提问、整理、校验
- 不能通过 API 上传社交预览图（GitHub 未开放）
- 不保证排名或引用率（GEO 是概率游戏，方法只提高上限）
- 不刷 star、不做互关、不买推广

## 参与贡献

见 [CONTRIBUTING.md](CONTRIBUTING.md)。提交前跑 `python3 tests/smoke.py`（25 项，零依赖）。

## 一条总原则

> **每个优化点都要可验证。** 改完立刻 curl 一次、截图一次、抽帧一次。
> 没有验证证据的「已优化」，等于没做。
