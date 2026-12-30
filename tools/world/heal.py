"""かいふくの いえの外観：レンガの壁はそのまま、帯を水色・ひさしと G をピンクに（採用：C レンガ＋水色×ピンク、2026-12-30）。
   部屋の中は tools/heal-room.py。十字は赤にしない（赤十字の標章は使用が制限されているためピンク）"""
import parts
from parts import C, rgb, OUT, W1
def pal(s): return [rgb(x) for x in s.split()]
BL=pal('5c86bc 7ba9d8 a9cdf0 cfe5fa'); PK=pal('b05878 cf7690 ee7f9f ffb4c8'); GL=pal('3c78b4 6cb4ec a4dcfc f4fdff')
def build(brick,g):
    c=C(80,48); c.im=brick.copy(); c.p=c.im.load()
    parts.gdoor(c,39,33,42,8,GL,OUT)
    c.r(8,18,71,26,OUT); c.r(9,19,70,19,BL[3]); c.r(9,20,70,23,BL[2]); c.r(9,24,70,25,BL[1])   # 帯
    c.box(28,28,51,32,PK[2]); c.r(29,29,50,29,PK[3]); c.r(29,31,50,31,PK[1])   # ひさし
    g=g.copy(); m=g.load()
    for y in range(g.height):
        for x in range(g.width):
            r,gg,b,a=m[x,y]
            if a and r>gg+50:
                k=max(0,min(1,(r-120)/125)); m[x,y]=tuple(round(p+(q-p)*k) for p,q in zip(PK[0][:3],(232,104,140)))+(255,)
    c.stamp(g,30,11)
    for x in(15,59):   # 十字の札
        c.box(x-1,18,x+6,26,W1); c.r(x+2,20,x+3,24,PK[2]); c.r(x,22,x+5,22,PK[2])
    parts.steps(c,39,42,9,2); parts.greens(c,8,71,46,'A')
    return c.im
