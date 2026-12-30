#!/usr/bin/env python3
"""かいふくの いえ・フロントの回復音を合成する（オリジナル・外部素材なし）
  assets/sfx/heal.wav  約1.9秒。やわらかいベルが 3回 のぼって、最後に キラッと ひらく
  assets/sfx/heal_set.wav  ガッツボールを カウンターに置く「コト」（0.14秒）
3回の区切り（STEP 秒ごと）は js/scenes/field.js の HealScene の「・」と合わせてある（変えるときは両方）
"""
import os, wave
import numpy as np

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR, STEP, LEN = 44100, .38, 1.9
out = np.zeros(int(SR * LEN))

def bell(at, m, g, d=5.):
    i = int(at * SR); t = np.arange(len(out) - i) / SR; f = 440 * 2 ** ((m - 69) / 12)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * d) + .28 * np.sin(4 * np.pi * f * t) * np.exp(-t * d * 1.8) + .12 * np.sin(8 * np.pi * f * t) * np.exp(-t * d * 4)
    out[i:] += g * x * np.clip(t / .004, 0, 1)

ROOT = 67   # ト長調（町の曲 guts_town となじむ調）
for i, (a, b) in enumerate(((0, 4), (5, 9), (7, 11))):          # 3回：G → C → D と のぼる
    bell(i * STEP, ROOT + a, .5); bell(i * STEP + STEP / 2, ROOT + b, .42)
    bell(i * STEP, ROOT + a - 12, .28, 4)
for k, n in enumerate((12, 16, 19, 24)):                       # 最後：キラッと ひらく
    bell(3 * STEP + k * .055, ROOT + n, .42 - .05 * k, 4.2)
bell(3 * STEP, ROOT, .3, 4)

t = np.arange(len(out)) / SR
out *= np.clip((LEN - t) / .25, 0, 1)
out *= .55 / abs(out).max()
def save(path, x):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(f'{path} {len(x) / SR:.2f}s peak {abs(x).max():.2f} rms {np.sqrt((x ** 2).mean()):.3f}')
save('assets/sfx/heal.wav', out)

t = np.arange(int(SR * .14)) / SR
x = np.sin(2 * np.pi * (330 * t + 2.2 * (1 - np.exp(-60 * t)))) * np.exp(-t * 45) + .45 * np.sin(2 * np.pi * 910 * t) * np.exp(-t * 90)
x += .12 * np.random.default_rng(3).uniform(-1, 1, len(t)) * np.exp(-t * 400)
x *= np.clip(t / .001, 0, 1) * np.clip((.14 - t) / .02, 0, 1)
save('assets/sfx/heal_set.wav', x * .42 / abs(x).max())
