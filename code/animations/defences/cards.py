import math, numpy as np, sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="SemiBold": ImageFont.truetype(I+f"Inter-{w}.otf",s)
PAPER=(246,243,236); CARD=(237,232,221); INK=(18,24,38); MU=(74,82,99); RD=(198,40,40); GR=(30,138,90); PK=(208,18,127); BL=(37,89,184); ORD=(166,68,26); WHITE=(255,255,255)
BLR=(214,226,245); ORR=(252,226,210)
W,H=760,560; FPS=30; T=7.0
ease=lambda u: 0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
seg=lambda t,a,b: ease((t-a)/(b-a))
def ctext(d,x,y,t,f,c): d.text((x-d.textlength(t,font=f)/2,y),t,font=f,fill=c)
def base():
    c=Image.new("RGB",(W,H),PAPER); d=ImageDraw.Draw(c); d.rounded_rectangle([0,0,W-1,H-1],40,fill=CARD); return c,d
def pill(d,cx,y,text,col,f=None):
    f=f or F(36,"Bold"); w=d.textlength(text,font=f)+44
    d.rounded_rectangle([cx-w/2,y,cx+w/2,y+60],30,fill=col); ctext(d,cx,y+9,text,f,WHITE)
def arrow(d,a,b,col,w=7):
    a=np.array(a,float); b=np.array(b,float); v=b-a; L=np.linalg.norm(v); u=v/L; n=np.array([-u[1],u[0]]); base_=b-u*22
    d.line([tuple(a),tuple(base_)],fill=col,width=w); d.polygon([tuple(b),tuple(base_+n*13),tuple(base_-n*13)],fill=col)
def plane(c,bx):  # vertical-ish boundary at x=bx (tilted)
    d=ImageDraw.Draw(c); X0,Y0,X1,Y1=30,30,730,440
    for y in range(Y0,Y1,4):
        xb=bx+(y-235)*0.25
        d.rectangle([X0,y,min(max(xb,X0),X1),y+3],fill=BLR); d.rectangle([max(xb,X0),y,X1,y+3],fill=ORR)
    return d
def card1(t):  # adversarial training
    c,d=base()
    u=seg(t,1.2,3.4); bx=330+190*u
    d=plane(c,bx)
    if u>0:
        for y in range(30,440,24): d.line([(330+(y-235)*0.25,y),(330+(y+12-235)*0.25,y+12)],fill=MU,width=3)
    d.line([(bx+(30-235)*0.25,30),(bx+(440-235)*0.25,440)],fill=INK,width=5)
    px,py,e=270,235,70
    d.rectangle([px-e,py-e,px+e,py+e],outline=PK,width=5)
    d.ellipse([px-12,py-12,px+12,py+12],fill=INK)
    corner=(px+e,py-e); crosses=corner[0]>bx+(corner[1]-235)*0.25
    d.ellipse([corner[0]-11,corner[1]-11,corner[0]+11,corner[1]+11],fill=RD if crosses else GR,outline=WHITE,width=3)
    d.text((48,40),"cat",font=F(40,"Bold"),fill=BL); d.text((640,380),"dog",font=F(40,"Bold"),fill=ORD)
    if t<1.2: pill(d,380,470,"attack crosses: wrong",RD)
    elif t<3.4: pill(d,380,470,"train on PGD examples…",INK)
    else: pill(d,380,470,"boundary moved: still right",GR)
    return c
def tile(seed,noisy):
    rng=np.random.default_rng(seed); a=np.ones((150,150,3))*np.array([214,196,170])
    yy,xx=np.mgrid[0:150,0:150]; m=((xx-75)**2/50**2+(yy-80)**2/40**2)<1; a[m]=[120,90,60]
    a[(xx-58)**2+(yy-68)**2<60]=[30,30,30]; a[(xx-92)**2+(yy-68)**2<60]=[30,30,30]
    if noisy: a+=rng.choice([-40,40],size=(150,150,3))
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
T0=tile(1,True); T1=tile(1,False)
def card2(t):  # input transforms
    c,d=base()
    c.paste(T0,(30,120)); d=ImageDraw.Draw(c)
    ctext(d,105,280,"attacked",F(32,"Bold"),MU)
    arrow(d,(190,195),(250,195),MU)
    d.rounded_rectangle([255,140,420,250],20,fill=INK); ctext(d,337,156,"denoise",F(34,"Bold"),WHITE); ctext(d,337,198,"/ JPEG",F(34,"Bold"),WHITE)
    arrow(d,(425,195),(485,195),MU)
    d.rounded_rectangle([490,140,640,250],20,fill=(70,80,100)); ctext(d,565,174,"model",F(34,"Bold"),WHITE)
    if t<3.0:
        pill(d,380,470,"filter removes noise: right",GR)
    else:
        a=seg(t,3.0,3.8)
        if a>0:
            # attacker loop arrow over the filter
            pts=[(105,110),(105,70),(337,60),(565,70),(565,130)]
            n=int(1+a*(len(pts)-1)); d.line(pts[:n+1] if n<len(pts) else pts,fill=PK,width=6)
            if a>=1: arrow(d,(565,95),(565,135),PK)
            ctext(d,337,16,"attacker differentiates through it",F(28,"Bold"),PK)
        if t>4.0: pill(d,380,470,"6 of 9 defences broken",RD)
        else: pill(d,380,470,"…then the attack adapts",INK)
    d=ImageDraw.Draw(c); ctext(d,565,300,"✓" if t<4.0 else "✗",F(80,"Bold"),GR if t<4.0 else RD)
    return c
