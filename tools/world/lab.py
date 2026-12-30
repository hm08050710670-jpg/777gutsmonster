"""研究所：最初の絵（assets/src/tiles_before_brick.png の lab）の形＝平らな灰色屋根・機械・大きなアンテナ・中央の塔 を、
   町のほかの建物と同じふち線・ドットの描き方で描き直す。style: 'cream' クリームの壁 / 'brick' 1階だけレンガ"""
import math
from parts import C, rgb, OUT, W1
def pal(s): return [rgb(x) for x in s.split()]
CR=pal('b8a880 dcd0a8 f4ecd0 fffae8'); ST=pal('565a66 7c808c a6aab4 d2d6dc f0f2f4'); RF=pal('5c606a 747882 8a8e98 9ca0aa')
GL=pal('17509c 2486dc 48b8fa c4eeff'); BR=pal('6c2c22 8c3e2e a8523c c06a50')
def glass(c,x0,y0,x1,y1):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            t=(x-x0+y-y0)%9; c.d(x,y,GL[3] if t==3 and y>y0 else GL[2] if t<6 else GL[1])
    c.r(x0,y0,x1,y0,GL[1])
def win(c,x0,y0,x1,y1,mull=()):
    c.r(x0-1,y0-1,x1+1,y1+1,OUT); glass(c,x0,y0,x1,y1)
    for m in mull: c.r(m,y0,m,y1,GL[0])
    c.r(x0-1,y1+2,x1+1,y1+2,ST[1])
def block(c,x0,y0,x1,y1,f=ST):   # 石の箱（上が明るい）
    c.box(x0,y0,x1,y1,f[3]); c.r(x0+1,y0+1,x1-1,y0+1,f[4] if len(f)>4 else W1); c.r(x1-1,y0+2,x1-1,y1-1,f[2]); c.r(x0+1,y1-1,x1-1,y1-1,f[2])
def vent(c,x,y,w,h):
    block(c,x,y,x+w,y+h)
    for q in range(y+4,y+h-1,2): c.r(x+2,q,x+w-2,q,ST[0])
def dish(c,cx,cy):
    c.r(cx-1,cy+6,cx+3,cy+15,OUT); c.r(cx,cy+6,cx+1,cy+14,ST[3]); c.d(cx+2,cy+12,ST[1]); block(c,cx-5,cy+13,cx+7,cy+18)
    for j in range(-13,14):
        for i in range(-13,14):
            u=(i+j)/1.414; v=(i-j)/1.414; q=(u/12.4)**2+(v/9.6)**2
            if q<=1: c.d(cx+i,cy+j,OUT if q>.86 else ST[4] if q>.68 else ST[1] if v>3.5 and u<4 else ST[3] if v<-1 else ST[2])
    for k in range(9): c.d(cx+k,cy-k,OUT); c.d(cx+k+1,cy-k,ST[4]); c.d(cx+k+1,cy-k+1,OUT)
    c.box(cx+7,cy-11,cx+11,cy-7,rgb('e84038')); c.d(cx+8,cy-10,rgb('ff9c88'))
