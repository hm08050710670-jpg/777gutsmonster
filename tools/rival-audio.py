#!/usr/bin/env python3
"""ノブオ（ライバル）用の音を合成する（オリジナル・外部素材なし）
  assets/bgm/rival_meet.wav       登場曲。126BPM・8小節（約15.2秒）ループ
  assets/sfx/rival_encounter.wav  戦闘直前のジングル。168BPM（rival_battle.mp3 と同じテンポ・ホ短調系）
拍の位置は js/scenes/battle.js の ENC_PRESET.rival と合わせてある（変えるときは両方）
"""
import wave
import numpy as np

rng = np.random.default_rng(7)
def hz(m): return 440 * 2 ** ((m - 69) / 12)

def tone(sr, m, dur, kind='sq', duty=.25, vib=0, bend=0):
    n = int(sr * dur); t = np.arange(n) / sr
    f = hz(m) * 2 ** (bend * np.exp(-t * 30) / 12) * (1 + vib * np.sin(2 * np.pi * 5.5 * t) * np.clip(t * 5 - .6, 0, 1))
    ph = np.cumsum(f) / sr; x = np.zeros(n)
    for k in range(1, 26):                       # 倍音を足して作る（折り返しノイズを出さない）
        if hz(m) * k > min(7000, sr * .45): break
        a = {'sq': 2 / (k * np.pi) * np.sin(np.pi * k * duty), 'saw': .6 / k,
             'tri': (.8 / k ** 2 if k % 2 else 0)}[kind]
        x += a * np.cos(2 * np.pi * k * ph)
    return x
def env(x, sr, a=.004, d=6., r=.03):
    n = len(x); t = np.arange(n) / sr
    return x * np.clip(t / a, 0, 1) * np.exp(-t * d) * np.clip((n / sr - t) / r, 0, 1)
def noise(sr, dur, d, hp=True):
    x = rng.uniform(-1, 1, int(sr * dur))
    if hp: x = np.diff(x, prepend=0) * .6
    return env(x, sr, .001, d)
def kick(sr, dur=.22, top=150):
    t = np.arange(int(sr * dur)) / sr
    return np.sin(2 * np.pi * (48 * t + (top - 48) / 28 * (1 - np.exp(-28 * t)))) * np.exp(-t * 14) * np.clip((dur - t) / .03, 0, 1)
def snare(sr): return .6 * noise(sr, .16, 22, False) + .5 * env(tone(sr, 55, .16, 'tri'), sr, .001, 25)

def save(path, x, sr, rms):
    x = x - x.mean(); x = x * rms / np.sqrt((x ** 2).mean())
    x = np.where(abs(x) > .5, np.sign(x) * (.5 + .35 * np.tanh((abs(x) - .5) / .35)), x)   # 山だけ丸める
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(path, f'{len(x)/sr:.2f}s peak {abs(x).max():.2f} rms {np.sqrt((x**2).mean()):.3f}')

