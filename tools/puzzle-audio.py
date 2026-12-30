#!/usr/bin/env python3
"""パズルの操作音・コンボ音を合成する（オリジナル・外部素材なし。戦闘BGM2曲と同じト長調に合わせてある）
  assets/sfx/pz_*.wav     実行: pip install numpy のあと python3 tools/puzzle-audio.py
"""
import os, wave
import numpy as np
SR = 44100
rng = np.random.default_rng(3)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def save(path, x, sr, peak):
    x = x / abs(x).max() * peak
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(f'{path} {len(x)/sr:.2f}s rms {np.sqrt((x**2).mean()):.3f}')
def T(d): return np.arange(int(SR * d)) / SR
def edge(x, r=.02, a=.0008):
    t = np.arange(len(x)) / SR; return x * np.clip(t / a, 0, 1) * np.clip((len(x) / SR - t) / r, 0, 1)
def bell(m, d, dec):      # ガラス・グロッケン風
    t = T(d); f = hz(m)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dec * q) for k, a, q in ((1, 1, 1), (2, .45, 1.6), (3.01, .22, 2.6), (5.4, .12, 5)) if f * k < 18000)
def sweep(f0, f1, k, d, dec):
    t = T(d); return np.sin(2 * np.pi * (f1 * t + (f0 - f1) / k * (1 - np.exp(-k * t)))) * np.exp(-t * dec)
def hiss(d, dec):
    x = np.diff(rng.uniform(-1, 1, int(SR * d) + 1)); return x * np.exp(-T(d) * dec)
def mix(d, *parts):
    out = np.zeros(int(SR * d))
    for at, g, x in parts:
        i = int(at * SR); x = x[:len(out) - i]; out[i:i + len(x)] += g * x
    return edge(out)

def coin(m):              # コインの「チャリーン」（2026-12-30 採用。m＝もとの高さ）
    def sq(m, d, dec):
        t = T(d); f = hz(m)
        return sum(np.sin(2 * np.pi * f * k * t) / k * np.exp(-t * dec * (1 + .12 * k)) for k in range(1, 40, 2) if f * k < 9000)
    return mix(.62, (0, .75, sq(m + 7, .07, 3)), (.065, 1, sq(m + 12, .5, 7)), (.065, .5, bell(m + 24, .5, 9)))

def sfx():
    D = 'assets/sfx/'
    # つかむ：小さな「ポッ」 / 動かす：玉が当たる「コッ」 / 消える：弾ける音（コンボの音階と重ねて鳴らす）
    save(D + 'pz_grab.wav', mix(.10, (0, 1, sweep(420, 880, 45, .1, 38))), SR, .5)
    save(D + 'pz_tick.wav', mix(.07, (0, 1, sweep(2100, 1250, 160, .07, 75)), (0, .5, sweep(700, 420, 90, .07, 60)), (0, .18, hiss(.02, 260))), SR, .5)
    save(D + 'pz_pop.wav', mix(.16, (0, 1, sweep(1500, 190, 60, .12, 26)), (0, .4, hiss(.12, 45))), SR, .6)
    # コンボの音階（コイン）：ソ（G4・G5・G6）の3つ。間の音は再生速度で作る（1つの音を大きく速めると短く詰まるので、1オクターブごとに分ける）
    for i, m in enumerate((67, 79, 91)):
        x = coin(m); r = np.sqrt((x[:int(.25 * SR)] ** 2).mean())
        save(D + f'pz_note{i + 1}.wav', x, SR, min(.9, abs(x).max() / r * .17))   # 3つの聞こえる大きさをそろえる
    # 落ちてくる：軽い着地音
    save(D + 'pz_drop.wav', mix(.16, (0, 1, sweep(260, 95, 40, .16, 24)), (0, .16, hiss(.03, 150)), (.035, .45, sweep(330, 130, 45, .1, 34))), SR, .6)
    # しめ：3コンボ以上で鳴る駆け上がり（sm）と、6コンボ以上の大きいほう（lg）
    up = [(i * .055, .55, bell(m, .7, 6)) for i, m in enumerate((79, 83, 86, 91))]
    save(D + 'pz_finish.wav', mix(1.0, *up, (.165, .3, bell(95, .8, 5))), SR, .7)
    big = [(i * .05, .5, bell(m, .8, 5)) for i, m in enumerate((74, 79, 83, 86, 91, 95))]
    chord = [(.32, .5, bell(m, 1.2, 3)) for m in (67, 74, 79, 83, 86, 91)]
    save(D + 'pz_finish2.wav', mix(1.6, *big, *chord, (.32, .9, sweep(240, 55, 24, .4, 9)), (.32, .35, hiss(.8, 7))), SR, .8)

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sfx()
