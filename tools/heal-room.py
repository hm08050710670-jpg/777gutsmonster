#!/usr/bin/env python3
"""かいふくの いえ（2か所共通）の病院風の内装と、受付の看護師を描く（オリジナル。採用：水色×ピンク。2026-12-30 に外観とそろえて壁をレンガ、床をベージュ、ふち線を濃い色に）
  assets/maps/heal_room.png   160×112（10×7マス）の一枚絵。当たり判定は js/data.js の heal / heal2 の rows
  assets/npc.png + npc.json   nurse_down0 だけを追加・差し替え（ほかの人物はそのまま。何度実行しても同じ結果）
  十字は赤にしない（赤十字の標章は使用が制限されているため、ピンクにしている）
"""
import json, os
from PIL import Image, ImageDraw
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def h(s): s=s.lstrip('#'); return tuple(int(s[i:i+2],16) for i in (0,2,4))+(255,)
P=dict(wall='#f6f7fb',wall2='#e2e8f4',low='#a9cdf0',low2='#7ba9d8',floor='#ecdcc0',floor2='#e0ceac',line='#c8b48e',cnt='#fdfdff',cntS='#cdd9ea',acc='#ee7f9f',mat='#f0a3b8',mat2='#cf7690',wood='#cdd8e6',out='#1c1824',seat='#f2a9bd',seat2='#d17f96')

