import sys; sys.path.insert(0,'/home/claude/xai')
from common import *
import numpy as np, matplotlib
from PIL import ImageFilter
src=Image.open('im-013.png').convert('RGB'); A=np.asarray(src).astype(float)
cb=[(0,172),(239,411),(490,661),(740,912),(1021,1192)]
rb=[(0,177),(205,381),(408,585),(613,789),(816,992)]
lut=matplotlib.colormaps['jet'](np.linspace(0,1,256))[:,:3]*255
TW,TH,G=106,109,8; LX=150; TOP=30
W,H=LX+5*TW+4*G+8, TOP+5*TH+4*G+8
W+=W%2; H+=H%2
tiles={}; hot={}
for r in range(5):
    for c in range(5):
        (x0,x1),(y0,y1)=cb[c],rb[r]
        t=src.crop((x0,y0,x1+1,y1+1)); tiles[(r,c)]=t.resize((TW,TH),Image.LANCZOS)
        if r>0:
            px=A[y0:y1+1,x0:x1+1].reshape(-1,3)
            d=((px[:,None,:]-lut[None])**2).sum(2); h=(d.argmin(1)/255.).reshape(y1-y0+1,x1-x0+1)
            hs=np.asarray(Image.fromarray((h*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(float)
            yy,xx=np.mgrid[0:hs.shape[0],0:hs.shape[1]]; cy,cx=hs.shape[0]/2,hs.shape[1]/2
            hs[((xx-cx)**2+(yy-cy)**2)>(0.44*hs.shape[1])**2]=0
            iy,ix=np.unravel_index(hs.argmax(),hs.shape)
            hot[(r,c)]=(ix*TW/hs.shape[1], iy*TH/hs.shape[0])
names=['Fundus','ViT','DeiT','BEiT','CaiT']; acc=['','82.2%','85.7%','86.7%','86.9%']
stages=['negative','mild','moderate','severe','proliferative']
f20=F(20,"Bold"); f17=F(17); f16=F(16,"SemiBold")
def X(c): return LX+c*(TW+G)
def Y(r): return TOP+r*(TH+G)
def frame(t):
    im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im)
    a=ease(t/0.6)
    for c,s in enumerate(stages):
        tw=d.textlength(s,font=f16); d.text((X(c)+(TW-tw)/2,4),s,font=f16,fill=GREY+(int(255*a),))
    for r in range(5):
        p=ease((t-(0.0 if r==0 else 0.9+0.6*(r-1)))/0.5)
        if p<=0: continue
        d.text((8,Y(r)+TH/2-26),names[r],font=f20,fill=INK+(int(255*p),))
        if acc[r]: d.text((8,Y(r)+TH/2+2),acc[r]+" acc.",font=f17,fill=GREY+(int(255*p),))
        for c in range(5):
            q=ease((t-(0.0 if r==0 else 0.9+0.6*(r-1))-0.06*c)/0.4)
            if q<=0: continue
            tl=tiles[(r,c)].convert('RGBA'); tl.putalpha(int(255*q))
            im.alpha_composite(tl,(int(X(c)-12*(1-q)),Y(r)))
    d=ImageDraw.Draw(im)
    # hottest spot rings
    for r in range(1,5):
        for c in range(5):
            p=ease((t-4.0-0.08*(r+c))/0.4)
            if p<=0: continue
            x,y=hot[(r,c)]; x+=X(c); y+=Y(r); R=9+10*(1-p)
            d.ellipse((x-R,y-R,x+R,y+R),outline=(255,255,255,int(255*p)),width=5)
            d.ellipse((x-R,y-R,x+R,y+R),outline=RED+(int(255*p),),width=3)
    # negative column frame + transferred dots onto fundus
    p=ease((t-5.8)/0.6)
    if p>0:
        d.rounded_rectangle((X(0)-5,Y(0)-5,X(0)+TW+5,Y(4)+TH+5),radius=8,outline=RED+(int(255*p),),width=4)
        for r in range(1,5):
            x,y=hot[(r,0)]; x+=X(0); y+=Y(0)
            d.ellipse((x-6,y-6,x+6,y+6),fill=RED+(int(255*p),),outline=(255,255,255,int(255*p)),width=2)
            off={1:(-36,-22),2:(9,-10),3:(9,0),4:(9,-10)}[r]
            d.text((x+off[0],y+off[1]),names[r],font=F(15,"Bold"),fill=(255,255,255,int(255*p)),stroke_width=2,stroke_fill=(18,24,38,int(255*p)))
    return im
render(frame,W,H,10,'/home/claude/dr/dv',9.5)
print(W,H)
