"""木・芝・道・水・花・生けがき・看板・街灯を、建物のテイスト(C/D/E/F)に合わせて描く"""
import math
from PIL import Image
from parts import C, rgb, OUT, W1
def pal(s): return [rgb(x) for x in s.split()]
N=dict(
 C=dict(grass='7cb85c 5c9848 9cd078',path='d4ccb8 b8ae98 ece6d6',water='5c9ca8 9cd0d0',edge=(96,88,72),leaf='0e3828 1c5c3c 308050 58a860 90cc74',bark='3a2418 6a4430 966844'),
 D=dict(grass='98e8a8 70d090 c4f8c8',path='ffe4b0 f8c888 fff6dc',water='80d8ff ffffff',edge=(232,130,150),leaf='a03c78 e0649c ff8cbc ffb4d4 ffe0ee',bark='b06888 ffb0cc ffffff'),
 E=dict(grass='6ca44c 4c843c 88bc60',path='b8a890 94846c d0c4b0',water='5484a8 90b8d0',edge=(70,58,44),leaf='182c18 2c4c24 446c30 64903c 8cb450',bark='30201a 5c4030 80604a'),
 F=dict(grass='68d8a8 48bc90 8cecc0',path='d8e2ee b4c4d8 f4f8ff',water='38c8f0 b8f8ff',edge=(40,120,170),leaf='084c5c 0c7c80 18ac9c 50dcb8 b0ffe0',bark='38465c a4b4c8 f0f6ff'))
def crown(c,blobs,L,sx=1.0):
    """丸（x,y,横半径,縦半径）を重ねた葉のかたまり。左上から光、全体をひと続きのふち線で囲む"""
    M={}
    for cx,cy,rx,ry in blobs:
        for y in range(32):
            for x in range(32):
                u=(x+.5-cx)/rx; v=(y+.5-cy)/ry; d=u*u+v*v
                if d<=1:
                    s=-(u*.55+v*.85)+((x*5+y*3)%7-3)*.05
                    M[x,y]=0 if d>.80 and v>.1 else 4 if s>.72 else 3 if s>.32 else 2 if s>-.25 else 1
    for (x,y),k in M.items():
        e=any((x+a,y+b) not in M for a,b in((1,0),(-1,0),(0,1),(0,-1)))
        c.d(x,y,OUT if e else L[k])
def trunk(c,x0,x1,y0,y1,B,flare=True):
    c.r(x0-1,y0,x1+1,y1,OUT); c.r(x0,y0,x1,y1-1,B[1]); c.r(x0,y0,x0,y1-1,B[2]); c.r(x1,y0,x1,y1-1,B[0])
    if flare: c.r(x0-2,y1-1,x1+2,y1,OUT); c.r(x0-1,y1-1,x1+1,y1-1,B[1])
