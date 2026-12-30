"""町の建物の部品（ふち線・屋根・かべ・まど・とびら・階段・しげみ）と、7種の組み立て。
   テイストごとの差しかえは taste.py、取り込みは apply.py"""
import sys, json, math
from PIL import Image
OUT=(28,24,36,255)
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))+(255,)
# 屋根：[目地, 影, 中, 明, ハイライト]
ROOF={k:[rgb(x) for x in v.split()] for k,v in {
 'red':'8e2320 b0302a d8402f ee5a40 ff8468','blue':'23508e 2f68b0 3f86d4 5aa2ea 90c8fa',
 'black':'17171c 24242b 34343d 464651 666674','slate':'3c4a66 50607e 6a7c9c 8496b4 aebcd2',
 'green':'1c5a3c 26744c 339262 4cb07a 86d6a0','brown':'5c3420 77452a 98603a b47a4c d6a272',
 'navy':'1c2c54 26406e 34548a 4a6ca4 7c9ccc'}.items()}
CREAM=[rgb(x) for x in 'd2b48c ecd8b0 fdf0d6 fff8ea'.split()]
WHITE=[rgb(x) for x in 'a8b0be ccd2dc eef0f4 ffffff'.split()]
DARK=[rgb(x) for x in '16161a 202026 2c2c34 3c3c46'.split()]
WOOD=[rgb(x) for x in '4a2812 74401c 9a5a2a c07c3e'.split()]
STONE=[rgb(x) for x in '5a5c68 82848e aeb0b8 d4d6da'.split()]
GLASS=[rgb(x) for x in '1a4c94 2a86dc 4cb0f6 b4e6ff'.split()]
NIGHT=[rgb(x) for x in '14203e 1e3866 2e548e 7ca4d8'.split()]
GREEN=[rgb(x) for x in '0e4a30 1a8038 34ac3c 7cdc48'.split()]
W1=(255,255,255,255)
class C:
    def __init__(s,w,h): s.w,s.h=w,h; s.im=Image.new('RGBA',(w,h),(0,0,0,0)); s.p=s.im.load()
    def d(s,x,y,c):
        if 0<=x<s.w and 0<=y<s.h: s.p[x,y]=c
    def r(s,x0,y0,x1,y1,c):
        for y in range(y0,y1+1):
            for x in range(x0,x1+1): s.d(x,y,c)
    def box(s,x0,y0,x1,y1,f,o=OUT): s.r(x0,y0,x1,y1,o); s.r(x0+1,y0+1,x1-1,y1-1,f)
    def stamp(s,im,x,y): s.im.alpha_composite(im,(x,y)); s.p=s.im.load()

