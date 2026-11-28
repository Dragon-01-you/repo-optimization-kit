# 30 秒片 · repo-optimization-kit

片子讲一件事：**门面满分不等于有人用。**

一个 561 行 README、9 枚徽章、审计 94 分的仓库，策略层只有 **4.9 / 14**——因为从来没有一份
`POSITIONING.md`。补上之后，同一项拿满。

## 这是什么

30.000 s / 1920×1080 / 30 fps / −14.2 LUFS / 峰值 −1.5 dBFS。
音乐是 huashu-motion 音乐库的 `calm-tech`；12 个剪辑点全部落在它的 100 bpm 节拍网格上。

## 怎么做的（一个具体细节）

不是从零写的合成，是 [huashu-motion](https://github.com/alchaincyf/huashu-motion) 的 **t2「发布会界面」语法**
+ 它的引擎 + 它的音乐库。片子里出现的终端截图是本机真跑出来的 `positioning.py --check` 和
`audit.py .` 的输出，一个字都没画；背景的深蓝钢灰是产品自己的 `--paper` / `--ink` / `--navy` 家族，
不是模板默认的品红。

两处对上游的偏离（都记在 `treatment.md` 里）：

1. 强调色用产品海军蓝 `#132A5E` 的同色相提亮版——深底上原色几乎看不见
2. t2 默认首帧是空的（标题从模糊里浮出），改成 62% 进度入画，**首帧即海报**

## 数字都能复算

`4.9 / 14` · `14.0 / 14` · `82 / 100` · `19 / 19` · `10 个脚本`

## 链接

- 成片：`docs/promo/kit-promo-30s.mp4`
- 首屏海报：`docs/promo/poster.jpg`
- 制作说明：[`docs/promo/README.md`](https://github.com/Dragon-01-you/repo-optimization-kit/blob/main/docs/promo/README.md)
- 源文件（片子是代码）：`docs/promo/source/index.html`
