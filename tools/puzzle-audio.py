#!/usr/bin/env python3
"""パズルの操作音・コンボ音・コンボボイスを合成する
  assets/sfx/pz_*.wav          効果音（オリジナル・外部素材なし。戦闘BGM2曲と同じト長調に合わせてある）
  assets/sfx/combo/NN.wav      「2コンボ！」〜「20コンボ！」の声
    声は HTS Voice "Mei"（(c) 2009-2013 Nagoya Institute of Technology, CC BY 3.0）。表記は assets/sfx/combo/LICENSE.txt
準備: pip install numpy pyopenjtalk-plus     実行: python3 tools/puzzle-audio.py [声の種類 girl|hero] [声の出力先]
"""
import os, sys, wave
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

def sfx():
    D = 'assets/sfx/'
    # つかむ：小さな「ポッ」 / 動かす：玉が当たる「コッ」 / 消える：弾ける音＋鐘（コンボごとに再生速度で音程を上げる。元の音は G5）
    save(D + 'pz_grab.wav', mix(.10, (0, 1, sweep(420, 880, 45, .1, 38))), SR, .5)
    save(D + 'pz_tick.wav', mix(.07, (0, 1, sweep(2100, 1250, 160, .07, 75)), (0, .5, sweep(700, 420, 90, .07, 60)), (0, .18, hiss(.02, 260))), SR, .5)
    save(D + 'pz_match.wav', mix(.62, (0, .9, sweep(1500, 190, 60, .12, 26)), (0, .35, hiss(.12, 45)), (.012, .9, bell(79, .6, 7)), (.012, .4, bell(83, .6, 9)), (.055, .45, bell(91, .5, 11))), SR, .8)
    # 落ちてくる：軽い着地音
    save(D + 'pz_drop.wav', mix(.16, (0, 1, sweep(260, 95, 40, .16, 24)), (0, .16, hiss(.03, 150)), (.035, .45, sweep(330, 130, 45, .1, 34))), SR, .6)
    # しめ：3コンボ以上で鳴る駆け上がり（sm）と、6コンボ以上の大きいほう（lg）
    up = [(i * .055, .55, bell(m, .7, 6)) for i, m in enumerate((79, 83, 86, 91))]
    save(D + 'pz_finish.wav', mix(1.0, *up, (.165, .3, bell(95, .8, 5))), SR, .7)
    big = [(i * .05, .5, bell(m, .8, 5)) for i, m in enumerate((74, 79, 83, 86, 91, 95))]
    chord = [(.32, .5, bell(m, 1.2, 3)) for m in (67, 74, 79, 83, 86, 91)]
    save(D + 'pz_finish2.wav', mix(1.6, *big, *chord, (.32, .9, sweep(240, 55, 24, .4, 9)), (.32, .35, hiss(.8, 7))), SR, .8)

def voice(kind, out):
    import pyopenjtalk
    from pyopenjtalk import HTSEngine
    os.makedirs(out, exist_ok=True)
    e = HTSEngine(pyopenjtalk.DEFAULT_HTS_VOICE if isinstance(pyopenjtalk.DEFAULT_HTS_VOICE, bytes) else str(pyopenjtalk.DEFAULT_HTS_VOICE).encode())
    sr = e.get_sampling_frequency()
    for n in range(2, 21):
        # 数が大きいほど少しずつ高く・勢いよく
        low = {'girl': 1.0, 'hero': .76}[kind]      # hero：遅回しで低く太い声にする（そのぶん速くしゃべらせる）
        half = {'girl': 3.0, 'hero': 0}[kind] + min(n, 10) * .35
        e.set_speed((1.32 if n <= 10 else 1.5) / low); e.add_half_tone(half)
        x = np.asarray(e.synthesize(pyopenjtalk.make_label(pyopenjtalk.run_frontend(f'{n}コンボ！'))), float)
        e.add_half_tone(0)
        on = np.where(abs(x) > abs(x).max() * .02)[0]; x = x[max(0, on[0] - int(.004 * sr)):on[-1] + int(.03 * sr)]   # 前後の無音を切る（すぐ鳴るように）
        x = x / abs(x).max(); x = np.tanh(x * 2.2)      # 小さいスピーカーでも聞き取れるよう音圧を上げる
        k = 24000; m = int(len(x) * k / sr / low)             # 24kHz に落として軽くする
        X = np.fft.rfft(x); y = np.fft.irfft(X[:m // 2 + 1], m)
        f = int(.02 * k); y[-f:] *= np.linspace(1, 0, f)
        save(f'{out}/{n:02d}.wav', y, k, .85)

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    a = sys.argv[1:]
    if not a: sfx()
    voice(a[0] if a else 'girl', a[1] if len(a) > 1 else 'assets/sfx/combo')