def build(gn,style='cream'):
    c=C(176,112); low=BR if style=='brick' else CR
    def wing(m):
        X=lambda a,b:(a,b) if not m else (175-b,175-a)
        # 壁
        a,b=X(5,62); c.r(a,62,b,103,OUT); c.r(a+1,62,b-1,79,CR[2]); c.r(a+1,82,b-1,98,low[2])
        if style=='brick':
            for y in range(82,99):
                for x in range(a+1,b):
                    if y%3==0 or (x+(y//3%2)*3)%6==0: c.d(x,y,BR[1])
                    elif (x//6*7+y//3*5)%9==0: c.d(x,y,BR[3])
        c.r(a+1,62,b-1,63,CR[0]); c.r(a+1,79,b-1,82,ST[3]); c.r(a+1,79,b-1,79,ST[4]); c.r(a+1,82,b-1,82,ST[1])
        c.r(a+1,98,b-1,102,ST[1]); c.r(a+1,98,b-1,98,ST[3])
        for y in(67,86):
            p,q=X(20,53); win(c,p,y,q,y+7,[p+6,p+13,p+20,p+27])
        # 外側の柱
        p,q=X(3,16); block(c,p,60,q,64); c.r(p,65,q,103,OUT); c.r(p+1,65,q-1,97,CR[2]); c.r(q-1,65,q-1,97,CR[1]); c.r(p+1,65,p+1,97,CR[3])
        for y in(68,86): win(c,p+4,y,p+9,y+8)
        block(c,p,97,q,104)
        # 平らな屋根：ふちの立ち上がり＋床
        a,b=X(3,66)
        c.r(a,24,b,61,OUT); c.r(a+1,25,b-1,60,ST[3]); c.r(a+1,25,b-1,25,ST[4]); c.r(a+3,27,b-3,55,OUT); c.r(a+4,28,b-4,54,RF[2]); c.r(a+4,28,b-4,30,RF[0])
        c.r(a+1,56,b-1,57,ST[4]); c.r(a+1,58,b-1,60,ST[2]); c.r(a+1,60,b-1,60,ST[1])
        for x,y in((12,40),(31,34),(33,50),(47,37),(14,52),(46,52)): 
            p,_=X(x,x+1); c.r(p,y,p+1,y,RF[1]); c.d(p+1,y+1,RF[3])
    wing(False); wing(True)
    # 屋上の機械
    vent(c,13,31,10,9); vent(c,13,43,13,10); vent(c,34,44,13,9)
    c.r(36,21,45,38,OUT); c.r(37,20,44,20,OUT); c.r(37,21,44,37,ST[3]); c.r(38,21,41,36,ST[4]); c.r(43,22,44,37,ST[2]); c.r(37,26,44,26,ST[1]); c.r(37,31,44,31,ST[1])   # タンク
    vent(c,125,31,9,9); vent(c,124,44,13,9); dish(c,152,33)
    # 中央の塔
    for a,b in((58,63),(112,117)): block(c,a,38,b,50); block(c,a-1,50,b+1,56)
    c.r(61,34,114,104,OUT); c.r(62,35,113,103,CR[2]); 
    for a in(62,106):   # 塔の縦窓つき柱
        c.r(a,57,a+7,103,CR[1]); c.r(a,57,a,103,CR[3]); c.r(a+7,57,a+7,103,CR[0]); win(c,a+2,60,a+5,74); win(c,a+2,81,a+5,94); c.r(a,97,a+7,103,ST[1]); c.r(a,97,a+7,97,ST[3])
    # 塔のてっぺん
    for x in(74,99):   # アンテナ
        c.r(x,0,x+3,14,OUT); c.r(x+1,1,x+1,13,ST[4]); c.r(x+2,1,x+2,13,ST[2]); c.r(x+1,1,x+2,2,rgb('e84038'))
    block(c,69,10,106,30); c.r(70,28,105,29,ST[1]); win(c,81,14,94,23,(87,)); c.r(81,18,94,18,GL[0])
    c.box(76,13,77,24,ST[1]); c.box(98,13,99,24,ST[1])
    block(c,65,29,110,35); block(c,62,34,113,39)
    c.r(63,40,112,56,CR[2]); c.r(63,40,112,41,CR[0]); win(c,72,43,103,49,(80,88,96))
    c.r(70,53,105,54,CR[1])
    c.r(70,54,105,103,CR[2]); 
    c.stamp(gn,78,55)
    block(c,69,75,106,81); c.r(70,79,105,80,ST[2])
    for a in(70,102): c.r(a-1,82,a+4,103,OUT); c.r(a,82,a+3,103,ST[3]); c.r(a,82,a,103,ST[4]); c.r(a+3,82,a+3,103,ST[1])
    c.r(76,84,99,103,OUT); glass(c,78,86,86,103); glass(c,89,86,97,103); c.r(85,94,85,97,W1); c.r(90,94,90,97,W1)
    for i in range(4): h=17+i; c.r(87-h,104+i*2,88+h,105+i*2,ST[4] if 0 else ST[3]); c.r(87-h,105+i*2,88+h,105+i*2,ST[1])
    for a in(63,107): block(c,a,101,a+5,111)
    c.r(63,111,112,111,OUT)
    return c.im
