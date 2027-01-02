#!/usr/bin/env python3
"""攻撃・被弾の打撃音を合成する（オリジナル・外部素材なし）
  assets/sfx/hit_*.wav     実行: pip install numpy のあと python3 tools/hit-audio.py
  iPhone のスピーカーは低音が出ないので、200〜2000Hz にも芯を入れて「当たった感じ」が残るようにしている
"""
import os, wave
import numpy as np
SR = 44100
rng = np.random.default_rng(7)
def T(d): return np.arange(int(SR * d)) / SR
def save(name, x, peak):
    t = np.arange(len(x)) / SR; x = x * np.clip(t / .0006, 0, 1) * np.clip((len(x) / SR - t) / .03, 0, 1)
    x = x / abs(x).max() * peak
    with wave.open(f'assets/sfx/{name}.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(f'{name} {len(x)/SR:.2f}s rms(0.1s) {np.sqrt((x[:4410]**2).mean()):.3f}')
def sweep(f0, f1, k, d, dec):
    t = T(d); return np.sin(2 * np.pi * (f1 * t + (f0 - f1) / k * (1 - np.exp(-k * t)))) * np.exp(-t * dec)
def noise(d, lo, hi, dec, att=0):   # 帯域を絞ったノイズ
    n = int(SR * d); F = np.fft.rfft(rng.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR)
    F *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); x = np.fft.irfft(F, n); x /= abs(x).max(); t = T(d)
    return x * np.exp(-t * dec) * (np.clip(t / att, 0, 1) if att else 1)
def mix(d, drive, *parts):
    out = np.zeros(int(SR * d))
    for at, g, x in parts:
        i = int(at * SR); x = x[:len(out) - i]; out[i:i + len(x)] += g * x
    return np.tanh(out * drive)

def main():
    d = .2; t = T(d)   # 風切り「フッ」
    save('hit_swing', noise(d, 500, 2600, 0) * np.sin(np.pi * t / d) ** 2, .5)
    # 弱「ペシッ」→ 中「バシッ」→ 強「ドガッ」
    save('hit_1', mix(.20, 1.4, (0, .9, sweep(900, 190, 60, .2, 26)), (0, .8, noise(.12, 700, 5000, 42))), .75)
    save('hit_2', mix(.32, 1.9, (0, 1, sweep(760, 110, 42, .3, 15)), (0, 1, noise(.2, 400, 4200, 26)), (.012, .5, noise(.1, 1500, 7000, 50))), .85)
    save('hit_3', mix(.62, 2.6, (0, 1.1, sweep(820, 62, 26, .6, 7.5)), (0, 1.1, noise(.35, 250, 3600, 15)), (.03, .7, sweep(420, 90, 30, .4, 12)), (.035, .6, noise(.5, 180, 1500, 8)), (0, .5, noise(.05, 2500, 9000, 90))), .92)
    # くらう「ドスッ」：高い音を減らして重く
    save('hit_hurt', mix(.50, 2.4, (0, 1.2, sweep(480, 70, 30, .5, 9)), (0, .9, noise(.25, 200, 1700, 20)), (.05, .35, sweep(300, 130, 14, .3, 12))), .9)
    # ガード「カキン」
    t = T(.55); ring = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * q) for f, a, q in ((1480, 1, 9), (2230, .7, 12), (3370, .5, 16), (4710, .3, 24)))
    save('hit_guard', mix(.55, 1.1, (0, .6, ring), (0, .7, noise(.06, 1200, 6000, 70)), (0, .6, sweep(500, 180, 50, .15, 30))), .7)

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); main()
