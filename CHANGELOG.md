# 更新日志

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，遵循[语义化版本](https://semver.org/lang/zh-CN/)。

## [3.2.0] — 2026-12-18

> 修复 v3.1 的漏洞：L3 可得性全靠人工自评，AI 可以写完 README 就宣布「已优化」，
> 而仓库在 GitHub 搜索里根本搜不到。这是「只靠写文档永远解决不了」的结构性盲区。

### 新增
- **`scripts/discoverability.py`**：实测仓库能不能被搜到，不给自评留空间
  - 检查 description **前 100 字符**内有无目标检索词（搜索结果与卡片只显示这一段）
  - 列出每个 topic 的 `total_count`，标注 `<100` 为可争夺
  - 用目标词实际搜一遍，输出真实排名；未进前 20 即判失败
  - 离线模式 `--desc` 只查描述，不联网、不需要 gh
- **`SKILL.md` 新增「Stage 3 闸门：搜不到就不算做完」**：目标词未进前 20 时不许写「已优化完成」；
  遇 403 停下来交给人，不得反复重试换端点硬绕

### 变更（关键纠错）
- `01-repo-seo.md` 第 7 节原写「README 是否包含用户搜索的原句」是排序因素——**这是错的**。
  GitHub **默认搜索只索引 `name` / `description` / `topics`，不索引 README**，加 `in:readme` 才查 README。
  已改为正确口径，并补上对照实验的复现命令。
- `01-repo-seo.md` 补「description 前 100 字符决定生死」与「按 `topic:xxx` 的 `total_count` 选词」两节
- `01-repo-seo.md` 新增第 8 节「为什么搜索引擎也搜不到」：GitHub 无逐仓库 sitemap，
  IndexNow 只对自有域名有效，收录只能靠反链
- 验收清单改为 9 条，最后一条是「用目标词实搜，自己在前 20 名」——唯一算数的标准
- 冒烟测试新增 3 项可得性断言（25 → 29 项）

## [3.1.0] — 2026-12-18

> 修复 v3.0 的漏洞：L1 定位没有停下来问项目所有者，AI 可以自己给定位、自己宣布「4/4 通过」。

### 新增
- **L1 人工确认闸门**：定位归项目所有者，AI 只提问、整理、校验。
  - brief 必须带 `confirmation.confirmed_by` / `confirmed_at`（YYYY-MM-DD）
  - `--check` 缺确认判不通过；`--out` 未确认**拒绝写** `POSITIONING.md`
  - `--lint` 要求文档里有 `> 确认：<所有者> 于 <YYYY-MM-DD> 确认` 一行，写「待确认」判不通过
- `SKILL.md` 新增「L1 闸门」与「人机分工」两节：哪些步骤必须停下来等所有者（定位、发布渠道），
  以及 AI 自定定位的典型症状（替所有者写群体、自填 confirmation、没问过就宣布通过）
- `10-positioning.md` 新增「先停：定位归项目所有者」：五问清单、AI 允许/不允许做的事、怎么问不像审问
- 冒烟测试新增 6 项闸门断言（19 → 25 项）

### 变更
- `positioning.py --template` 增加 `confirmation` 字段（默认空，逼着人填）
- `--check --json` 输出增加 `confirmed` 布尔字段

## [3.0.0] — 2026-11-28

> 从「门面优化」升级为「五层方法」：补上了 v2 缺失的定位层与分发层。

### 新增
- **L1 定位**（`positioning.py`）：四真四伪自检、竞争替代品地图（含非产品替代）、
  生成与校验 `POSITIONING.md`。故意填身份大类和伪需求时四项全判伪。
- **L2 信息架构**（`message.py`）：一句话 ≤25 单位、支柱 2–3 根、每根必须挂证据、
  异议 ≥5 条，含层级 lint 与复述测试。
- **文字体检**（`voice.py`）：空泛词、三连排比、假对比、钩子句、长句、抽象名词堆砌，
  定位到行号并给改法。
- **L4 分发**（`launch.py`）：发布时序 T-7→T+30、渠道清单、发布后复利 9 项、
  社区装置审计（自动可查 7 项 + 人工 3 项）。
- **L5 度量**（`metrics.py`）：star 之外六指标 + JSON 快照 + 跨期 diff。
- 5 份新参考手册：定位、信息架构、品牌资产、分发、度量。
- CI：四版本矩阵跑 ruff + 全脚本 `--help` + 模板/示例契约。

### 变更
- 评分从七维改为八维，新增「策略层」14 分，其余按比例下调。
  **没有定位文档的仓库拿不到 A**——同一仓库旧口径 94、新口径 86。
- `make_terminal_gif.py`：自动选择 CJK 字体，找不到时明确警告，不再静默输出方块。

### 修复
- 终端 GIF 在无 CJK 字体环境下中文渲染为豆腐块。

## [2.0.0] — 2026-11-04

### 新增
- Stage 0 定档（路由器 / 手册 / 研究型）
- `references/00-rubric.md`：评分唯一事实源
- `references/08-archetypes.md`：uv / whisper / shadcn 拆解
- `scripts/benchmark.py`：远程对标，判档后再比
- `audit.py --artifacts`：固定落盘 `REPO-AUDIT.md` + `ACTION-PLAN.md`

## [1.0.0] — 2026-10

### 新增
- 初版：`audit.py`、`render_svg.py`、`make_terminal_gif.py`、`crop_social_preview.py`
- 门面 / SEO / GEO / 内容 / 社区 / 工程 / 安全 七维评分
