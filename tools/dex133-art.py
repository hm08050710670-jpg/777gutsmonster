#!/usr/bin/env python3
"""図鑑133体の原本（正面＋後ろ姿の横並びPNG）を等倍ドット絵にして assets/monsters_px.png / .json に取り込む。
  python3 tools/dex133-art.py <素材ZIPを展開したフォルダ> [--only 番号,番号]
  - 001〜024 は取り込み済みの絵を使うので対象外（図鑑の絵に差し替えると決まった REDO だけ取り込む）
  - 透過原本（source_pngs）があればそれを、無ければ図鑑の掲載画像（catalog_assets）を使う
  - 原本のドットは幅が少しずつ揺れているので、境界に沿わせた格子で読み、1マス＝1ドットの正方形にそろえる
"""
import json, os, re, sys, glob
import numpy as np
from PIL import Image
from scipy import ndimage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = sys.argv[1]; ONLY = next((set(a.split(',')) for p, a in zip(sys.argv, sys.argv[1:]) if p == '--only'), None)
CELL, COLS, KEEP = 80, 8, 24
REDO = {'004', '005'}   # ヒノシシ・シシバーンは図鑑の絵に差し替え（2027-01-02 ユーザー決定）
# 図鑑の名前 → ゲームの内部ID。同名が2件あるものは、進化系列と属性が合うほうを指定
SAME = {'ドングリス': 'donglisu', 'アカギ': 'akagi'}
ids = {}
for i, n in re.findall(r"id: '(\w+)',\s*name:\s*'([^']+)'", open('js/dex.js', encoding='utf-8').read()): ids.setdefault(n, i)
ids.update(SAME)

def mask(im):
    a = np.array(im.convert('RGBA')); A = a[..., 3]
    if A.min() < 128: fg = A >= 128
    else:                                   # 白背景：外側からつながる白だけを抜く
        w = a[..., :3].min(2) > 232; lab, _ = ndimage.label(w)
        edge = set(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}; fg = ~np.isin(lab, list(edge))
    lab, n = ndimage.label(fg, np.ones((3, 3))); s = ndimage.sum(fg, lab, range(1, n + 1))
    return a, np.isin(lab, [i + 1 for i, v in enumerate(s) if v >= fg.size * 6e-5])

def split(fg):
    c = np.where(fg.any(0))[0]; W = fg.shape[1]; g = np.diff(c)
    return max((d, c[i] + d // 2) for i, d in enumerate(g) if W * .3 < c[i] < W * .7)[1]

def energy(rgb, ax):                        # 列（行）ごとの境界の強さ。弱いムラは数えない
    d = np.abs(np.diff(rgb.astype(float), axis=ax)).sum(2); d[d < 60] = 0
    return np.minimum(d, 240).sum(1 - ax)

PITCH_MIN = {'058': 13.5, '078': 15}        # 実測のドット幅より細かく読んでしまう個体の下限（px）
def pitch(parts, lo=0):
    H = max(p.shape[0] for p in parts); tot = 0
    for p in parts:
        for ax in (0, 1):
            e = ndimage.gaussian_filter1d(energy(p, ax), H / 700); e = e - e.mean(); f = np.abs(np.fft.rfft(e, 16384)) ; tot = tot + f / f.max()
    per = 16384 / np.maximum(np.arange(len(tot)), 1e-9); ok = (per > max(H / 76, lo)) & (per < H / 30)
    return per[ok][np.argmax(tot[ok])]

def lines(e, p):                            # 間隔がほぼ p で、境界の強い所を通る格子線（動的計画法）
    n = len(e) + 1; v = np.zeros(n + 1); v[1:n] = e; v = ndimage.gaussian_filter1d(v, p * .06); v /= np.sort(v)[-max(4, int(n / p)):].mean() + 1e-9
    lo, hi = max(2, int(p * .7)), int(np.ceil(p * 1.35)); S = np.full(n, -1e9); B = np.full(n, -1); S[:int(p * .6) + 1] = v[:int(p * .6) + 1]
    for i in range(lo, n):
        for k in range(lo, hi + 1):
            if i - k >= 0:
                s = S[i - k] + v[i] - 2.2 * ((k - p) / p) ** 2 * 2
                if s > S[i]: S[i], B[i] = s, i - k
    i = n - 1 - int(p * .6) + int(np.argmax(S[n - 1 - int(p * .6):])); L = [i]
    while B[i] >= 0: i = B[i]; L.append(i)
    return L[::-1]

def native(rgb, fg, p):
    X, Y = lines(energy(rgb, 1), p), lines(energy(rgb, 0), p); o = np.zeros((len(Y) - 1, len(X) - 1, 4), np.uint8)
    for j in range(len(Y) - 1):
        for i in range(len(X) - 1):
            x0, x1, y0, y1 = X[i], X[i + 1], Y[j], Y[j + 1]; mx, my = (x1 - x0) // 5, (y1 - y0) // 5
            b = rgb[y0 + my:y1 - my, x0 + mx:x1 - mx].reshape(-1, 3); f = fg[y0 + my:y1 - my, x0 + mx:x1 - mx].ravel()
            if not len(f) or f.mean() < .5: continue
            b = b[f]; q = (b // 40).astype(int); k = q[:, 0] * 49 + q[:, 1] * 7 + q[:, 2]; m = np.bincount(k).argmax()   # マスの中で一番多い色
            o[j, i] = [*np.median(b[k == m], 0), 255]
    im = Image.fromarray(o); return im.crop(im.getbbox())

def convert(path, lo=0):
    a, fg = mask(Image.open(path)); sp = split(fg); parts = []
    for s in (slice(0, sp), slice(sp, None)):
        f = fg[:, s]; r, c = np.where(f.any(1))[0], np.where(f.any(0))[0]; z = np.s_[r[0]:r[-1] + 1, c[0]:c[-1] + 1]
        rgb = a[:, s][z][..., :3].copy(); rgb[~f[z]] = 255; parts.append((rgb, f[z]))
    p = pitch([x[0] for x in parts], lo); return [native(*x, p) for x in parts], p

def main():
    px = json.load(open('assets/monsters_px.json')); at = Image.open('assets/monsters_px.png').convert('RGBA')
    for c in sorted(glob.glob(f'{SRC}/catalog_assets/*.png')):
        no, name = os.path.basename(c)[:-4].split('_', 1)
        if (int(no) <= KEEP and no not in REDO) or (ONLY and no not in ONLY): continue
        i = ids[name]; s = f'{SRC}/source_pngs/{no}_{name}.png'; (f, b), p = convert(s if os.path.exists(s) else c, PITCH_MIN.get(no, 0))
        if i not in px:
            n = len(px) * 2; px[i] = {k: [(n + d) % COLS * CELL, (n + d) // COLS * CELL, 0, 0] for d, k in enumerate('fb')}
            h = ((n + 1) // COLS + 1) * CELL
            if h > at.height: t = Image.new('RGBA', (at.width, h)); t.paste(at, (0, 0)); at = t
        for k, q in (('f', f), ('b', b)):
            if max(q.size) > CELL: raise SystemExit(f'{no}{name} {q.size} が {CELL} を超えた')
            x, y = px[i][k][:2]; at.paste((0, 0, 0, 0), (x, y, x + CELL, y + CELL)); at.paste(q, (x, y)); px[i][k] = [x, y, *q.size]
        print(no, name, i, f'1ドット={p:.1f}px', f.size, b.size)
    at.save('assets/monsters_px.png', optimize=True); json.dump(px, open('assets/monsters_px.json', 'w'))
if __name__ == '__main__': main()
