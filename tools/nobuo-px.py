#!/usr/bin/env python3
"""ノブオ（S1・黒いサンバイザー）を NPC アトラスに足す：assets/src/nobuo_px.png（14×18 が12コマ＝下・上・左・右×立ち・歩き1・歩き2）
   → assets/npc.png + npc.json に nobuo_down0 … nobuo_right2 を追記する。ほかの人物の絵と位置は変えない。
   npc-px.py などで npc.png を作り直したあとは、これをもう一度実行する。何度実行しても増えない"""
import json, os
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W, H = 14, 18
NAMES = [f'nobuo_{d}{s}' for d in ('down', 'up', 'left', 'right') for s in range(3)]
src = Image.open('assets/src/nobuo_px.png').convert('RGBA'); assert src.size == (W * 12, H)
sheet = Image.open('assets/npc.png').convert('RGBA'); meta = json.load(open('assets/npc.json'))
if NAMES[0] in meta: x0, y0 = meta[NAMES[0]][:2]   # 追記済みなら同じ場所を描き替える
else:
    x0, y0 = 0, max(v[1] + v[3] for v in meta.values())
    big = Image.new('RGBA', (max(sheet.width, W * 12), max(sheet.height, y0 + H)), (0, 0, 0, 0)); big.paste(sheet, (0, 0)); sheet = big
sheet.paste(src, (x0, y0))
for i, n in enumerate(NAMES): meta[n] = [x0 + i * W, y0, W, H]
sheet.save('assets/npc.png'); json.dump(meta, open('assets/npc.json', 'w'))
print('nobuo ->', (x0, y0), 'sheet', sheet.size, 'sprites', len(meta))