def roof(c,x0,x1,y0,y1,inset,R,tex):
    """寄せ棟：左右の面は一段暗い。段ごとに 目地→ハイライト。tex: tile（かわら）/ seam（金属のたてすじ）"""
    n=y1-y0
    def L(y): return x0+max(0,round(inset*(1-(y-y0)/(n*0.62))))   # 上ほど狭い、下はまっすぐ
    side=max(4,inset)
    for y in range(y0,y1+1):
        a=L(y); b=x0+x1-a
        for x in range(a,b+1):
            edge=x==a or x==b or y==y0 or y==y1 or (y<y1 and (x<L(y-1) or x>x0+x1-L(y-1)))
            sd = x<x0+side or x>x1-side
            v=y-y0-1; k=v%5; row=v//5
            if edge: col=OUT
            elif x in(x0+side,x1-side): col=R[0]
            elif tex=='tile':
                j=(x+row*6+(row*row*3)%5)%13==0
                if k==4: col=R[0] if not sd else R[0]
                elif j: col=R[1] if not sd else R[0]
                elif k==0: col=R[4] if not sd and row==0 else (R[3] if not sd else R[2])
                elif k==3: col=R[1]
                else: col=R[2] if not sd else R[1]
                if not sd and k==1 and (x*7+row*5)%31<4: col=R[3]
            else:
                j=(x-(x0+x1)//2)%6
                col=R[0] if j==0 else R[3] if j==1 else R[2]
                if v==0: col=R[4]
                if y>=y1-3: col=R[1] if j else R[0]
                if sd: col=R[1] if j else R[0]
            c.d(x,y,col)
def gable(c,cx,y0,half,R,wall,flat=0):
    """正面の三角屋根。cx は中心の左の列（幅は偶数）"""
    h=half-flat
    for i in range(h+1):
        y=y0+i; l=cx-i-flat; r=cx+1+i+flat
        for x in range(l,r+1):
            q=min(x-l,r-x)
            c.d(x,y,OUT if q==0 or i==0 else R[4] if q==1 and x<=cx else R[3] if q<=1 else R[2] if q<=2 else R[1] if q==3 else R[0] if q==4 else (wall[1] if q<=6 else wall[2]))
    # 軒先
    for x0,x1 in((cx-half,cx-half+4),(cx+1+half-4,cx+1+half)):
        c.r(x0,y0+h+1,x1,y0+h+2,OUT); c.r(x0+1,y0+h+1,x1-1,y0+h+1,R[1])
def wall(c,x0,x1,y0,y1,W,post,base,step=0):
    c.r(x0,y0,x1,y1,OUT); c.r(x0+1,y0,x1-1,y1-1,W[2]); c.r(x0+1,y0,x1-1,y0+1,W[0]); c.r(x0+1,y0+2,x1-1,y0+2,W[1])
    if base: 
        c.r(x0+1,y1-4,x1-1,y1-1,base[1]); c.r(x0+1,y1-4,x1-1,y1-4,base[2])
        for x in range(x0+4,x1,7): c.r(x,y1-3,x,y1-1,base[0])
    if post:
        for a in (x0+1,x1-4): pillar(c,a,y0,y1-1,post)
def pillar(c,x,y0,y1,P):
    c.r(x,y0,x+3,y1,P[2]); c.r(x,y0,x,y1,P[3]); c.r(x+3,y0,x+3,y1,P[0]); c.r(x,y0,x+3,y0+1,P[1])
def glass(c,x0,y0,x1,y1,G):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            t=(x-x0+(y-y0))%11
            c.d(x,y,G[1] if y==y0 or t>5 else G[2])
            if t==3 and (y-y0)<max(3,(y1-y0)): c.d(x,y,G[3])
def window(c,x0,y0,x1,y1,F,G,mull=(),cross=False):
    c.r(x0-1,y0-1,x1+1,y1+1,F); glass(c,x0,y0,x1,y1,G)
    for m in mull: c.r(m,y0,m,y1,F)
    if cross: c.r(x0,(y0+y1)//2+0,x1,(y0+y1)//2,G[0]); c.r((x0+x1)//2,y0,(x0+x1)//2,y1,G[0])
    c.r(x0-1,y1+2,x1+1,y1+2,F if G is NIGHT else STONE[2] if F==OUT else WOOD[3])
def wooddoor(c,cx,y0,y1,fr):
    c.r(cx-6,y0-2,cx+7,y1,fr); c.r(cx-4,y0,cx+5,y1,WOOD[2])
    for x in(cx-2,cx+1,cx+3): c.r(x,y0,x,y1,WOOD[1])
    c.r(cx-4,y0,cx+5,y0,WOOD[1]); c.r(cx-4,y0+1,cx-4,y1,WOOD[3]); c.r(cx+4,y0+5,cx+4,y0+6,rgb('ffd83c'))
def gdoor(c,cx,y0,y1,half,G,F=OUT):
    c.r(cx-half,y0-1,cx+1+half,y1,F); glass(c,cx-half+1,y0,cx-1,y1,G); glass(c,cx+2,y0,cx+half,y1,G)
    m=(y0+y1)//2+1; c.r(cx-2,m-1,cx-2,m+1,W1); c.r(cx+3,m-1,cx+3,m+1,W1)
def steps(c,cx,y0,half,n=3):
    a,b=cx-half-1,cx+half+2
    c.r(a,y0,b,y0+n*2,OUT)
    for i in range(n):
        c.r(a+1,y0+i*2,b-1,y0+i*2,STONE[3]); c.r(a+1,y0+i*2+1,b-1,y0+i*2+1,STONE[1])
def bush(c,x,y,r=4):
    for j in range(-r,r+1):
        for i in range(-r,r+1):
            q=i*i+j*j
            if q>r*r+r*0.6: continue
            e=q>(r-1)*(r-1)+(r-1)*0.6; s=(i+1)**2+(j+1.5)**2
            c.d(x+i,y+j,GREEN[0] if e else GREEN[3] if s<r*0.7 else GREEN[2] if s<r*r*0.55 else GREEN[1])
def planter(c,x0,x1,y):   # 四角い植えこみ
    c.box(x0,y-7,x1,y,GREEN[2],GREEN[0])
    for x in range(x0+1,x1): c.d(x,y-6,GREEN[3] if x%3 else GREEN[2]); c.d(x,y-2,GREEN[1]); c.d(x,y-1,GREEN[1]); c.d(x,y-4,GREEN[1] if x%4==1 else GREEN[2])
def greens(c,l,r,y,T):
    if T=='A':
        bush(c,l+3,y-6,3); bush(c,r-3,y-6,3); bush(c,l+6,y-4,4); bush(c,r-6,y-4,4); bush(c,l+14,y-3,3); bush(c,r-14,y-3,3)
    else: planter(c,l+4,l+17,y); planter(c,r-17,r-4,y)
def awning(c,x0,x1,y0,h,col):
    c.r(x0,y0,x1,y0+h,OUT)
    for x in range(x0+1,x1):
        i=(x-x0-1)//4; q=(x-x0-1)%4; w=i%2==0; a=col[3] if w else W1; b=col[2] if w else rgb('d8dce6')
        c.r(x,y0+1,x,y0+h-1,a); c.d(x,y0+1,col[4] if w else W1); c.d(x,y0+h-1,b)
        c.d(x,y0+h,OUT if q in(0,3) else b); 
        if q in(1,2): c.d(x,y0+h+1,OUT)
def chimney(c,x,y):
    c.box(x,y,x+8,y+12,STONE[1]); c.r(x+1,y+1,x+7,y+4,STONE[3]); c.r(x+2,y+2,x+6,y+3,OUT)
    for i,yy in enumerate((y+6,y+9)): c.r(x+1,yy,x+7,yy,STONE[2]); c.d(x+3+i*2,yy+1,STONE[0]); c.d(x+3+i*2,yy+2,STONE[0])
def ball(c,cx,cy,r,o=OUT):
    for j in range(-r,r+1):
        for i in range(-r,r+1):
            q=i*i+j*j
            if q>r*r+r*0.5: continue
            e=q>(r-1)**2+(r-1)*0.5
            c.d(cx+i,cy+j,o if e else rgb('c4d8f0') if (i+j)>r*0.7 or ((i%3==0)and((j+(i//3))%3==0)) else W1)
def bottle(c,x,y,col): c.r(x,y-3,x+2,y,col); c.d(x+1,y-4,W1); c.d(x,y-2,W1)
def dish(c,x,y):
    pts=[]
    for j in range(-10,11):
        for i in range(-10,11):
            u=(i+j)/1.414; v=(i-j)/1.414
            q=(u/10)**2+(v/7)**2
            if q<=1: c.d(x+i,y+j,OUT if q>0.8 else STONE[3] if v>-1 else STONE[2])
    c.r(x-1,y-1,x+1,y+1,STONE[1]); 
    for k in range(6): c.d(x+k,y-k,OUT); c.d(x+k+1,y-k,STONE[1])
    c.d(x+6,y-6,rgb('e83434')); c.d(x+7,y-6,rgb('e83434'));c.d(x+6,y-7,rgb('e83434')); c.d(x+7,y-7,rgb('ff8468'))
    c.box(x-3,y+9,x+3,y+14,STONE[2])
def flag(c,x,y,h,col):
    c.r(x,y,x,y+h,STONE[3]); c.r(x+1,y,x+1,y+h,OUT)
    for i in range(9): c.r(x+2+i,y+1+i//4,x+2+i,y+7-i//4,col[3] if i%5<3 else col[2]); c.d(x+2+i,y+i//4,OUT); c.d(x+2+i,y+8-i//4,OUT)

class Kit:
    def __init__(k,T,repo):
        k.T=T; k.tex='tile' if T=='A' else 'seam'
        k.W=CREAM if T=='A' else WHITE; k.post=WOOD if T=='A' else None; k.F=WOOD[0] if T=='A' else OUT
        k.base=None if T=='A' else STONE
        t=Image.open(repo+'/assets/src/tiles_before_brick.png').convert('RGBA')   # ロゴと G マークは元の絵から取る
        logo=t.crop((176+53,48,176+123,60)); q=logo.load(); L=Image.new('RGBA',logo.size,(0,0,0,0)); m=L.load()
        for y in range(logo.height):
            for x in range(logo.width):
                if min(q[x,y][:3])>120: m[x,y]=q[x,y]
        k.logo=L.crop(L.getbbox())
        g=t.crop((30,112+12,50,112+30)); m=g.load(); cx,cy=9.5,8.8
        for y in range(g.height):
            for x in range(g.width):
                if (x-cx)**2+(y-cy)**2>93: m[x,y]=(0,0,0,0)
        k.g=g
        n=g.copy(); m=n.load()
        for y in range(n.height):
            for x in range(n.width):
                r_,g_,b_,a=m[x,y]
                if a and r_>g_+50: m[x,y]=(38,64,110,255) if r_<245 else (74,108,164,255)
        k.gn=n
    def small(k): 
        return C(80,48)
    def house(k,col):
        c=k.small(); R=ROOF[col]; T=k.T
        wall(c,11,68,24,43,k.W,k.post,k.base)
        if T=='A':
            roof(c,10,69,2,26,5,R,k.tex); chimney(c,53,0)
            c.r(29,29,50,42,k.W[2]); pillar(c,29,27,42,WOOD); pillar(c,47,27,42,WOOD)
            gable(c,39,13,12,R,k.W)
        else:
            roof(c,8,71,5,25,3,R,k.tex); chimney(c,53,0)
            c.r(28,18,51,42,OUT); c.r(29,19,50,42,k.W[2]); c.r(26,16,53,20,OUT); c.r(27,17,52,18,R[3]); c.r(27,19,52,19,R[1])
            c.box(37,22,42,26,GLASS[2])
        wooddoor(c,39,30,41,k.F)
        for x in(18,55): window(c,x,31,x+6,36,k.F,GLASS,cross=T=='A',mull=() if T=='A' else(x+3,))
        steps(c,39,42,8,2); c.r(30,47,49,47,OUT) if 0 else None
        greens(c,8,71,46,T); return c.im
    def shop(k):
        c=k.small(); R=ROOF['blue']; T=k.T
        wall(c,11,68,24,43,k.W,k.post,k.base)
        roof(c,10 if T=='A' else 8,69 if T=='A' else 71,2 if T=='A' else 5,24,5 if T=='A' else 3,R,k.tex)
        # 商品が見える大きなまど
        for a,b in((17,30),(49,62)):
            window(c,a,33,b,39,k.F,GLASS); c.r(a,39,b,39,WOOD[2])
        for x in(18,22): c.r(x,36,x+2,38,W1); c.d(x+2,38,rgb('c4d8f0'))
        bottle(c,26,38,rgb('f0503c')); bottle(c,51,38,rgb('58c850')); bottle(c,55,38,rgb('f0b428')); c.r(59,36,61,38,W1); c.d(61,38,rgb('c4d8f0'))
        gdoor(c,39,33,42,6,GLASS,k.F)
        awning(c,12,67,24,5,R)
        # 看板：ガッツボール
        c.box(28,8,51,21,WOOD[2]); c.r(29,9,50,9,WOOD[3]); c.r(29,20,50,20,WOOD[1])
        c.box(30,10,49,19,CREAM[2],WOOD[1])
        ball(c,35,15,4)
        c.r(43,11,43,18,OUT); c.r(44,11,47,11,rgb('e83434')); c.r(44,12,48,13,rgb('e83434')); c.r(44,14,46,14,rgb('b0302a')); c.r(41,18,46,18,GREEN[1])
        steps(c,39,43,7,2)
        if T=='A':
            for x in(12,67): bush(c,x,43,4)
        else: planter(c,10,17,47); planter(c,62,69,47)
        return c.im
    def heal(k):
        c=k.small(); T=k.T; R=ROOF['red']
        wall(c,11,68,24,43,k.W,k.post,k.base)
        # ゴルフボールの丸屋根（いまの目印を残す）
        for y in range(0,20):
            t=(19-y)/19; hw=int(29*math.sqrt(max(0,1-(t*0.985)**2.4)))+1
            for x in range(39-hw,41+hw):
                e=x in(39-hw,40+hw) or y==0
                e=e or (x<39-pw or x>40+pw)
                q=(x-39.5)/hw
                col=OUT if e else rgb('c4dcf6') if q>0.72 or q<-0.9 else rgb('e4f0fe') if q>0.45 or y>16 else W1
                row=(y+3)//6; dx=(x+(row%2)*6)%12; dy=(y+3)%6
                if not e and dx<5 and 1<=dy<=4 and not(dy in(1,4) and dx in(0,4)): col=rgb('a8caf0') if dy<3 else rgb('c4dcf8')
                c.d(x,y,col)
            pw=hw
        c.r(8,18,71,26,OUT); c.r(9,19,70,19,R[4]); c.r(9,20,70,23,R[2]); c.r(9,24,70,25,R[1])
        for x in(18,55): window(c,x,31,x+6,36,k.F,GLASS,cross=T=='A',mull=() if T=='A' else(x+3,))
        gdoor(c,39,33,42,8,GLASS,k.F)
        c.box(28,28,51,32,R[2]); c.r(29,29,50,29,R[4])
        c.stamp(k.g,30,11)
        steps(c,39,42,9,2); greens(c,8,71,46,T); return c.im
    def lab(k):
        c=C(176,112); T=k.T; R=ROOF['slate']; F=k.F
        for a,b in((5,72),(103,170)):
            wall(c,a,b,48,102,k.W,k.post,STONE); 
            c.r(a+1,74,b-1,77,(WOOD if T=='A' else STONE)[1]); c.r(a+1,74,b-1,74,(WOOD if T=='A' else STONE)[3]); c.r(a+1,78,b-1,78,k.W[0])
            for y in(59,83):
                for x in((13,37) if a==5 else (120,144)): window(c,x,y,x+18,y+9,F,GLASS,mull=(x+6,x+12))
        roof(c,3,86,20,53,8 if T=='A' else 3,R,k.tex); roof(c,89,172,20,53,8 if T=='A' else 3,R,k.tex)
        for x in(20,36):
            c.box(x,27,x+10,37,STONE[2]); c.r(x+1,28,x+9,29,STONE[3])
            for y in(32,34): c.r(x+2,y,x+8,y,STONE[0])
        dish(c,144,22)
        # 中央の塔
        c.r(60,30,115,103,OUT); c.r(61,30,114,102,k.W[2]); 
        if T=='A':
            for a in(61,111): pillar(c,a,40,102,WOOD)
            gable(c,87,3,32,R,k.W)
            c.r(61,38,114,39,WOOD[1]) if 0 else None
        else:
            roof(c,56,119,8,28,2,R,k.tex); c.r(61,29,114,30,k.W[0])
            for a in(61,111): pillar(c,a,29,102,STONE)
        # G マーク
        g=k.gn.resize((k.gn.width,k.gn.height),0); c.stamp(g,78,28 if T=='A' else 36)
        c.r(65,56,110,57,(WOOD if T=='A' else STONE)[1]); c.r(65,56,110,56,(WOOD if T=='A' else STONE)[3])
        window(c,68,61,107,70,F,GLASS,mull=(75,83,92,100))
        c.box(66,76,109,82,R[2]); c.r(67,77,108,77,R[4]); c.r(67,81,108,81,R[1])
        for a in(67,105): pillar(c,a,83,102,WOOD if T=='A' else STONE)
        gdoor(c,87,86,102,14,GLASS,F)
        steps(c,87,103,20,4)
        for x in(9,17,26,35,44,53):
            if T=='A': bush(c,x,101,5 if x%2 else 4); bush(c,175-x,101,5 if x%2 else 4)
        if T=='B':
            for a in(8,33): planter(c,a,a+22,103); planter(c,175-a-22,175-a,103)
        return c.im
    def guts(k):
        c=C(176,96); T=k.T; R=ROOF['black']; P=[rgb(x) for x in '1c1c22 34343c 50505c 7c7c88'.split()]
        wall(c,4,171,30,91,DARK,None,None); c.r(5,87,170,90,P[1]); c.r(5,87,170,87,P[2])
        roof(c,1,174,2 if T=='A' else 8,32,8 if T=='A' else 3,R,k.tex)
        for x in(26,140):
            c.box(x,8 if T=='A' else 12,x+13,20 if T=='A' else 22,P[2]); y=8 if T=='A' else 12; c.r(x+1,y+1,x+12,y+2,P[3])
            for q in(y+5,y+7): c.r(x+2,q,x+11,q,OUT)
        for x in(5,55,117,167): 
            pillar(c,x,33,90,P); 
        for y in(38,66):
            for a,b in((13,50),(125,162)): window(c,a,y,b,y+13,P[2],NIGHT,mull=(a+9,a+18,a+28))
        window(c,63,38,112,45,P[2],NIGHT,mull=(72,82,93,103))
        c.r(5,57,170,60,P[1]); c.r(5,57,170,57,P[3]); c.r(5,60,170,60,OUT)
        # 看板：いまのロゴをそのまま使う
        lw,lh=k.logo.size; c.box(87-lw//2-4,50,88+lw//2+4,50+lh+5,rgb('121216'),P[3]); c.stamp(k.logo,88-lw//2,53)
        c.box(66,66,109,71,P[2]); c.r(67,67,108,67,P[3])
        for a in(67,105): pillar(c,a,72,90,P)
        gdoor(c,87,74,90,14,NIGHT,P[0])
        steps(c,87,90,19,2)
        if T=='A':
            for x in(12,21,31,41,50): bush(c,x,89,4); bush(c,175-x,89,4)
        else:
            planter(c,11,30,93);planter(c,33,52,93);planter(c,123,142,93);planter(c,145,164,93)
        d=Image.new('RGBA',(176,112),(0,0,0,0)); d.paste(c.im,(0,15)); return d
    def club(k):
        c=C(208,112); T=k.T; R=ROOF['green']; F=k.F; O=16; M=103   # 13マス幅。とびらは7マス目
        B=(WOOD if T=='A' else STONE)
        wall(c,3,204,O+34,O+90,k.W,k.post,STONE)
        roof(c,0,207,O+3,O+38,9 if T=='A' else 3,R,k.tex)
        c.r(4,O+62,203,O+65,B[1]); c.r(4,O+62,203,O+62,B[3])
        for y in(45,71):
            for x in(47,140): window(c,x,O+y,x+20,O+y+10,F,GLASS,mull=(x+6,x+14))
        for cx in(23,183):
            c.r(cx-17,O+30,cx+18,O+90,OUT); c.r(cx-16,O+30,cx+17,O+89,k.W[2]); c.r(cx-16,O+86,cx+17,O+89,STONE[1]); c.r(cx-16,O+86,cx+17,O+86,STONE[2])
            for a in(cx-16,cx+14): pillar(c,a,O+34,O+85,B)
            if T=='A': gable(c,cx,O+10,21,R,k.W)
            else: roof(c,cx-20,cx+21,O+16,O+34,2,R,k.tex)
            c.r(cx-12,O+62,cx+13,O+65,B[1]); c.r(cx-12,O+62,cx+13,O+62,B[3])
            for y in(43,70): window(c,cx-8,O+y,cx+9,O+y+12,F,GLASS,mull=(cx-2,cx+3))
        c.r(M-31,O+34,M+32,O+90,OUT); c.r(M-30,O+34,M+31,O+89,k.W[2])
        if T=='A': gable(c,M,O-3,37,R,k.W)
        else: roof(c,M-35,M+36,O+0,O+34,2,R,k.tex)
        for a in(M-30,M-15,M+13,M+28): pillar(c,a,O+40,O+89,B)
        c.box(M-35,O+36,M+36,O+41,B[2]); c.r(M-34,O+37,M+35,O+37,B[3])
        for a in(M-24,M+19): window(c,a,O+46,a+6,O+56,F,GLASS); window(c,a,O+71,a+6,O+81,F,GLASS)
        window(c,M-9,O+46,M+10,O+56,F,GLASS,mull=(M-3,M+4))
        c.box(M-17,O+62,M+18,O+68,R[2]); c.r(M-16,O+63,M+17,O+63,R[4])
        gdoor(c,M,O+72,O+89,11,GLASS,F)
        ball(c,M,O+(24 if T=='A' else 18),8)
        steps(c,M,O+90,18,2)
        if T=='A':
            for x in(9,17,26,34,44,53,63): bush(c,x,O+89,4+(x%2)); bush(c,207-x,O+89,4+(x%2))
        else:
            for a in(5,27,49): planter(c,a,a+20,O+93); planter(c,207-a-20,207-a,O+93)
        flag(c,M,0 if T=='A' else 3,O-3 if T=='A' else 13,ROOF['red'])
        return c.im
def build(T,repo):
    k=Kit(T,repo); return {'lab':k.lab(),'golfguts':k.guts(),'heal':k.heal(),'shop':k.shop(),'house':k.house('red'),'house2':k.house('brown' if 0 else 'black'),'clubhouse':k.club()}
