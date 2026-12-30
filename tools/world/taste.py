"""テイスト違い：parts.py の部品を差しかえて同じ7種を描く。C 和風 / D ポップ / E 英国レンガ（採用 2026-12-30）/ F 近未来"""
import math, copy
import parts as bld
from parts import *
BASE={k:getattr(bld,k) for k in 'roof gable wall pillar window wooddoor gdoor bush awning chimney glass'.split()}
P0={k:list(getattr(bld,k)) for k in 'CREAM WHITE WOOD STONE GLASS NIGHT DARK'.split()}; R0=copy.deepcopy(bld.ROOF)
def pal(s): return [rgb(x) for x in s.split()]
def setp(n,v): getattr(bld,n)[:]=v
def reset():
    for k,v in BASE.items(): setattr(bld,k,v)
    for k,v in P0.items(): setp(k,v)
    for k,v in R0.items(): bld.ROOF[k][:]=v
def dark(W): return W[2][0]<90
# ---- C 和風 ----
def wafu():
    setp('CREAM',pal('b8b2a4 dcd6c6 f6f2e6 ffffff')); setp('WOOD',pal('2a1a14 4a2e20 6a4430 8a5e44'))
    for k,v in dict(red='6a1c18 8c2a22 b03c2c c85440 e88a6c',blue='1c3054 2a4674 3c5e94 5478b0 8cacd8',slate='2c3440 414c5c 58667a 728296 a4b2c2',green='1c4034 2a5a48 3c765e 549278 8cc0a4').items(): bld.ROOF[k][:]=pal(v)
    def roof(c,x0,x1,y0,y1,inset,R,tex):
        n=y1-y0; ins=min(16,max(6,(x1-x0)//8)); mid=x0+x1
        for y in range(y0,y1+1):
            t=(y-y0)/n; a=x0+round(ins*(1-t)**2)-(1 if t>.9 else 0); b=mid-a
            for x in range(a,b+1):
                j=(x-mid//2)%4; g=(y-y0)%6
                col=R[0] if j==0 else R[3] if j==1 else R[2] if j==2 else R[1]
                if g==5 and j: col=R[1]
                c.d(x,y,OUT if x in(a,b) or y in(y0,y1) else col)
        c.r(x0+ins-3,y0,mid-x0-ins+3,y0+3,OUT); c.r(x0+ins-2,y0+1,mid-x0-ins+2,y0+1,R[4]); c.r(x0+ins-2,y0+2,mid-x0-ins+2,y0+2,R[2])
        for e in(x0+ins-4,mid-x0-ins+2): c.box(e,y0-1 if y0 else 0,e+2,y0+4,R[3])
        for s,x in((-1,x0-1),(1,x1+1)): c.d(x,y1-2,OUT); c.d(x+s,y1-3,OUT); c.d(x,y1-3,R[3])
        c.r(x0,y1-1,x1,y1-1,R[4]); 
    bld.roof=roof
    def gable(c,cx,y0,half,R,W,flat=0):
        h=half
        for i in range(h+1):
            t=i/h; w=round(half*(t**1.5)*0.98)+2; y=y0+i; l=cx-w; r=cx+1+w
            for x in range(l,r+1):
                q=min(x-l,r-x)
                c.d(x,y,OUT if q==0 or i==0 else R[4] if q==1 else R[3] if q==2 else R[1] if q<=4 else OUT if q==5 else W[2])
        for s,x in((-1,cx-half-2),(1,cx+half+3)): c.r(x,y0+h-1,x,y0+h+1,OUT); c.d(x+s,y0+h-2,OUT)
        c.r(cx-half,y0+h+1,cx-half+5,y0+h+2,OUT); c.r(cx+1+half-5,y0+h+1,cx+1+half,y0+h+2,OUT)
        c.r(cx-1,y0-1,cx+2,y0+3,OUT); c.r(cx,y0,cx+1,y0+2,R[4])
    bld.gable=gable
    def wall(c,x0,x1,y0,y1,W,post,base,step=0):
        BASE['wall'](c,x0,x1,y0,y1,W,None,None); 
        if dark(W): return
        h=8 if y1-y0>30 else 5
        c.r(x0+1,y1-h,x1-1,y1-1,bld.WOOD[1])
        for x in range(x0+2,x1,3): c.r(x,y1-h+1,x,y1-1,bld.WOOD[3])
        c.r(x0+1,y1-h,x1-1,y1-h,bld.WOOD[0])
        if post:
            for a in(x0+1,x1-4): bld.pillar(c,a,y0,y1-1,post)
    bld.wall=wall
    def window(c,x0,y0,x1,y1,F,G,mull=(),cross=False):
        if G is bld.NIGHT or F==bld.CREAM[2]: return BASE['window'](c,x0,y0,x1,y1,F,G,mull)
        c.r(x0-1,y0-1,x1+1,y1+1,bld.WOOD[0]); c.r(x0,y0,x1,y1,rgb('fff0c0')); c.r(x0,y1-1,x1,y1,rgb('f4d890'))
        for x in range(x0+3,x1,4): c.r(x,y0,x,y1,bld.WOOD[2])
        c.r(x0,(y0+y1)//2,x1,(y0+y1)//2,bld.WOOD[2])
    bld.window=window
    def gdoor(c,cx,y0,y1,half,G,F=OUT):
        if G is bld.NIGHT: return BASE['gdoor'](c,cx,y0,y1,half,G,F)
        c.r(cx-half,y0-1,cx+1+half,y1,bld.WOOD[0]); c.r(cx-half+1,y0,cx+half,y1,rgb('fff0c0'))
        for x in range(cx-half+3,cx+half,3): c.r(x,y0,x,y1,bld.WOOD[2])
        c.r(cx,y0,cx+1,y1,bld.WOOD[0]); c.r(cx-half+1,y1-3,cx+half,y1,bld.WOOD[2]); c.r(cx,y1-3,cx+1,y1,bld.WOOD[0])
    bld.gdoor=gdoor
    bld.wooddoor=lambda c,cx,y0,y1,fr:(c.r(cx-7,y0-3,cx+8,y1,bld.WOOD[0]),gdoor(c,cx,y0,y1,6,GLASS))
    def awning(c,x0,x1,y0,h,col):   # のれん
        c.r(x0,y0,x1,y0+1,bld.WOOD[0])
        for a,b in((x0+3,x0+21),(x0+23,x1-23),(x1-21,x1-3)):
            c.r(a,y0+1,b,y0+h+1,OUT); c.r(a+1,y0+2,b-1,y0+h,col[1])
            for x in range(a+4,b-1,5): c.r(x,y0+2,x,y0+h,OUT)
            m=(a+b)//2; c.r(m-1,y0+3,m+1,y0+5,W1)
    bld.awning=awning; bld.chimney=lambda c,x,y:None
    def bush(c,x,y,r=4):   # 松
        if r<4: return BASE['bush'](c,x,y,3)
        c.r(x,y-2,x+1,y+r,OUT); c.r(x,y-1,x,y+r-1,bld.WOOD[2])
        for (dx,dy,w) in((0,-7,3),(-1,-4,5),(1,-1,5)):
            c.r(x+dx-w+1,y+dy-1,x+dx+w-1,y+dy+1,GREEN[0]); c.r(x+dx-w+2,y+dy-1,x+dx+w-2,y+dy-1,GREEN[2]); c.r(x+dx-w+1,y+dy,x+dx+w-1,y+dy,GREEN[1]); c.d(x+dx-1,y+dy-1,GREEN[3])
    bld.bush=bush
def lantern(c,x,y):
    c.r(x,y,x+4,y+7,OUT); c.r(x+1,y+1,x+3,y+6,rgb('e83c2c')); c.r(x+1,y+3,x+3,y+3,rgb('ffb060')); c.r(x+1,y+5,x+3,y+5,rgb('b02418')); c.r(x+1,y,x+3,y,rgb('ffd83c'))
# ---- D ポップ ----
def pop():
    setp('CREAM',pal('f0b8c8 fcd8e0 fff4f0 ffffff')); setp('WOOD',pal('8c4870 e07ca4 ff9cc0 ffc4dc')); setp('GLASS',pal('3c6cc0 6cc0f4 a0e4ff ffffff'))
    for k,v in dict(red='c03058 e84870 ff6c8c ff94a8 ffc8d0',blue='2c78c8 48a0ec 6cc4ff 98dcff d0f4ff',slate='6c50b4 8c70d4 ac90f0 c8b0ff e8dcff',green='1c9470 34b88c 5cd8a8 90f0c4 d0ffe4').items(): bld.ROOF[k][:]=pal(v)
    setp('DARK',pal('1c1a28 28243a 363048 463e5c'))
    def roof(c,x0,x1,y0,y1,inset,R,tex):   # まるい屋根＋水玉
        n=y1-y0; hw=(x1-x0)/2; m=(x0+x1)/2; pw=None; e=3.2 if hw>60 else 2.4
        for y in range(y0,y1+1):
            t=(y1-y)/n; w=hw*(1-(t*0.985)**e)**(1/e)
            for x in range(math.ceil(m-w),math.floor(m+w)+1):
                g=x<m-w+1 or x>m+w-1 or y in(y0,y1) or (pw and (x<m-pw or x>m+pw))
                row=(y-y0)//7; dx=(x-x0+row%2*7)%14; dy=(y-y0)%7
                dot=(dx-3)**2+(dy-3)**2<=5
                k=(x-m)/w if w else 0
                col=R[1] if k>.86 or y>y1-3 else R[3] if k<-.8 or y<y0+2 else R[2]
                if dot: col=R[4] if col!=R[1] else R[3]
                c.d(x,y,OUT if g else col)
            pw=w
        for x in range(x0,x1+1): 
            c.r(x,y1,x,y1+1,OUT if (x-x0)%6 in(0,5) else R[4])
    bld.roof=roof
    def gable(c,cx,y0,half,R,W,flat=0):   # まるいアーチ
        h=half; pw=0
        for i in range(h+1):
            y=y0+i; w=round(half*math.sqrt(max(0,1-(1-i/h)**2)))
            for x in range(cx-w,cx+2+w):
                d=math.hypot((x-cx-.5),(h-i))
                q=half-d
                c.d(x,y,OUT if q<.9 or i==0 else R[4] if q<2.2 else R[2] if q<4.2 else OUT if q<5.2 else W[2])
    bld.gable=gable
    def window(c,x0,y0,x1,y1,F,G,mull=(),cross=False):
        if x1-x0>9 or G is bld.NIGHT:
            BASE['window'](c,x0,y0,x1,y1,F,G,mull)
            for x in(x0,x1):
                for y in(y0,y1): c.d(x,y,F)
            return
        m=(x0+x1)/2; k=(y0+y1)/2; r=min(4,(x1-x0)/2+.5)
        for y in range(y0-2,y1+3):
            for x in range(x0-2,x1+3):
                d=math.hypot(x-m,y-k)
                if d<=r+1.2: c.d(x,y,F if d>r-.2 else G[3] if (x-m)+(y-k)<-2 else G[2] if (x-m)+(y-k)<1 else G[1])
    bld.window=window
    def wooddoor(c,cx,y0,y1,fr):
        for i,y in enumerate(range(y0-4,y1+1)):
            w=6 if i>3 else(2,4,5,6)[i]
            c.r(cx-w,y,cx+1+w,y,OUT); 
            if i: c.r(cx-w+1,y,cx+w,y,rgb('ffd050') if i%2 or 1 else 0)
        c.r(cx-2,y0,cx+3,y0+3,OUT); c.r(cx-1,y0+1,cx+2,y0+2,bld.GLASS[2]); c.d(cx+4,y0+7,OUT)
    bld.wooddoor=wooddoor
    def pillar(c,x,y0,y1,P):
        if P is not bld.WOOD: return BASE['pillar'](c,x,y0,y1,P)
        for y in range(y0,y1+1): c.r(x,y,x+3,y,W1 if (y//3)%2 else P[2]); c.d(x+3,y,P[1])
    bld.pillar=pillar
    def chimney(c,x,y):
        for i in range(13): c.r(x+1,y+i,x+7,y+i,OUT); c.r(x+2,y+i,x+6,y+i,W1 if (i//3)%2 else rgb('ffb43c'))
        c.box(x,y,x+8,y+3,rgb('ffd878'))
    bld.chimney=chimney
    def bush(c,x,y,r=4):
        BASE['bush'](c,x,y,r)
        for i,(a,b) in enumerate(((-2,0),(1,-2),(1,2))): c.r(x+a,y+b,x+a+(r>3),y+b,(rgb('ff7cac'),rgb('ffe050'),W1)[i])
    bld.bush=bush
# ---- E 英国レンガ ----
def brick():
    setp('CREAM',pal('6c2c22 8c3e2e a8523c c06a50')); setp('WOOD',pal('7c7464 b0a890 dcd4bc f8f2e0')); setp('GLASS',pal('28384c 40648c 6c98bc d0ecf8'))
    for k,v in dict(red='3c2c34 54404a 6c5660 847078 a8949c',blue='1c3450 2a4a70 3c648e 567eaa 8cacd0',slate='28303a 3a4450 505c6a 687684 98a6b2',green='183c30 245444 347058 4c8c70 80b898').items(): bld.ROOF[k][:]=pal(v)
    W=bld.CREAM
    def tex(c,x0,y0,x1,y1):
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                if 0<=x<c.w and 0<=y<c.h and c.p[x,y]==W[2]:
                    j=(x+(y//3%2)*3)%6
                    c.p[x,y]=W[1] if y%3==0 or j==0 else W[3] if (x//6*7+y//3*5)%9==0 else W[2]
    bld.tex=tex
    def wall(c,x0,x1,y0,y1,Wl,post,base,step=0):
        BASE['wall'](c,x0,x1,y0,y1,Wl,None,STONE if not dark(Wl) else None)
        if post:
            for y in range(y0+2,y1-4):   # 角の石づみ
                w=4 if (y-y0)//4%2 else 2
                for a,b in((x0+1,x0+w),(x1-w,x1-1)): c.r(a,y,b,y,bld.WOOD[1] if (y-y0)%4==3 else bld.WOOD[2])
    bld.wall=wall
    def gable(c,cx,y0,half,R,Wl,flat=0):   # 階段状の破風
        s=4; n=half//s
        for i in range(n+1):
            y=y0+i*(half//n if n else 1); w=min(half,(i+1)*s-1)
            c.r(cx-w,y,cx+1+w,y0+half+2,OUT); c.r(cx-w+1,y+1,cx+w,y0+half+1,Wl[2])
            c.r(cx-w+1,y+1,cx-w+s,y+2,bld.WOOD[3]); c.r(cx+1+w-s,y+1,cx+w,y+2,bld.WOOD[3]); c.r(cx-w+1,y+2,cx-w+s,y+2,bld.WOOD[1]); c.r(cx+1+w-s,y+2,cx+w,y+2,bld.WOOD[1])
        c.r(cx-half+1,y0+half+2,cx+half,y0+half+2,Wl[2])
    bld.gable=gable
    def window(c,x0,y0,x1,y1,F,G,mull=(),cross=False):
        if G is bld.NIGHT: return BASE['window'](c,x0,y0,x1,y1,F,G,mull)
        L=bld.WOOD
        c.r(x0-1,y0-2,x1+1,y0-1,L[2]); c.r((x0+x1)//2,y0-2,(x0+x1)//2+1,y0-1,L[3]); c.r(x0-1,y0-1,x1+1,y1+1,L[3]); glass(c,x0,y0,x1,y1,G)
        for m in mull or((x0+x1)//2,): c.r(m,y0,m,y1,L[3])
        c.r(x0,(y0+y1)//2,x1,(y0+y1)//2,L[3]); c.r(x0-2,y1+2,x1+2,y1+2,L[1])
    bld.window=window
    def wooddoor(c,cx,y0,y1,fr):
        c.r(cx-7,y0-4,cx+8,y1,bld.WOOD[2]); c.r(cx-7,y0-4,cx+8,y0-4,bld.WOOD[3])
        c.r(cx-5,y0-2,cx+6,y1,OUT); c.r(cx-4,y0-1,cx+5,y0,bld.GLASS[2]); c.r(cx-4,y0+2,cx+5,y1,rgb('1c6448'))
        for a in(cx-3,cx+2):
            for b in(y0+3,y0+8): c.r(a,b,a+2,b+2,rgb('2c8c64'))
        c.d(cx+5,y0+7,rgb('ffd83c'))
    bld.wooddoor=wooddoor
    def chimney(c,x,y):
        c.box(x,y+2,x+8,y+15,W[2]); tex(c,x+1,y+3,x+7,y+14); c.r(x,y+2,x+8,y+4,OUT); c.r(x+1,y+3,x+7,y+3,bld.WOOD[2])
        for a in(x+1,x+5): c.r(a,y,a+2,y+2,OUT); c.d(a+1,y+1,rgb('d07048'))
    bld.chimney=chimney
# ---- F 近未来 ----
def future():
    CY=rgb('40f0f0'); setp('CREAM',pal('8c9cb4 c4d0e0 e8eef6 ffffff')); setp('WOOD',pal('38465c 5c6c84 90a2ba c8d6e6')); setp('GLASS',pal('0c2c4c 145880 1c8cb4 84f4ff')); setp('STONE',pal('38465c 6c7c94 a4b4c8 dce6f0'))
    for k,v in dict(red='a01c3c d02c50 f04868 ff7c90 ffc0c8',blue='1040a0 1c60d0 3488f4 6cb0ff b8dcff',slate='2c3c6c 40548c 5c74b0 8098d0 b8ccf4',green='087058 0c9874 20c494 60e4b8 b0ffe0').items(): bld.ROOF[k][:]=pal(v)
    def roof(c,x0,x1,y0,y1,inset,R,tex):   # ひらたい屋根：白い船体＋光る帯
        t=y0+round((y1-y0)*.38); r=(y1-t)//2+1
        for y in range(t,y1+1):
            k=max(0,r-(y-t)) ; a=x0+round(k*k/r) ; b=x0+x1-a
            for x in range(a,b+1):
                e=x==a or x==b or y in(t,y1) or (y<=t+r and (x<=x0+round((r-(y-1-t))**2/r)-1 or x>=x1-round((r-(y-1-t))**2/r)+1) and y>t)
                q=(y-t)/(y1-t); D=R[0][0]<40 and R[2][0]<70 and R is bld.ROOF['black']
                hull=[rgb('24242e'),rgb('34343f'),rgb('4c4c5a')] if D else [bld.CREAM[1],bld.CREAM[2],bld.CREAM[3]]
                c.d(x,y,OUT if e else hull[2] if q<.25 else R[2] if .45<q<.75 else R[4] if .4<q<=.45 else hull[1] if q<=.45 else hull[0])
        for x in range(x0+14,x1-10,24): c.r(x,t+1,x,t+round((y1-t)*.4),bld.CREAM[0] if R is not bld.ROOF['black'] else OUT)
        c.r(x0+1,y1-1,x1-1,y1-1,CY)
        m=x0+12; c.r(m,max(0,t-9),m,t,OUT); c.r(m+1,max(0,t-8),m+1,t,bld.STONE[2]); c.r(m-1,max(0,t-10),m+2,max(0,t-8),R[3])
    bld.roof=roof
    def gable(c,cx,y0,half,R,W,flat=0):   # 半円のガラスドーム
        h=half; b=y0+h; hh=round(h*.8)
        for y in range(b-hh,b+3):
            t=min(1,max(0,(b-y)/hh)); w=half*math.sqrt(max(0.03,1-t*t))
            for x in range(math.ceil(cx+.5-w),math.floor(cx+.5+w)+1):
                q=math.hypot((x-cx-.5)/half,t); k=(1-q)*half
                c.d(x,y,OUT if k<1.2 or y==b+2 else R[3] if k<3 else R[1] if k<4 else W[2] if y<b+1 else CY)
    bld.gable=gable
    def window(c,x0,y0,x1,y1,F,G,mull=(),cross=False):
        c.r(x0-1,y0-1,x1+1,y1+1,OUT)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1): c.d(x,y,G[1] if (y-y0)<(y1-y0)*.45 else G[0] if G is not bld.NIGHT else G[1])
        c.r(x0,y0,x1,y0,G[3]); c.r(x0,y1,x1,y1,CY)
        for x in(x0-1,x1+1):
            for y in(y0-1,y1+1): c.d(x,y,bld.CREAM[2] if G is not bld.NIGHT else bld.DARK[2])
    bld.window=window
    def gdoor(c,cx,y0,y1,half,G,F=OUT):
        c.r(cx-half-1,y0-2,cx+2+half,y1,OUT); c.r(cx-half,y0-1,cx+1+half,y1,CY); c.r(cx-half+1,y0,cx+half,y1,OUT)
        c.r(cx-half+2,y0+1,cx-1,y1,G[1]); c.r(cx+2,y0+1,cx+half-1,y1,G[1])
        for y in range(y0+1,y1+1): 
            for s in(cx-half+2+(y1-y)//2,cx+2+(y1-y)//2):
                if s<cx-1 or cx+2<=s<cx+half-1: c.d(s,y,G[3])
    bld.gdoor=gdoor; bld.wooddoor=lambda c,cx,y0,y1,fr:gdoor(c,cx,y0-1,y1,6,bld.GLASS)
    bld.chimney=lambda c,x,y:None
    def bush(c,x,y,r=4):
        c.r(x-3,y+1,x+3,y+4,OUT); c.r(x-2,y+2,x+2,y+3,bld.CREAM[2]); c.r(x-2,y+3,x+2,y+3,CY)
        c.r(x-2,y-3,x+2,y+1,GREEN[0]); c.r(x-1,y-4,x+1,y-4,GREEN[0]); c.r(x-1,y-3,x+1,y,GREEN[2]); c.d(x-1,y-3,GREEN[3]); c.d(x,y-2,GREEN[3])
    bld.bush=bush
TH=dict(C=wafu,D=pop,E=brick,F=future)
def build(T,repo):
    reset(); TH[T](); b=bld.build('A',repo)
    if T=='E':
        for n,im in b.items():
            if n=='golfguts': continue
            c=C(im.width,im.height); c.im=im; c.p=im.load(); old=im.copy(); bld.tex(c,0,0,im.width-1,im.height-1)
            if n=='shop':
                q=old.load()
                for y in range(10,20):
                    for x in range(30,50): c.p[x,y]=bld.WOOD[3] if q[x,y]==bld.CREAM[2] else q[x,y]
    if T=='F':
        q=b['clubhouse'].load()
        for y in range(12,26):
            for x,k in((103,bld.STONE[3]),(104,OUT)):
                if q[x,y][3]==0: q[x,y]=k
    if T=='C':
        for n,ps in dict(shop=((25,32),(50,32)),heal=((25,31),(50,31)),lab=((58,86),(113,86)),golfguts=((59,88),(112,88)),clubhouse=((82,88),(121,88))).items():
            im=b[n]; c=C(im.width,im.height); c.im=im; c.p=im.load()
            for x,y in ps: lantern(c,x,y)
    return b
