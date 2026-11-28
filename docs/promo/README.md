# 30 秒宣传片

片子是**用 [huashu-motion](https://github.com/alchaincyf/huashu-motion) 做的**——不是从零写的合成，
是这个项目自己的 t2「发布会界面」语法 + 引擎 + 音乐库。

| 文件 | 说明 |
|---|---|
| `kit-promo-30s.mp4` | 成片：1920×1080 / 30 fps / **30.000 s** / −14.2 LUFS / 峰值 −1.5 dBFS / 26 MB |
| `poster.jpg` | 落款帧（用于 README 首屏） |
| `teaser.gif` | 前 6.58 s，800px / 10 fps |
| `source/index.html` | 合成源文件（clip-spec 就是整部片子的内容） |
| `source/treatment.md` | 节奏表、四个定帧、连续性链、偏离参考的理由 |
| `source/calm-tech.mp3` | 音乐（huashu-motion 音乐库，许可见上游 `music/LICENSE.md`） |

## 片子里的东西都是真的

- 终端截图是本机跑出来的输出（`positioning.py --check` / `audit.py .`），不是画的界面
- 背景深蓝钢灰＝产品自己的 `--paper`/`--ink`/`--navy` 家族，不是模板默认的品红
- 数字：`4.9 / 14`、`14.0 / 14`、`80 / 100`、`19 / 19`、`10 个脚本` 全部能在仓库里复算

## 引擎与检查

```sh
om check .              # 0 errors 0 warnings
om sound .              # 12/12 剪辑点落在节拍上
om render .             # → out/…-v2.mp4
om qa out/…-v2.mp4     # 无单帧突变、无空首帧
```

两处对 huashu-motion 的偏离，都写在 `source/treatment.md` 里：
1. 强调色用产品海军蓝 `#132A5E` 的同色相提亮版（深底上原色不可见）
2. t2 语法默认的品红光斑换成产品自己的深蓝/钢灰；首帧改成 62% 进度入画（首帧即海报）
