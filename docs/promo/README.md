# 30 秒宣传片 · 源文件

片子是代码，不是剪辑软件工程：任意一帧都能重放。

| 文件 | 作用 |
|---|---|
| `source/index.html` | 合成。`window.render(t)` 是纯时间函数，`?t=12.5` 直接渲染该帧 |
| `source/render.js` | puppeteer 逐帧截图 → `out/frames/*.png` |
| `source/sound.py` | 按剪辑点合成音床（不是素材库） |
| `kit-promo-30s.mp4` | 成片：30.000 s / 1920×1080 / 30 fps / −14.0 LUFS / −1.4 dBTP / 1.3 MB |
| `poster.jpg` | 封面（S7 策略层 14.0/14） |
| `teaser.gif` | 6.58 s / 960×540 / 320 KB |

## 重跑

```bash
npm i puppeteer-core
node source/render.js --out out/frames --fps 30 --dur 30

python3 source/sound.py out/sound.wav
ffmpeg -y -i out/sound.wav -af "volume=5.1dB,alimiter=limit=-1.5dB:level=false" out/sound_master.wav

ffmpeg -y -framerate 30 -i out/frames/%04d.png -i out/sound_master.wav \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -b:a 192k -t 30.000 kit-promo-30s.mp4
```

## 剪辑点

`0.0 / 2.62 / 6.04 / 9.44 / 13.04 / 17.04 / 21.54 / 26.04`

`13.04` 是全片唯一的停顿，音床在这一帧用一次 sub-drop。改剪辑点必须同时改 `sound.py` 的 `CUTS`。

## 画面里的每个数字

| 数字 | 出处 |
|---|---|
| 561 行 / 19 个 H2 / 9 枚徽章 / 94 分 | `audit.py` 对 xh-forensics 的实测（旧七维口径） |
| 策略层 4.9 / 14 | 新八维口径下的实测值，缺 `POSITIONING.md` |
| 14.0 / 14、19 / 19、10 个脚本、0 依赖 | 本仓库补完定位后重跑的实测值 |

没有编造的数字。