def room():
    im=Image.new('RGBA',(160,112),h(P['wall'])); d=ImageDraw.Draw(im)
    R=lambda x,y,w,hh,c:d.rectangle((x,y,x+w-1,y+hh-1),fill=h(c))
    def B(x,y,w,hh,c,o=None): R(x,y,w,hh,o or P['out']); R(x+1,y+1,w-2,hh-2,c)
    # floor
    for y in range(32,96,16):
        for x in range(16,144,16):
            R(x,y,16,16,P['floor'] if (x//16+y//16)%2 else P['floor2']); R(x,y+15,16,1,P['line']); R(x+15,y,1,16,P['line'])
    # outer wall tops
    top='#505c6a'
    R(0,0,160,4,top); R(0,0,16,112,top); R(144,0,16,112,top); R(0,96,160,16,top)
    R(15,4,1,92,P['out']); R(144,4,1,92,P['out']); R(15,96,130,1,P['out']); R(16,3,128,1,P['out'])
    # back wall 4..32
    R(16,4,128,28,P['wall']); R(16,4,128,15,'#a8523c'); R(16,4,128,2,'#8c3e2e')
    for y in range(6,19,3):   # レンガの目地
        R(16,y,128,1,'#8c3e2e')
        if y<18:
            for x in range(17,141,6): R(x+(y//3%2)*3,y+1,1,2,'#8c3e2e')
    R(16,20,128,10,P['low']); R(16,19,128,1,P['cnt']); R(16,27,128,3,P['low2'])
    R(16,30,128,2,P['out'])
    R(16,32,128,2,P['line'])   # shadow
    # window
    def win(x):
        B(x,6,18,12,'#bfe6f5'); R(x+8,7,2,10,'#ffffff'); R(x+1,11,16,1,'#ffffff'); R(x+3,8,3,1,'#f3fdff'); R(x+2,9,3,1,'#f3fdff')
    # sign
    def cross(x,y,c,s=1): R(x+2*s,y,2*s,6*s,c); R(x,y+2*s,6*s,2*s,c)
    B(63,5,18,13,'#ffffff'); cross(69,8,P['acc'])
    win(40); win(86)
    # medicine cabinet
    x=18; B(x,9,20,29,P['cnt']); R(x+2,11,16,12,'#dff1f6'); R(x+9,11,2,12,P['out']); R(x+2,16,16,1,P['out'])
    for i,c in enumerate(('#e8705f','#5fa8e0','#f2c14e','#6cc07f')):
        xx=x+3+i*4+(1 if i>1 else 0); R(xx,13,2,3,c); R(xx,19,2,3,('#6cc07f','#f2c14e','#b28be0','#e8705f')[i])
    R(x+2,25,7,10,P['cntS']); R(x+11,25,7,10,P['cntS']); R(x+7,29,1,3,P['out']); R(x+12,29,1,3,P['out'])
    # bed with monster-size pillow + curtain
    x=112; 
    cur='#fbd5df'; cu2=P['seat']
    R(106,7,36,1,P['out'])
    for i in range(3): R(106+i*3,8,2,24,cur); R(108+i*3,8,1,24,cu2)
    B(118,20,22,26,'#ffffff'); R(119,21,20,7,P['cntS']); B(122,21,14,7,'#ffffff'); R(119,30,20,13,P['seat']); R(119,30,20,2,'#ffffff'); R(119,41,20,2,P['seat2']); R(119,44,20,1,P['cntS'])
    # monitor beside nurse
    B(92,28,16,12,'#e9eef0'); R(94,30,12,6,'#1f3b3a'); 
    for (a,b) in ((94,33),(95,33),(96,33),(97,31),(98,32),(99,34),(100,33),(101,33),(102,31),(103,34),(104,33),(105,33)): R(a,b,1,1,'#7dffb0')
    R(97,40,6,3,P['cntS']); R(94,43,12,2,P['out'])
    # counter row y48..64
    R(16,47,128,1,P['out']); R(16,48,128,7,P['cnt']); R(16,48,128,1,'#ffffff'); R(16,54,128,1,P['out'])
    R(16,55,128,8,P['low']); R(16,55,128,1,P['low2']); R(16,62,128,2,P['out'])
    for x in range(16,144,16):
        R(x+15,56,1,6,P['low2'])
    B(73-1,55,0+14,8,'#ffffff'); cross(76,56,P['acc'])
    # small things on the counter ends
    B(20,43,9,9,'#ffffff'); R(22,45,5,1,P['acc']); R(22,47,5,1,P['cntS']); R(22,49,3,1,P['cntS'])
    B(133,45,7,7,'#d9f0f6'); R(135,40,1,5,'#58a05c'); R(133,40,3,3,'#f08aa4'); R(137,41,3,3,'#f2c14e'); R(138,43,1,2,'#58a05c')
    R(16,64,128,2,P['line'])
    # entrance mat at tile (5,5)
    B(80,80,16,15,P['mat'],P['mat2']); cross(85,84,'#ffffff')
    # bench (7-8,5) and plant (1,5)
    B(113,82,30,9,P['seat'],P['out']); R(114,83,28,2,P['seat2']); R(122,83,1,7,P['seat2']); R(132,83,1,7,P['seat2']); R(115,91,2,3,P['out']); R(139,91,2,3,P['out'])
    B(20,88,8,7,'#ffffff'); 
    for (a,b,w,c) in ((21,76,6,'#4f9e58'),(19,79,10,'#4f9e58'),(18,82,12,'#6dbb6a'),(20,85,8,'#3c7f48'),(23,77,2,'#8fd488')): R(a,b,w,3,c)
    return im

NURSE="""
...AAAAAAAA...
..AWWWXXWWWA..
..AWWXXXXWWA..
.AAWWWXXWWWAA.
.ABwwwwwwwwBA.
.ABBBBBBBBBBA.
ABBBBDBBBBBBBA
ABBBDDDBDDBBBA
.ACBDADDADBCA.
.ACBDADDADBCA.
.ACBDDDDDDBCA.
.AAAUWWWWUAAA.
.ADDUUUUUUDDA.
.AAAuuuuuuAAA.
....AUUUUA....
....AUuuUA....
....AWWWWA....
....AAAAAA....
""".strip().split('\n')
COL=dict(A='#29202a',B='#5a3a4a',C='#85586c',D='#f3be83',U='#f7b6c8',u='#dc8ba2',W='#f8f6ee',w='#c9ced6',X='#ee6f92')   # A・D は主人公と同じ輪郭・肌

room().save('assets/maps/heal_room.png')
im=Image.new('RGBA',(14,18))
for j,r in enumerate(NURSE):
    for i,ch in enumerate(r):
        if ch!='.': im.putpixel((i,j),h(COL[ch]))
sheet=Image.open('assets/npc.png').convert('RGBA'); meta=json.load(open('assets/npc.json'))
if 'nurse_down0' not in meta:   # いちばん下に1段足す
    meta['nurse_down0']=[0,sheet.height,14,18]; s2=Image.new('RGBA',(sheet.width,sheet.height+18)); s2.paste(sheet,(0,0)); sheet=s2
sheet.paste(im,tuple(meta['nurse_down0'][:2])); sheet.save('assets/npc.png'); json.dump(meta,open('assets/npc.json','w'))
print('ok', len(meta), sheet.size)
