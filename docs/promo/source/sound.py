#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sound.py — 为片子合成一条与剪辑点对齐的极简音床。

不用素材库：所有声音都是算出来的，所以任意一帧都能重放，音量也可复算。
结构：
  垫底  pad   —— 55 / 110 / 165 Hz 三个正弦，慢呼吸，只为填满，不做旋律
  落点  thud  —— 每个镜头切换处一记下扫（90→45 Hz，80 ms 衰减）
  停顿  drop  —— 全片唯一的停顿（13.0 s）用一次 sub-drop + 静半拍
  收尾  tail  —— 28.2 s 起一个很轻的高频泛音，给落款一点空气

用法: python3 tools/sound.py out/sound.wav
"""
import math
import struct
import sys
import wave

SR = 48000
DUR = 30.0
N = int(SR * DUR)

# 与 index.html 的剪辑点严格一致
CUTS = [0.0, 2.62, 6.04, 9.44, 13.04, 17.04, 21.54, 26.04]
STOP = 13.04          # 全片唯一停顿
TAIL_FROM = 28.20

rng_state = 20261128


def noise() -> float:
    """确定性白噪声（不依赖 random 模块的版本差异）。"""
    global rng_state
    rng_state = (1103515245 * rng_state + 12345) & 0x7FFFFFFF
    return rng_state / 0x3FFFFFFF - 1.0


def main() -> int:
    out = sys.argv[1] if len(sys.argv) > 1 else "out/sound.wav"
    L = [0.0] * N
    R = [0.0] * N

    # ---- pad：三个正弦 + 慢呼吸 ----
    for i in range(N):
        t = i / SR
        breath = 0.5 + 0.5 * math.sin(2 * math.pi * t / 7.4)
        amp = 0.160 * (0.55 + 0.45 * breath)
        v = (math.sin(2 * math.pi * 55 * t) * 0.60
             + math.sin(2 * math.pi * 110 * t) * 0.28
             + math.sin(2 * math.pi * 165 * t) * 0.12)
        # 极缓的立体声偏移，避免死板的居中
        L[i] += v * amp * (0.94 + 0.06 * math.sin(2 * math.pi * t / 11.0))
        R[i] += v * amp * (0.94 - 0.06 * math.sin(2 * math.pi * t / 11.0))

    # ---- thud：每个切点一记下扫 ----
    for k, c in enumerate(CUTS):
        start = int(c * SR)
        dur = int(0.26 * SR)
        f0, f1 = (90.0, 45.0) if k != 4 else (120.0, 32.0)
        g = 0.22 if k != 4 else 0.34
        for j in range(dur):
            if start + j >= N:
                break
            tt = j / SR
            f = f0 + (f1 - f0) * (tt / 0.26)
            env = math.exp(-tt / 0.055)
            v = math.sin(2 * math.pi * f * tt) * env * g
            L[start + j] += v
            R[start + j] += v

    # ---- drop：停顿处的高频擦 + 之后的静 ----
    s = int(STOP * SR)
    for j in range(int(0.9 * SR)):
        if s + j >= N:
            break
        tt = j / SR
        env = math.exp(-tt / 0.18)
        v = noise() * env * 0.045
        L[s + j] += v * 0.8
        R[s + j] += v * 1.2

    # ---- tail：落款处的空气感 ----
    s = int(TAIL_FROM * SR)
    for j in range(N - s):
        tt = j / SR
        env = min(1.0, tt / 0.4) * math.exp(-tt / 1.4) * 0.030
        v = (math.sin(2 * math.pi * 880 * tt) * 0.5
             + math.sin(2 * math.pi * 1320 * tt) * 0.3
             + noise() * 0.2)
        L[s + j] += v * env
        R[s + j] += v * env

    # ---- 首尾淡入淡出，防咔哒 ----
    fade = int(0.05 * SR)
    for i in range(fade):
        g = i / fade
        L[i] *= g
        R[i] *= g
        L[N - 1 - i] *= g
        R[N - 1 - i] *= g

    # ---- 归一化到 -3 dBFS 峰值，最终响度交给 loudnorm ----
    peak = max(max(abs(x) for x in L), max(abs(x) for x in R)) or 1.0
    scale = 0.80 / peak
    frames = bytearray()
    for i in range(N):
        frames += struct.pack("<hh", int(L[i] * scale * 32767),
                              int(R[i] * scale * 32767))

    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(frames))
    print(f"[+] {out}  {DUR:.3f}s  {len(frames) / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