def meet():
    sr, B = 22050, 60 / 126; N = round(32 * B * sr); out = np.zeros(N)
    def put(beat, x, g):                         # 末尾は先頭へ回り込ませる（継ぎ目なしループ）
        i = int(beat * B * sr); np.add.at(out, (i + np.arange(len(x))) % N, x * g)
    roots = [40, 40, 36, 38, 40, 40, 45, 35]     # E E C D E E A B
    for b, r in enumerate(roots):
        for at, o, ln in [(0, 0, .45), (.75, 0, .2), (1.5, 12, .3), (2, 0, .45), (2.75, 7, .2), (3.25, 12, .2), (3.5, 7, .4)]:
            put(b * 4 + at, env(tone(sr, r + o, ln * B, 'saw'), sr, .003, 5), .42)
        third = 3 if b in (0, 1, 4, 5, 6) else 4
        for at in (.5, 1.5, 2.5, 3.5):           # 裏拍のコード
            for o in (12, 12 + third, 19): put(b * 4 + at, env(tone(sr, r + o + (12 if r < 38 else 0), .2 * B, 'sq', .5), sr, .003, 12), .10)
        for q in (0, 2, 2.75): put(b * 4 + q, kick(sr), .75)
        for q in (1, 3): put(b * 4 + q, snare(sr), .42)
        for q in range(8): put(b * 4 + q / 2, noise(sr, .05, 70), .16 if q % 2 else .09)
    for q in (30.5, 31, 31.25, 31.5, 31.75): put(q, snare(sr), .35)
    mel = [(0, 71, .5), (.5, 74, .25), (.75, 76, 1.0), (2, 74, .5), (2.5, 71, .5), (3, 69, .5), (3.5, 71, .5),
           (4.5, 67, .5), (5, 69, .5), (5.5, 71, .5), (6, 64, 1.5),
           (8, 72, .5), (8.5, 76, .25), (8.75, 79, 1.0), (10, 76, .5), (10.5, 72, .5), (11, 71, .5), (11.5, 72, .5),
           (12, 74, .75), (12.75, 72, .25), (13, 71, .5), (13.5, 69, .5), (14, 74, 1.5),
           (16, 71, .5), (16.5, 74, .25), (16.75, 76, 1.0), (18, 79, .5), (18.5, 76, .5), (19, 74, .5), (19.5, 76, .5),
           (20.5, 71, .5), (21, 74, .5), (21.5, 76, .5), (22, 83, 1.5),
           (24, 81, .75), (24.75, 79, .25), (25, 76, .5), (25.5, 72, .5), (26, 76, 1.0), (27, 69, .75),
           (28, 71, .5), (28.5, 75, .5), (29, 78, .5), (29.5, 81, .5), (30, 83, 1.5)]
    for at, m, ln in mel:
        x = env(tone(sr, m, ln * B * .95, 'sq', .25, .006, -1.), sr, .006, 1.8)
        put(at, x, .34); put(at + .75, x, .07)
    save('assets/bgm/rival_meet.wav', out, sr, .115)

def jingle():
    sr, B = 44100, 60 / 168; N = int(3.3 * sr); out = np.zeros(N)
    def put(beat, x, g):
        i = int(beat * B * sr); x = x[:N - i]; out[i:i + len(x)] += x * g
    def chord(beat, ms, dur, g, d=4):
        for m in ms: put(beat, env(tone(sr, m, dur, 'saw', bend=-.6), sr, .004, d), g); put(beat, env(tone(sr, m + .08, dur, 'sq', .3), sr, .004, d), g * .6)
    for q, r in ((0, 40), (1, 40), (2, 43), (2.5, 45)):              # 予兆の4打
        put(q, kick(sr, .28, 190), .9); chord(q, (r, r + 7, r + 12), .22, .22, 9); put(q, snare(sr), .3)
    put(3, kick(sr, .35, 220), 1.1); put(3, noise(sr, 1.0, 5), .5); chord(3, (40, 47, 52, 59, 64), .75, .22, 3)   # 強い音
    for i, m in enumerate((64, 67, 71, 74, 76, 79, 83, 86)):         # 駆け上がり
        put(4 + i * .25, env(tone(sr, m, .11, 'sq', .25), sr, .003, 6), .34); put(4 + i * .25, env(tone(sr, m - 12, .11, 'saw'), sr, .003, 6), .2)
        put(4 + i * .25, snare(sr), .10 + .035 * i)
    put(6, kick(sr, .35, 240), 1.1); put(6, noise(sr, 1.0, 4), .65); chord(6, (45, 52, 57, 64, 69, 76), .34, .2, 3)   # 激突
    put(7, kick(sr, .3, 200), .9); chord(7, (47, 54, 59, 63, 71), .33, .22, 3); put(7.5, snare(sr), .4); put(7.75, snare(sr), .45)
    put(8, kick(sr, .4, 240), 1.2); put(8, noise(sr, .6, 7), .55); chord(8, (40, 47, 52, 59, 64, 71), .44, .22, 4)   # 着地
    save('assets/sfx/rival_encounter.wav', out, sr, .135)

meet(); jingle()