def build(T):
    n=N[T]; G=pal(n['grass']); P=pal(n['path']); Wt=pal(n['water']); L=pal(n['leaf']); B=pal(n['bark']); o={}
    # 芝：地の色＋小さな葉（柄の量は今と同じくらい）
    for i,pts in enumerate((((3,3),(12,2),(10,11)),((4,6),(12,5),(4,12)),((9,3),(3,8),(12,12)))):
        c=C(16,16); c.r(0,0,15,15,G[0])
        for x,y in pts:
            if T=='F': c.r(x,y,x+1,y,G[2]); c.d(x+2,y,G[1])
            elif T=='D': c.d(x,y,G[2]); c.d(x+1,y+1,G[1]); c.d(x+2,y,G[2])
            else: c.d(x,y,G[1]); c.d(x+1,y+1,G[1]); c.d(x+2,y,G[2]); c.d(x+2,y+1,G[1])
        if T=='E' : c.d(7,7,G[2]); c.d(14,9,G[1])
        o[f'grass{i}']=c.im
    # 道
    c=C(16,16); c.r(0,0,15,15,P[0])
    if T=='C':   # 砂利（ほうき目）
        for x in range(16):
            for y in(2,6,10,14): c.d(x,y+(1 if x%8>3 else 0),P[1] if (x+y)%5 else P[0])
        for x,y in((3,4),(11,8),(6,12),(13,1)): c.d(x,y,P[2])
    elif T=='D':
        for x,y,k in((2,3,'ff8cbc'),(10,2,'78d8f8'),(6,8,'ffffff'),(13,10,'ff8cbc'),(3,13,'78d8f8'),(9,14,'ffd050')): c.r(x,y,x+1,y,rgb(k))
    elif T=='E':   # 石だたみ
        for y in range(16):
            for x in range(16):
                r=y//4; j=(x+(r%2)*4)%8
                c.d(x,y,P[1] if y%4==3 or j==7 else P[2] if y%4==0 and j<4 and (x//8+r)%2==0 else P[0])
    else:
        c.r(0,15,15,15,P[1]); c.r(15,0,15,15,P[1]); c.r(0,0,14,0,P[2]); c.r(0,0,0,14,P[2]); c.r(7,7,8,8,rgb('70e8f8'))
    o['path']=c.im
    c=C(16,16); c.r(0,0,15,15,Wt[0])
    for x,y in((3,3),(11,8),(5,12)): c.r(x-1,y,x+1,y,Wt[1]) if T!='D' else (c.r(x,y,x+1,y+1,Wt[1]))
    o['water']=c.im
    # 木
    c=C(32,32)
    if T=='C':   # 松
        trunk(c,14,17,14,31,B); c.r(11,17,14,18,OUT); c.r(17,21,21,22,OUT)
        for b in((9,20,8.6,4.6),(23,21,8.6,4.6),(16,14,10.5,5),(16,6.5,7.2,5.6)): 
            t=C(32,32); crown(t,[b],L); c.stamp(t.im,0,0)
    elif T=='D':   # わたあめの木
        trunk(c,14,17,22,31,B)
        for y in range(23,31,3): c.r(14,y,17,y,rgb('ff8cbc'))
        crown(c,((9,17,8,7),(23,17,8,7),(16,19,9,6.5),(11,9,7.5,7),(21,9,7.5,7),(16,6,6.5,5.5)),L)
        for x,y,k in((9,8,'ffffff'),(20,5,'fff080'),(14,13,'a0f0ff'),(24,13,'ffffff'),(7,17,'fff080'),(18,19,'ffffff')): c.r(x,y,x+1,y+1,rgb(k))
    elif T=='E':   # オーク
        trunk(c,13,18,22,31,B); 
        crown(c,((6,15,5.8,6),(26,15,5.8,6),(10,20,7,5.5),(22,20,7,5.5),(16,21,7,5),(9,9,6.5,6),(23,9,6.5,6),(16,6,7,6),(16,13,7.5,6)),L)
    else:   # 球を重ねたトピアリー＋白い鉢
        c.r(14,20,17,26,OUT); c.r(15,20,16,26,B[1])
        for b in((16,17,12,7.5),(16,8,8.6,7.5)): t=C(32,32); crown(t,[b],L); c.stamp(t.im,0,0)
        c.r(9,25,22,31,OUT); c.r(10,26,21,30,B[2]); c.r(18,26,21,30,B[1]); c.r(10,29,21,29,rgb('40f0f0'))
    o['tree']=c.im
    # 花
    F=dict(C=(('f4b8c8','ffffff'),('d83c4c','ffd83c')),D=(('ff6cac','fff080'),('8c7cf8','ffffff')),E=(('9c7cd0','d8c4f4'),('d85c6c','ffe0c0')),F=(('40e8f8','ffffff'),('f878d0','ffffff')))[T]
    for i,(a,b) in enumerate(F):
        c=C(16,16); a=rgb(a); b=rgb(b); dk=tuple(int(v*.7) for v in a[:3])+(255,)
        for x,y in((3,3),(11,7),(5,11)):
            c.r(x-1,y-2,x+1,y+2,dk); c.r(x-2,y-1,x+2,y+1,dk); c.r(x-1,y-1,x+1,y+1,a); c.d(x,y,b); c.d(x-1,y+3,G[1]); c.d(x,y+3,L[2] if T!='D' else G[1])
        o[f'flower{i}']=c.im
    # 生けがき／垣根
    c=C(16,9)
    if T=='C':   # 竹垣
        c.r(0,2,15,7,OUT)
        for x in range(1,15): c.r(x,1,x,8,[OUT,rgb('a8b44c'),rgb('d0d470')][x%3])
        c.r(0,3,15,3,rgb('5c3c24')); c.r(0,6,15,6,rgb('5c3c24'))
    elif T=='F':
        c.r(0,0,15,8,OUT); c.r(1,1,14,4,L[2]); c.r(1,1,14,1,L[3]); c.r(1,5,14,7,B[2]); c.r(1,6,14,6,rgb('40f0f0'))
    else:
        l=L if T=='E' else pal('2c9468 48c088 70dca4 a0f0c0 d8ffe4'); c.r(0,0,15,8,OUT); c.r(1,1,14,7,l[2]); c.r(1,1,14,2,l[3]); c.r(1,6,14,7,l[1])
        for x in range(1,15,3): c.d(x,4,l[1]); c.d(x+1,1,l[4]); c.d(x+1,5,l[1])
        if T=='D':
            for x,k in((3,'ff6cac'),(8,'ffffff'),(12,'fff080')): c.r(x,3,x+1,4,rgb(k))
    o['hedge']=c.im
    # 看板
    c=C(16,15); q=dict(C='4a2e20 8a5e44 b08058',D='c04880 fff080 ffffff',E='102c20 1c5038 e8dcc0',F='38465c 145880 84f4ff')[T]; q=pal(q)
    c.r(3,9,4,14,OUT); c.r(11,9,12,14,OUT)
    c.box(0,3 if T=='C' else 1,15,10,q[1]); c.r(1,9,14,9,q[0]); c.r(3,5,12,5,q[2] if T!='D' else q[0]); c.r(3,7,10,7,q[2] if T!='D' else q[0])
    if T=='C': c.r(0,1,15,3,OUT); c.r(1,1,14,2,rgb('58667a')); c.r(3,0,12,0,OUT)
    if T=='E': c.r(1,2,14,2,q[2]); 
    if T=='F': c.r(1,2,14,2,q[2])
    o['sign']=c.im
    # 街灯
    c=C(10,32)
    if T=='C':   # 石灯籠
        s=pal('5c6460 8c948c b4bab0 d8dcd0')
        c.r(4,7,5,9,OUT); c.r(0,11,9,13,OUT); c.r(2,9,7,11,OUT); c.r(1,12,8,12,s[2]); c.r(3,10,6,11,s[3]); c.r(4,8,5,9,s[3])
        c.box(1,13,8,19,s[2]); c.r(3,15,6,17,rgb('ffd878')); c.r(4,15,5,16,rgb('fff4c0')); c.box(0,19,9,21,s[2]); c.box(2,21,7,28,s[1]); c.r(3,22,3,27,s[3]); c.box(0,28,9,31,s[2]); c.r(1,29,8,29,s[3])
    elif T=='D':   # キャンディの街灯
        for y in range(10,31): c.r(3,y,6,y,OUT); c.r(4,y,5,y,rgb('ff6c9c') if y//3%2 else W1)
        for y in range(0,10):
            for x in range(10):
                d=math.hypot(x-4.5,y-4.5)
                if d<4.9: c.d(x,y,OUT if d>3.9 else W1 if x+y<7 else rgb('fff080'))
        c.box(1,28,8,31,rgb('8c7cf8'))
    elif T=='E':
        k=pal('1c1c24 3c3c48 646474')
        c.r(4,0,5,2,OUT); c.r(2,2,7,3,OUT); c.r(1,4,8,5,OUT); c.r(2,4,7,4,k[2]); c.r(1,5,8,11,OUT); c.r(2,6,7,10,rgb('ffd070')); c.r(3,6,4,9,rgb('fff4c8')); c.d(5,6,OUT); c.r(5,6,5,10,k[0]); c.r(2,12,7,13,OUT)
        c.r(3,13,6,27,OUT); c.r(4,13,4,27,k[2]); c.r(5,13,5,27,k[1]); c.r(2,17,7,18,OUT); c.r(2,25,7,28,OUT); c.r(3,26,6,26,k[2]); c.box(1,28,8,31,k[1])
    else:
        c.r(3,6,6,29,OUT); c.r(4,6,4,29,B[2]); c.r(5,6,5,29,B[1]); c.box(0,1,9,6,rgb('84f4ff')); c.r(1,2,8,2,W1); c.r(4,16,5,24,rgb('40f0f0')); c.box(1,28,8,31,B[2])
    o['lamp']=c.im
    return o
