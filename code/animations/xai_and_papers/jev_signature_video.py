import sys; sys.path.insert(0,'/home/claude/xai')
from common import *
import numpy as np
W,H=1664,520
WH=(255,255,255)
def thumb(f,w):
    im=Image.open(f).convert('RGB'); im=im.resize((w,int(im.size[1]*w/im.size[0])),Image.LANCZOS)
    return im.point(lambda v: v if v<200 else 255)
REF=thumb('ref.png',210); QRY=thumb('query.png',210)
def sigs(im,d,x,y,a):
    if a<0.5: return
    for k,(t_,lab) in enumerate([(REF,'reference'),(QRY,'query')]):
        xx=x+k*232
        d.rounded_rectangle((xx-4,y-4,xx+214,y+t_.size[1]+4),6,outline=LINE,width=2)
        im.paste(t_,(xx,y)); d.text((xx+105,y+t_.size[1]+8),lab,font=F(15,"Medium"),fill=GREY,anchor='ma')
def mix(c,p,bg=WH): return tuple(int(bg[k]+(c[k]-bg[k])*p) for k in range(3))
def panel(d,x0,x1,title,col):
    d.rounded_rectangle((x0,0,x1,H-1),18,fill=WH,outline=LINE,width=2)
    d.text((x0+22,18),title,font=MONO(19),fill=col)
def frame(t):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    # Panel 1: LLM judge
    A0,A1=0,520
    panel(d,A0,A1,"LLM JUDGE · WRITES TEXT",GREY)
    d.rounded_rectangle((A0+22,54,A1-22,98),10,fill=(237,232,221))
    d.text((A0+36,76),"Same writer? Explain, then decide.",font=F(20,"SemiBold"),fill=INK,anchor='lm')
    sigs(im,d,A0+36,112,1)
    n=int(np.clip((t-0.4)/0.3,0,6))
    rng=np.random.default_rng(1); widths=rng.integers(260,440,6)
    for i in range(n):
        y=196+i*22; d.rounded_rectangle((A0+36,y,A0+36+widths[i],y+10),5,fill=(214,210,200))
    p=ease((t-2.8)/0.4)
    if p>0:
        d.text((A0+36,340),"“…strokes flow naturally: GENUINE.”",font=F(21,"SemiBold"),fill=mix(INK,p))
        d.text((A0+36,378),"Confidence?",font=F(21,"Bold"),fill=mix(RED,p))
        d.text((A0+176,380),"hidden, or a stated 0/1",font=F(19,"Medium"),fill=mix(GREY,p))
    q=ease((t-3.4)/0.4)
    if q>0:
        d.line((A0+22,428,A1-22,428),fill=mix(LINE,q),width=2)
        d.text((A0+36,446),"$12.18 per 1,000",font=F(24,"Bold"),fill=mix(INK,q))
        d.text((A0+36,480),"median 1.89 s each (GPT-6)",font=F(18,"Medium"),fill=mix(GREY,q))
    # Panel 2: JEV
    B0,B1=544,1080
    a=ease((t-3.9)/0.4)
    if a>0:
        panel(d,B0,B1,"JEV · PICKS FROM TYPED CHOICES",mix(BLUE,a))
        d.rounded_rectangle((B0+22,54,B1-22,98),10,fill=mix((237,232,221),a))
        d.text((B0+36,76),"Same writer?  {genuine, forged}",font=F(20,"SemiBold"),fill=mix(INK,a),anchor='lm')
        sigs(im,d,B0+36,112,a)
        g=ease((t-4.4)/0.8)
        for i,(lab,v,c) in enumerate([("genuine",0.58,BLUE),("forged",0.42,RED)]):
            y=206+i*52
            d.text((B0+36,y+17),lab,font=F(21,"Bold"),fill=mix(INK,a),anchor='lm')
            d.rounded_rectangle((B0+136,y,B0+136+320,y+34),8,fill=mix((240,238,232),a))
            d.rounded_rectangle((B0+136,y,B0+136+max(4,320*v*g),y+34),8,fill=mix(c,a))
            if g>0.9: d.text((B0+466,y+17),f"{v:.2f}",font=F(24,"Bold"),fill=c,anchor='lm')
        r=ease((t-5.4)/0.4)
        if r>0:
            d.text((B0+36,322),"A probability for each label, no text.",font=F(21,"SemiBold"),fill=mix(INK,r))
            d.text((B0+36,354),"q = 0.58: the judge is NOT sure.",font=F(21,"Bold"),fill=mix(AMBER,r))
        q=ease((t-5.9)/0.4)
        if q>0:
            d.line((B0+22,428,B1-22,428),fill=mix(LINE,q),width=2)
            d.text((B0+36,446),"$0.044 per 1,000",font=F(24,"Bold"),fill=mix(GREEN,q))
            d.text((B0+36,480),"median 0.15 s · 0.36% of the cost",font=F(18,"Medium"),fill=mix(GREY,q))
    # Panel 3: cascade
    C0,C1=1104,1664
    a=ease((t-6.5)/0.4)
    if a>0:
        panel(d,C0,C1,"ACCEPT IF SURE · ESCALATE IF NOT",mix(RED,a))
        gx,gy=C0+120,158
        d.rounded_rectangle((C0+22,gy-34,C0+100,gy+34),12,fill=mix(BLUE,a)); d.text((C0+61,gy),"JEV",font=F(24,"Bold"),fill=WH,anchor='mm')
        d.polygon([(gx+40,gy-44),(gx+130,gy),(gx+40,gy+44),(gx-10,gy)],fill=mix((237,232,221),a))
        d.text((gx+55,gy),"q ≥ 0.9?",font=F(19,"Bold"),fill=mix(INK,a),anchor='mm')
        b=ease((t-7.0)/0.5)
        arrow(d,gx+130,gy,gx+190,gy-70,b,col=GREEN,w=4); arrow(d,gx+130,gy,gx+190,gy+70,b,col=AMBER,w=4)
        if b>0.9:
            d.rounded_rectangle((gx+196,gy-100,C1-22,gy-40),12,fill=mix(GREEN,0.35)); d.text((gx+210,gy-70),"yes: accept it",font=F(19,"Bold"),fill=WH,anchor='lm')
            d.rounded_rectangle((gx+196,gy+40,C1-22,gy+100),12,fill=AMBER); d.text((gx+210,gy+70),"no: forensic expert",font=F(19,"Bold"),fill=WH,anchor='lm')
        e=ease((t-7.5)/0.4)
        if e>0:
            d.text((C0+30,gy+124),"0.58 < 0.9 → this signature goes to a person",font=F(18,"Bold"),fill=mix(AMBER,e))
        c=ease((t-8.2)/0.5)
        if c>0:
            y=318
            d.text((C0+30,y),"Paper’s result, 1,610 held-out pairs",font=F(19,"Medium"),fill=mix(GREY,c))
            d.text((C0+30,y+28),"93.4%",font=F(44,"Bold"),fill=mix(RED,c))
            d.text((C0+180,y+46),"vs GPT-6 alone 92.5%",font=F(21,"SemiBold"),fill=mix(INK,c))
            d.line((C0+22,428,C1-22,428),fill=mix(LINE,c),width=2)
            d.text((C0+30,446),"only 31.5% escalated",font=F(24,"Bold"),fill=mix(INK,c))
            d.text((C0+30,480),"at 41.4% of GPT-6’s cost",font=F(18,"Medium"),fill=mix(GREY,c))
    return im
if len(sys.argv)>1: frame(float(sys.argv[1])).save('j.png')
else: render(frame,W,H,10,"jev2",9.8)
