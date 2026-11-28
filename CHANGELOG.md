# 更新日志

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，遵循[语义化版本](https://semver.org/lang/zh-CN/)。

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
