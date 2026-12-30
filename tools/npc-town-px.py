#!/usr/bin/env python3
"""登場人物（街の人11人・コースの2人・名前のある6人）を主人公と同じドットの基準で描く → assets/npc.png + npc.json の該当コマだけ差し替え
   基準：1コマ 14×18 ドット、輪郭は主人公と同じ1色、ベタ塗り（にじみなし・10色前後）、歩きは主人公の体の動きをそのまま使う
   頭（上から11行）は下の文字絵、体（下7行）は assets/hero.png の体を服の色に塗り替える。右向きの頭は左向きの反転
   npc-px.py で npc.png を作り直したときは、続けてこれを実行する（何度実行しても同じ結果）
   使い方: python3 tools/npc-town-px.py
"""
import os, json
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W, H, HEAD = 14, 18, 11
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
OUT, SHIRT, SHADE, SKIN, PANTS, SHOE = map(hx, ('29202a', 'ddd0b2', 'b09a7b', 'f3be83', '2c3036', 'f8f6ee'))   # 主人公の色

# 顔の下半分（主人公と同じ目の位置）
FACE = """
.AFFFAFFAFFFA.
..AFFAFFAFFA..
...AFFFFFFA...
"""
SIDE = """
...AFAFFFHHHA.
..AFFAFFHHHHA.
...AFFFFHHAA..
....AFFFHA....
"""
NAPE = """
.AHHHHHHHHHHA.
..AHHHHHHHHA..
...ADDDDDDA...
"""
HEADS = {}
# 麦わら帽子・短い髪
HEADS['straw'] = dict(down="""
....AAAAAA....
..AAYYYYYYAA..
.AYLLYYYYYYYA.
.AYLYYYYYYYYA.
AABBBBBBBBBBAA
AYYYYYYYYYYYYA
.AHHHHHHHHHHA.
.AHFHHFFHHFHA.
""" + FACE, up="""
....AAAAAA....
..AAYYYYYYAA..
.AYLLYYYYYYYA.
.AYLYYYYYYYYA.
AABBBBBBBBBBAA
AYYYYYYYYYYYYA
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
""" + NAPE, left="""
.....AAAAA....
....AYYYYYAA..
...AYLLYYYYYA.
...AYLYYYYYYA.
.AABBBBBBBBBAA
AYYYYYYYYYYYYA
.AAFFFFHHHHHA.
""" + SIDE)
# つば広の帽子・長い髪
HEADS['sunhat'] = dict(long=True, down="""
....AAAAAA....
..AAYYYYYYAA..
.AYLLYYYYYYYA.
.ABBBBBBBBBBA.
AABBBBBBBBBBAA
AYYYYYYYYYYYYA
.AHHHFFFFHHHA.
.AGHFFFFFFHGA.
.AGHFAFFAFHGA.
.AGHFAFFAFHGA.
.AHHFFFFFFHHA.
""", up="""
....AAAAAA....
..AAYYYYYYAA..
.AYLLYYYYYYYA.
.ABBBBBBBBBBA.
AABBBBBBBBBBAA
AYYYYYYYYYYYYA
.AHHHHHHHHHHA.
.AHHGHHHHGHHA.
.AHHGHHHHGHHA.
.AHHGHHHHGHHA.
.AHHHHHHHHHHA.
""", left="""
.....AAAAA....
....AYYYYYAA..
...AYLLYYYYYA.
...ABBBBBBBBA.
.AABBBBBBBBBAA
AYYYYYYYYYYYYA
.AAFFFFHHHHHA.
...AFAFFHHGHA.
..AFFAFFHHGHA.
...AFFFFHHGHHA
....AFFFHHGHHA
""")
# 長い髪
HEADS['long'] = dict(long=True, down="""
....AAAAAA....
..AAHHHHHHAA..
.AHHGGHHHHHHA.
.AHGHHGGHGHHA.
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
AHHHHFHHHHHHHA
AHHHFFFHFFHHHA
.AGHFAFFAFHGA.
.AGHFAFFAFHGA.
.AGHFFFFFFHGA.
""", up="""
....AAAAAA....
..AAHHHHHHAA..
.AHGHGGHHGHHA.
.AHGHHHHHGHHA.
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
AHHHHHHHHHHHHA
AHHHGHHHGHHHHA
.AHHGHHHGHHHA.
.AHHGHHHGHHHA.
.AHHHHHHGHHHA.
""", left="""
.....AAAAA....
...AAHHHHHAA..
..AHHGGHGHHHA.
..AHHGHHGHHHA.
..AHHHHHHHHHA.
..AHHHHHHHHHHA
..AAFFFHHHHHHA
...AFAFFFHGHA.
..AFFAFFHHGHA.
...AFFFFHHGHHA
....AFFFHHGHHA
""")
# おかっぱ
HEADS['bob'] = dict(down="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHHHHHA.
.AHGHHHHHHGHA.
.AHHGHHHHGHHA.
.AHHGHHGHGHHA.
AHHHHHHHHHHHHA
AHGFFFFFFFFGHA
.AHFFAFFAFFHA.
..AFFAFFAFFA..
...AFFFFFFA...
""", up="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHHHHHA.
.AHGHHHHHHGHA.
.AHHGHHHHGHHA.
.AHHHHHHHHHHA.
AHHHHGHHGHHHHA
AHGHHGHHGHHGHA
.AHHHHHHHHHHA.
..AAHHHHHHAA..
...AAFFFFAA...
""", left="""
.....AAAAA....
...AAHHHHHAA..
..AHHHHHHHHHA.
..AHGHHHGHHHA.
..AHHGHHHGHHHA
..AHHHHHHHGHHA
..AAFFFHHHHGHA
...AFAFFHHHGHA
..AFFAFFHGHHHA
...AFFFFHHHAA.
....AFFFAAA...
""")
# 肩までのまっすぐな髪
HEADS['straight'] = dict(down="""
....AAAAAA....
..AAHHHHHHAA..
.AHHGHHHHHHHA.
.AHGGHHHHHHHA.
.AHHHHHHGHHHA.
.AHHHHGHGHHHA.
AHGHHHGHHHHGHA
AHGFFFFFFFFGHA
.AHFFAFFAFFHA.
.AHFFAFFAFFHA.
..AAFFFFFFAA..
""", up="""
....AAAAAA....
..AAHHHHHHAA..
.AHHGHHHHHHHA.
.AHGGGHHHHHHA.
.AHHGHHHHGHHA.
.AHHHHHHHGHHA.
AHHHHHHHHHHHHA
AHGHHGHGHHHGHA
.AGHHGHGHHHGA.
.AHHHHHHHHHHA.
..AAHHHHHHAA..
""", left="""
.....AAAAA....
...AAHHHHHAA..
..AHHHGHHHHHA.
..AHHGGHHHHHA.
..AHHHHHHHGHHA
..AHHHHHHHGHHA
..AAFFFHHHHHHA
...AFAFFHHGHHA
..AFFAFFHHGHHA
...AFFFFHHHHA.
....AFFFHAAA..
""")
# くせのある短髪（うしろにつむじ）
HEADS['messy'] = dict(down="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
.AHHHHDHHHHHA.
.AHHDHHHHDHHA.
AHHDFHHFHFDHHA
AFHFFFFFFFFHFA
""" + FACE, up="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
.AHHHHDDHHHHA.
.AHHHHDDHHHHA.
AHHHHHHHHHHHHA
AHDHHHHHHHHDHA
.AHDHHHHHHDHA.
..AHHHHHHHHA..
...ADDDDDDA...
""", left="""
.....AAAAA....
...AAHHHHHAA..
..AHHHHHHHHHA.
..AHHHDHHHHHA.
..AHDHHHHDHHHA
..AHFHDHHDHHHA
...AFFFHDHHHHA
""" + SIDE)
# とがった前髪の短髪
HEADS['spiky'] = dict(down="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
AHHHHHHHHHHHHA
AHHFHHFHHFHHHA
AAFFFFFFFFFFAA
""" + FACE, up="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
AHHHHHHHHHHHHA
AHHHHHHHHHHHHA
AAHHHHHHHHHHAA
.AFHHHHHHHHFA.
..AFHHHHHHFA..
...AFHHHHFA...
""", left="""
.....AAAAA....
...AAHHHHHAA..
..AHHHHHHHHHA.
..AHHHHHHHHHA.
..AHHHHHHHHHHA
..AHHHHHHHHHHA
..AFHFHHFHHHHA
""" + SIDE)
# 七三・メガネ
HEADS['glasses'] = dict(down="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHDHHHA.
.AHHHHDDFHHHA.
.AHHDDFFFFHHA.
AHHFFFFFFFFHHA
AHFFFFFFFFFFHA
AFFGGGGGGGGFFA
.AFGFAFFAFGFA.
..AGFAFFAFGA..
...AFFFFFFA...
""", up="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHDHHHHHHA.
.AHHHDDDDHHHA.
.AHHHHHHHHHHA.
AHHHHHHHHHHHHA
AHHHHHHHHHHHHA
AFHDDDDDDDDHFA
.AFHHHHHHHHFA.
..AFHHHHHHFA..
...AFFFFFFA...
""", left="""
.....AAAAA....
...AAHHHHHAA..
..AHHHHHHHHHA.
..AHFFHDDHHHA.
..AFFFFHHHHHA.
..AFFFFFHHHHHA
..AGGGGGHHHHHA
..AGFAFFHHHHA.
..AFFAFFHHHHA.
...AFFFFHHAA..
....AFFFHA....
""")
# 横に流した短髪
HEADS['swept'] = dict(down="""
....AAAAAA....
..AAHHHHHHAA..
.AHHGGHHHHHHA.
.AHGHHHHHHHHA.
.AHHHHHFFHHHA.
.AHHHFFFFFHHA.
AHHHFFFFFFFHHA
AFHFFFFFFFFHFA
""" + FACE, up="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHGGGHHA.
.AHHHHHHHGHHA.
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
AHHHHHHHHHHHHA
AFHHHHHHHHHHFA
""" + NAPE, left="""
.....AAAAA....
...AAHHHHHAA..
..AHHHHHHHHHA.
..AHGGGGGHHHA.
..AHHHHHHHHHA.
..AAFFHHHHHHHA
...AFFFFHHHHHA
""" + SIDE)
# 白髪のおじいさん（ひげ）
HEADS['grandpa'] = dict(down="""
....AAAAAA....
..AAFFFFFFAA..
.AGGFFFFFFGGA.
.AGHFFFFFFHGA.
.AHHFFFFFFHHA.
.AHFFFFFFFFHA.
AHHFFFFFFFFHHA
AHFFFFFFFFFFHA
.AFFFAFFAFFFA.
..AFFAFFAFFA..
...AFHHHHFA...
""", up="""
....AAAAAA....
..AAFFFFFFAA..
.AGGFFFFFFGGA.
.AGHHFFFFHHGA.
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
AHHHHHHHHHHHHA
AHHHHHHHHHHHHA
.AHHHHHHHHHHA.
..AHHHHHHHHA..
...AFFFFFFA...
""", left="""
.....AAAAA....
...AAFFFFGAA..
..AFFFFHGGGGA.
..AFFFFHHHGGA.
..AFFFFFHHHGA.
..AFFFFFHHHHHA
...AFFFFHHHHHA
...AFAFFFHHHA.
..AFFAFFFHHHA.
...AHHFFFHAA..
....AFFFFA....
""")

# ホリ：丸いマッシュ
HEADS['hori'] = dict(down="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHHHHHA.
.AHGGHHHHGHHA.
AHGHHHHHHGHGHA
AHHHHGHHGHHHHA
AHHHHHHHHHHHHA
AFHFFFFFFFFHFA
""" + FACE, up="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHHHHHA.
.AHGHHHHHHGHA.
AHHHHGGGGHHHHA
AHHHHHHHHHHHHA
AHHHHHHHHHHHHA
AFHHHHHHHHHHFA
""" + NAPE, left="""
.....AAAAA....
...AAHHHHHAA..
..AHHHHHHHGHA.
..AGHHHHHGHHA.
..AGHHHHHHHHHA
..AHHHHHHHHHHA
..AHFFFHFHHHHA
""" + SIDE)
# クガ：まん中分けのくせ毛・ひげ（B）
HEADS['kuga'] = dict(down="""
...AAA..AAA...
..AHHHAAHHHA..
.AHGHHHHHHGHA.
.AHHGHHHHGHHA.
AHGHHHFFHHHGHA
AHHHHFFFFHHHHA
AHHHFFFFFFHHHA
AFHFFFFFFFFHFA
.AFFFAFFAFFFA.
..AFFAFFAFFA..
...AFBBBBFA...
""", up="""
...AAA..AAA...
..AHHHAAHHHA..
.AHGGHHHHGGHA.
.AHHGHHHHGHHA.
AHHHHHHHHHHHHA
AHHGGHHHHHHHHA
AHHHHHHHHHHHHA
AHHHHHHHHHHHHA
""" + NAPE, left="""
....AAA.AAA...
...AHHHAHHHA..
..AHGHHHHGGHA.
..AHHHHHHGGHA.
..AHFFHHHHHHHA
..AFFFFHHHHHHA
...AFFFFHHHHHA
...AFAFFFHHHA.
..AFFAFFFHHHA.
...ABFFFHHAA..
....ABBFHA....
""")
# ブンタ：片側に流した髪
HEADS['bunta'] = dict(down="""
....AAAAAA....
..AAHHHHHHAA..
.AHHGGHHHHHHA.
.AHGGHHHHHHHA.
.AHGHHFFFHHHA.
AHHHHFFFFFHHHA
AHHHFFFFFFFHHA
AFHHFFFFFFFHFA
.AFHFAFFAFFFA.
..AFFAFFAFFA..
...AFFFFFFA...
""", up="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHGGHHA.
.AHHHHHHHGGHA.
.AHHHHHHHHGHA.
AHHHHHAAHHHHHA
AHHHHHHHHHHHHA
AHHGGGGGGGGHHA
""" + NAPE, left="""
.....AAAAA....
...AAHHHHHAA..
..AHGGGHHHHHA.
..AGGHHHHHHHA.
..AHHHHHHHHHHA
..AFFFHHHHHHHA
...AFFFHFHHHHA
""" + SIDE)
# シンジ：前髪を上げたまん中分け
HEADS['shinji'] = dict(down="""
...AAA..AAA...
..AGHHAAHHGA..
.AGGHHHHHHGGA.
.AGHHHHHHHHGA.
AHHHHFFFFHHHHA
AHHHFFFFFFHHHA
AHHFFFFFFFFHHA
AFHFFFFFFFFHFA
""" + FACE, up="""
...AAA..AAA...
..AGHHAAHHGA..
.AGGHHHHHHGGA.
.AHGHHHHHHGHA.
AHHHHHHHHHHHHA
AHHHHHAAHHHHHA
AHHHHHHHHHHHHA
AHHHHHHHHHHHHA
""" + NAPE, left="""
....AAA.AAA...
...AHHGAGHHA..
..AHHGHHGHHHA.
..AFHHHHHHHHA.
..AFFHHHHHHHHA
..AFFFHHHHHHHA
...AFFFHHHHHHA
""" + SIDE)
# オクムラ博士：黒髪・黒ぶちに白いレンズ（W）のメガネ。目はレンズに隠れる
HEADS['prof'] = dict(down="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
.AHFHHFFHHFHA.
AHFFFFFFFFFFHA
AFFGGGFFGGGFFA
.AGWWWGGWWWGA.
..AWWWFFWWWA..
...AGGFFGGA...
""", up="""
....AAAAAA....
..AAHHHHHHAA..
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
.AHHHHHHHHHHA.
AHHHHHHHHHHHHA
AFHHHHHHHHHHFA
.AFHHHHHHHHFA.
..AFFHHHHFFA..
...AFFFFFFA...
""", left="""
.....AAAAA....
...AAHHHHHAA..
..AHHHHHHHHHA.
..AHHHHHHHHHA.
..AHHHHHHHHHA.
..AHFHFHHHHHHA
..AGGGGFHHHHHA
..AWWWGGDDDDA.
..AWWWGFDDDDA.
...AGGFFDDAA..
....AFFFDA....
""")

# 人ごとの色（F肌 H髪 G髪の明るい所／メガネ D髪の影 W光るレンズ Bひげ Y帽子 L帽子の明るい所 B帽子の帯）
#   shirt=服, shade=服の影, neck=えり元, pants=ズボン, shoe=くつ, tie=ネクタイ, bare=そでなし, leg='skirt'(スカート)／'shorts'(半ズボン)
P = {
 'v22': dict(head='bob', F='ffc68c', H='37373c', G='5a5a5f', shirt='557d9b', shade='41637f', neck='ffc68c', pants='557d9b', shoe='fff0a5', bare=True, leg='skirt'),
 'v23': dict(head='straw', F='f3be91', H='734637', D='5a352c', Y='ebb95f', L='f8d58a', B='5f2d23', shirt='c3d2a0', shade='9bac7a', neck='b9a582', pants='28324f', shoe='f8f6ee'),
 'v21': dict(head='straight', F='ffbe82', H='373741', G='5f5f6e', shirt='d74b41', shade='ac342f', neck='ffbe82', pants='4a2a32', shoe='fff0a5', bare=True),
 'v01': dict(head='messy', F='f8c387', H='7d4b2d', D='55321f', shirt='7d8c5a', shade='606d43', neck='f8c387', pants='41302a', shoe='f8f6ee'),
 'v18': dict(head='spiky', F='fabe82', H='3a3a3a', shirt='e6b937', shade='bd9023', neck='c3824f', pants='2a3a5a', shoe='f8f6ee', leg='shorts'),
 'v26': dict(head='sunhat', F='ffd7a0', H='5a3323', G='7d4f32', Y='fad278', L='ffe8a8', B='7d5032', shirt='c391fa', shade='a070d8', neck='fff0d2', pants='c391fa', shoe='f8f6ee', bare=True, leg='skirt'),
 'v27': dict(head='glasses', F='fabe82', H='694632', D='4b3023', G='3c1e14', shirt='e1cdaa', shade='b09a7b', neck='c3aa82', pants='32373c', shoe='f8f6ee'),
 'v19': dict(head='swept', F='fabe82', H='784b2d', G='966437', D='5a3520', shirt='5f91cd', shade='4670a8', neck='784b2d', pants='50322d', shoe='f8f6ee'),
 'v12': dict(head='long', F='f3be83', H='76513b', G='a16f4a', shirt='ddd0b2', shade='b09a7b', neck='b09a7b', pants='2c3036', shoe='f8f6ee'),
 'v25': dict(head='straw', F='f5c396', H='734632', D='5a3527', Y='f0be64', L='fadb92', B='5a2319', shirt='9bd2ff', shade='78aee0', neck='c8b9aa', pants='1e2d5a', shoe='f8f6ee'),
 'v05': dict(head='grandpa', F='fac891', H='9b9b9b', G='bebebe', shirt='c38c2d', shade='99691f', neck='ebd7aa', pants='644632', shoe='f0d2af'),
 # コースの人
 'v04': dict(head='messy', F='f8cd95', H='424244', D='2c2c2e', shirt='667e8a', shade='4c626d', neck='b0a890', pants='2c2c30', shoe='f8f6ee'),
 'v24': dict(head='sunhat', F='ffd79a', H='5a3628', G='7e4e36', Y='f6d27e', L='ffe8a8', B='7e5236', shirt='fc9c7e', shade='de785c', neck='fff0d2', pants='fc9c7e', shoe='f8f6ee', bare=True, leg='skirt'),
 # 名前のある人
 'v15': dict(head='swept', F='f6ba82', H='4e3434', G='6a4a46', D='3a2426', shirt='cf9c3c', shade='a67826', neck='664242', pants='4a2e30', shoe='f8f6ee'),
 'npc_prof': dict(head='prof', F='fcca8a', H='343638', G='1e1e20', D='664236', W='ffffff', shirt='ffffff', shade='d4d8e0', neck='1e2a5a', pants='343638', shoe='ffffff', tie='1e2a5a'),
 'hori': dict(head='hori', F='ffdb98', H='1e1e20', G='424244', D='141416', shirt='faf0dc', shade='d2baa2', neck='d2baa2', pants='1e1e22', shoe='ffffff'),
 'kuga': dict(head='kuga', F='ffd290', H='1e1e20', G='4a4a4c', D='141416', B='6b574c', shirt='f3e6d4', shade='d0bfae', neck='d0bfae', pants='1e1e22', shoe='ffffff'),
 'bunta': dict(head='bunta', F='ffd28a', H='242426', G='4a4a4c', D='18181a', shirt='f2dec4', shade='c6ae8a', neck='ffd28a', pants='1e1e22', shoe='ffffff'),
 'shinji': dict(head='shinji', F='ffc68a', H='262222', G='423a36', D='181416', shirt='e0d2b0', shade='b8a282', neck='b09a7b', pants='23262a', shoe='ffffff'),
}
DIRS = ['down', 'up', 'left', 'right']


def cells(img, meta):
    im = Image.open(img).convert('RGBA'); m = json.load(open(meta))
    return {k: im.crop((r[0], r[1], r[0] + r[2], r[1] + r[3])) for k, r in m.items()}


def head(p, d):
    rows = HEADS[p['head']]['left' if d == 'right' else d].split()
    assert len(rows) == HEAD and all(len(r) == W for r in rows), (p['head'], d, len(rows), [r for r in rows if len(r) != W])
    im = Image.new('RGBA', (W, HEAD))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': im.putpixel((x, y), OUT if c == 'A' else hx(p[c]))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if d == 'right' else im


def draw(p, d, s, hero):
    base = hero[f"{'hf' if HEADS[p['head']].get('long') else 'hm'}_{d}{s}"]
    c = {SHIRT: hx(p['shirt']), SHADE: hx(p['shade']), SKIN: hx(p['F']), PANTS: hx(p['pants']), SHOE: hx(p['shoe']), OUT: OUT}
    im = Image.new('RGBA', (W, H)); im.paste(head(p, d), (0, 0))
    for y in range(HEAD, H):
        for x in range(W):
            q = base.getpixel((x, y))
            if q[3] == 0: continue
            if q not in c: im.putpixel((x, y), hx(p['H'])); continue   # 肩にかかる髪
            v = c[q]
            if y == HEAD and d in ('down', 'up') and q in (SHIRT, SHADE):
                v = hx(p['neck']) if d == 'down' and x in (6, 7) else c[SHIRT]
                if p.get('bare') and x in (3, 10): v = c[SKIN]
            if q == PANTS and p.get('leg') and y > 14: v = c[SKIN]     # すそから下は素足
            im.putpixel((x, y), v)
    if p.get('tie'):   # ネクタイ：正面はまん中2ドット、横は前側の1ドット
        for y in range(HEAD, 14):
            xs = [x for x in range(W) if base.getpixel((x, y)) in (SHIRT, SHADE)]
            for x in {'down': (6, 7), 'left': xs[:1], 'right': xs[-1:]}.get(d, ()): im.putpixel((x, y), hx(p['tie']))
    return im


def check(npc, hero):
    """縁（透明に接するドット）はすべて主人公と同じ1色、目は主人公と同じ位置（正面・横）"""
    for n in P:
        for d in DIRS:
            for s in range(3):
                im = npc[f'{n}_{d}{s}']; on = lambda x, y: 0 <= x < W and 0 <= y < H and im.getpixel((x, y))[3] > 0
                for y in range(H):
                    for x in range(W):
                        if on(x, y) and not (on(x - 1, y) and on(x + 1, y) and on(x, y - 1) and on(x, y + 1)): assert im.getpixel((x, y)) == OUT, ('縁の色', n, d, s, x, y)
            if n == 'npc_prof': continue   # 博士の目は白いレンズに隠れている
            for x, y in {'down': ((5, 8), (8, 8), (5, 9), (8, 9)), 'left': ((5, 7), (5, 8)), 'right': ((8, 7), (8, 8))}.get(d, ()):
                assert hero[f'hm_{d}0'].getpixel((x, y)) == OUT == npc[f'{n}_{d}0'].getpixel((x, y)), ('目の位置', n, d, x, y)


if __name__ == '__main__':
    hero = cells('assets/hero.png', 'assets/hero.json'); npc = cells('assets/npc.png', 'assets/npc.json')
    for n, p in P.items():
        for d in DIRS:
            for s in range(3): npc[f'{n}_{d}{s}'] = draw(p, d, s, hero)
    check(npc, hero)
    RH = max(s.height for s in npc.values()); SW = 320; x = y = 0; meta = {}
    sheet = Image.new('RGBA', (SW, RH * 40))
    for k, s in npc.items():
        if x + s.width > SW: x = 0; y += RH
        sheet.paste(s, (x, y)); meta[k] = [x, y, s.width, s.height]; x += s.width
    sheet.crop((0, 0, SW, y + RH)).save('assets/npc.png'); json.dump(meta, open('assets/npc.json', 'w'))
    print('sprites', len(meta), '差し替え', len(P) * 12)
