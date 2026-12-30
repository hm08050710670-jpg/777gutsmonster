#!/usr/bin/env python3
"""町の世界観（建物・木・芝・道・小物）を描いて assets/tiles.png / tiles.json に入れる。
   使い方: python3 tools/world/apply.py [E]      （E 英国レンガ＝採用。C 和風 / D ポップ / F 近未来 も描けるが、草むら・コースの色は E だけ）
   もとの絵は assets/src/tiles_before_brick.png/json。何度実行しても同じ結果になる。
   道のふちの色は js/tiles.js の EDGE（E 用）"""
import sys, os, json
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from PIL import Image
import parts, taste, nature, lab, heal
LAB='cream'   # 研究所だけは最初の絵に近い形（lab.py）
def load(p):
    im=Image.open(p+'.png').convert('RGBA'); m=json.load(open(p+'.json'))
    return {k:im.crop((v[0],v[1],v[0]+v[2],v[1]+v[3])) for k,v in m.items()},{k:v[4] for k,v in m.items() if len(v)>4}
def ramp(stops,t):
    """明るさ t(0〜255) → 色。stops=[(明るさ,'rrggbb'),...]"""
    t=max(stops[0][0],min(stops[-1][0],t))
    for (a,ca),(b,cb) in zip(stops,stops[1:]):
        if t<=b:
            k=(t-a)/(b-a); return tuple(round(x+(y-x)*k) for x,y in zip(parts.rgb(ca)[:3],parts.rgb(cb)[:3]))
# 柄はそのまま、緑と青だけ町の色調へ移す
ROUGH=[(20,'1a3420'),(70,'2a5630'),(110,'447a38'),(160,'74a648'),(215,'b0d068')]
LAWN=[(40,'1c3c24'),(110,'3c7034'),(160,'5c9440'),(178,'6ca44c'),(215,'90bc64')]
FAIR=[(150,'60984a'),(178,'70a850'),(192,'7cb25a'),(210,'90c06a')]
GRN =[(150,'689c4c'),(180,'84b85c'),(200,'94c66a'),(225,'a8d47c')]
POND=[(20,'1c3850'),(90,'386890'),(130,'4c7ca4'),(165,'6c9cc0'),(230,'c0dcec')]
def remap(im,g,sand=None):
    im=im.copy(); p=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,gg,b,a=p[x,y]
            if not a: continue
            l=(r*3+gg*6+b)/10
            if g and gg>=r and gg>b: p[x,y]=ramp(g,l)+(a,)
            elif b>gg and b>r+20: p[x,y]=ramp(POND,l+(20 if l<120 else 0))+(a,)
    return im
def tune(k,im):
    if k.startswith(('rough','fr_','tall')): return remap(im,ROUGH)
    if k.startswith('fairway'): return remap(im,FAIR)
    if k.startswith('green'): return remap(im,GRN)
    if k.startswith(('post','lawn','bush','bridge_')): return remap(im,LAWN)
    if k.startswith('pd_'): return remap(im,None)
def main(T='E'):
    old,_=load('assets/src/tiles_before_brick'); tiles,sc=load('assets/tiles')
    tiles.update(taste.build(T,'.')); tiles.update(nature.build(T))
    if T=='E':
        tiles['lab']=lab.build(parts.Kit('A','.').gn, LAB)
        taste.reset(); tiles['heal']=heal.build(tiles['heal'], parts.Kit('A','.').g)
        for k,im in old.items():
            t=tune(k,im)
            if t: tiles[k]=t
    # 土の道（道・森。コースのカート道の柄もこれ）：前の砂の道を少し落ちついた色に
    t=old['path'].copy(); p=t.load(); b=old['path'].getpixel((0,0))
    for y in range(16):
        for x in range(16): p[x,y]=tuple(max(0,min(255,q[0]+q[1]-q[2])) for q in zip(p[x,y][:3],(220,204,160),b[:3]))+(255,)
    tiles['trail']=t
    W=384; x=y=rh=0; m={}; S=Image.new('RGBA',(W,2048),(0,0,0,0))
    for k,t in sorted(tiles.items(),key=lambda kv:(-kv[1].height,-kv[1].width)):
        if x+t.width>W: x=0; y+=rh; rh=0
        S.paste(t,(x,y)); m[k]=[x,y,t.width,t.height]+([sc[k]] if k in sc else []); x+=t.width; rh=max(rh,t.height)
    S=S.crop((0,0,W,y+rh)); S.save('assets/tiles.png'); json.dump(m,open('assets/tiles.json','w')); print(len(m),S.size)
if __name__=='__main__': main(*sys.argv[1:])
