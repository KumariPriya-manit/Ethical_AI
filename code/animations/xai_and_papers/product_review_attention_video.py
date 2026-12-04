import sys; sys.path.insert(0,'/home/claude/xai')
from common import *
import numpy as np
W,H=1150,520
IMG=Image.open('iron.png').convert('RGB').resize((224,224),Image.LANCZOS)
a=np.asarray(IMG).astype(float); R,G,B=a[...,0],a[...,1],a[...,2]
ironish=((B>=R-8)|((R>200)&(G>200)&(B>200)&(abs(R-B)<25))).astype(float)
wins=[(r,c) for r in range(6) for c in range(6)]
frac=np.array([ironish[r*32:r*32+64,c*32:c*32+64].mean() for r,c in wins])
alpha=np.exp(12*frac); alpha/=alpha.sum()
S=396; sc=S/224
BIG=IMG.resize((S,S),Image.LANCZOS)
cm=plt=None
def heat(v):  # 0..1 -> red overlay alpha
    return int(200*v)
def mix(c,p,bg=(255,255,255)): return tuple(int(bg[k]+(c[k]-bg[k])*p) for k in range(3))
X0,Y0=20,58
def frame(t):
    im=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,W-2,H-2),18,outline=LINE,width=2)
    d.text((20,16),"LOWER-LEVEL MODEL: READ THE PHOTO WINDOW BY WINDOW",font=MONO(18),fill=RED)
    base=BIG.copy()
    # phase 1: sliding window 0..4.5s
    T1=4.5
    if t>=T1:
        q=ease((t-T1)/1.0)
        ov=Image.new('RGBA',(S,S),(0,0,0,0)); od=ImageDraw.Draw(ov)
        acc=np.zeros((224,224))
        for (r,c),al in zip(wins,alpha): acc[r*32:r*32+64,c*32:c*32+64]+=al
        acc/=acc.max()
        hm=Image.fromarray((acc*255).astype(np.uint8)).resize((S,S),Image.BILINEAR)
        red=Image.new('RGBA',(S,S),(198,40,40,0)); red.putalpha(hm.point(lambda v:int(v*0.62*q)))
        base=base.convert('RGBA'); base.alpha_composite(red); base=base.convert('RGB')
    im.paste(base,(X0,Y0))
    if t<T1+0.3:
        k=min(35,int(t/T1*36))
        r,c=wins[k]; x=X0+c*32*sc; y=Y0+r*32*sc
        d.rectangle((x,y,x+64*sc,y+64*sc),outline=RED,width=4)
        d.text((X0,Y0+S+12),f"window {k+1} of 36   (64×64 px, stride 32)",font=F(19,"SemiBold"),fill=INK)
    else:
        d.text((X0,Y0+S+12),"illustrative α: red = more attention",font=F(19,"SemiBold"),fill=RED)
    # right side
    RX=480
    p=ease((t-0.3)/0.5)
    d.text((RX,70),"1  Higher level: which product?",font=F(22,"Bold"),fill=mix(INK,p))
    d.rounded_rectangle((RX,106,RX+640,150),10,fill=mix((237,232,221),p))
    d.text((RX+16,128),"clothes iron  →  call the iron’s own score model",font=F(19,"SemiBold"),fill=mix(INK,p),anchor='lm')
    p=ease((t-1.2)/0.5)
    d.text((RX,178),"2  Lower level: features of each window",font=F(22,"Bold"),fill=mix(INK,p))
    d.text((RX,212),"ResNet50V2 → x<t'> → bidirectional GRU → a<t'>",font=F(19,"Medium"),fill=mix(GREY,p))
    p=ease((t-4.6)/0.5)
    d.text((RX,256),"3  Attention picks the windows that matter",font=F(22,"Bold"),fill=mix(INK,p))
    d.text((RX,292),"c<t> = Σ α<t,t'> · a<t'> ,    Σ α = 1",font=F(24,"SemiBold"),fill=mix(BLUE,p))
    p=ease((t-5.6)/0.5)
    if p>0:
        d.text((RX,340),"4  Review score 1–5 from the decoder",font=F(22,"Bold"),fill=mix(INK,p))
        vals=[0.04,0.06,0.18,0.47,0.25]
        for i,v in enumerate(vals):
            x=RX+i*120; hh=int(110*v/0.5*ease((t-5.9)/0.7))
            col=BLUE if i==3 else (190,194,204)
            d.rectangle((x+20,480-hh,x+80,480),fill=col)
            d.text((x+50,486),str(i+1),font=F(18,"Bold"),fill=INK,anchor='ma')
        d.text((RX+640,345),"illustrative numbers",font=F(15,"Medium"),fill=GREY,anchor='ra')
    return im
if len(sys.argv)>1: frame(float(sys.argv[1])).save('a.png')
else: render(frame,W,H,8,"att",7.8)