def card3(t):  # detector
    c,d=base()
    c.paste(T0,(30,120)); d=ImageDraw.Draw(c); ctext(d,105,280,"attacked",F(32,"Bold"),MU)
    arrow(d,(190,195),(260,150),MU); arrow(d,(190,195),(260,260),MU)
    d.rounded_rectangle([265,100,460,190],20,fill=(70,80,100)); ctext(d,362,126,"model",F(34,"Bold"),WHITE)
    d.rounded_rectangle([265,220,460,310],20,fill=INK); ctext(d,362,246,"detector",F(34,"Bold"),WHITE)
    adapted=t>3.5
    col=RD if not adapted else GR
    a=0.5+0.5*math.sin(t*8) if not adapted else 1
    lc=tuple(int(CARD[i]+(col[i]-CARD[i])*a) for i in range(3))
    d.ellipse([520,215,620,315],fill=lc)
    ctext(d,570,330,"ALARM" if not adapted else "looks normal",F(32,"Bold"),RD if not adapted else GR)
    ctext(d,560,118,"wrong",F(34,"Bold"),RD)
    if t<3.0: pill(d,380,470,"detector flags the attack",GR)
    elif t<3.5: pill(d,380,470,"…attack also fools detector",INK)
    else: pill(d,380,470,"10 detectors bypassed",RD)
    return c
rng=np.random.default_rng(3); SAMP=rng.normal(0,1,(60,2))
def card4(t):  # randomized smoothing
    c,d=base(); d=plane(c,520)
    d.line([(520+(30-235)*0.25,30),(520+(440-235)*0.25,440)],fill=INK,width=5)
    px,py=300,235
    n=int(60*seg(t,0.4,2.4))
    for k in range(n):
        x,y=px+SAMP[k,0]*70,py+SAMP[k,1]*70
        right=x<520+(y-235)*0.25
        if not (40<y<430 and 40<x<720): continue
        d.ellipse([x-7,y-7,x+7,y+7],fill=BL if right else ORD)
    d.ellipse([px-12,py-12,px+12,py+12],fill=INK)
    a=seg(t,2.6,3.4)
    if a>0:
        r=150*a; d.ellipse([px-r,py-r,px+r,py+r],outline=GR,width=6)
        if a>=1:
            f=F(32,"Bold"); w=d.textlength("certified radius r",font=f)+24
            d.rounded_rectangle([px-w/2,py-r-50,px+w/2,py-r-8],12,fill=WHITE); ctext(d,px,py-r-46,"certified radius r",f,GR)
    if t>4.2:
        arrow(d,(px,py),(px+260,py+30),RD,6)
        d.rounded_rectangle([548,300,728,380],12,fill=WHITE); ctext(d,638,304,"beyond r:",F(28,"Bold"),RD); ctext(d,638,340,"no promise",F(28,"Bold"),RD)
    if t<2.6: pill(d,380,470,"vote over noisy copies",INK)
    elif t<4.2: pill(d,380,470,"provably safe inside r",GR)
    else: pill(d,380,470,"but r is small, prediction slow",ORD)
    return c
CARDS={"advtrain":card1,"transform":card2,"detector":card3,"smoothing":card4}
def render(n):
    f=CARDS[n]
    p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",f"{n}_tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    for i in range(int(T*FPS)): p.stdin.write(f(i/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f"{n}_tmp.mp4",f"{n}.mp4"); f(6.5).save(f"{n}_poster.png")
if __name__=="__main__":
    if sys.argv[1]=="test":
        g=Image.new("RGB",(W*3,H*4))
        for r,n in enumerate(CARDS):
            for k,tt in enumerate([0.8,2.8,6.5]): g.paste(CARDS[n](tt),(k*W,r*H))
        g.resize((W*3//2,H*2)).save("test.png")
    else: render(sys.argv[1])
