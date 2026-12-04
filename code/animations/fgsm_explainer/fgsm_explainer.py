import numpy as np, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="SemiBold": ImageFont.truetype(I+f"Inter-{w}.otf",s)
PAPER=(246,243,236); CARD=(237,232,221); INK=(18,24,38); MU=(74,82,99); PK=(208,18,127); BL=(37,89,184); OR=(242,137,90); ORD=(166,68,26); WHITE=(255,255,255)
W,H=1600,560; FPS=30; T=11.0
ease=lambda u: 0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
seg=lambda t,a,b: ease((t-a)/(b-a))
def eq(n,k=0.62):
    im=Image.open(f"eq/{n}.png").convert("RGBA"); return im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
E={n:eq(n) for n in ["x","xadv","grad","sgn","epsbox","delta","rowg","rows","rowe"]}
def put(im,n,x,y,a=1,anchor="lt"):
    e=E[n]
    if anchor=="c": x-=e.width//2; y-=e.height//2
    if a<1: e=e.copy(); e.putalpha(e.getchannel("A").point(lambda v:int(v*a)))
    im.alpha_composite(e,(int(x),int(y)))
def ctext(d,x,y,t,f,c): d.text((x-d.textlength(t,font=f)/2,y),t,font=f,fill=c)
# left plane
PX0,PY0,PX1,PY1=30,20,790,540
wv=np.array([1.0,-0.35]); wv/=np.linalg.norm(wv)
p0=np.array([290.0,300.0]); d0=-75
c0=p0-d0*wv  # point on boundary
yy,xx=np.mgrid[PY0:PY1,PX0:PX1]
s=(xx-c0[0])*wv[0]+(yy-c0[1])*wv[1]
reg=np.zeros((PY1-PY0,PX1-PX0,3),np.uint8)
reg[s<0]=(214,226,245); reg[s>=0]=(252,226,210)
REG=Image.fromarray(reg)
m=Image.new("L",REG.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,REG.width-1,REG.height-1],28,fill=255)
e=80; corner=p0+np.array([e,-e]); gend=p0+wv*150
rng=np.random.default_rng(5); G=rng.standard_normal(12)*0.9; G[np.abs(G)<0.25]*=3
def arrow(d,a,b,col,w=7):
    a=np.array(a); b=np.array(b); v=b-a; L=np.linalg.norm(v)
    if L<4: return
    u=v/L; nrm=np.array([-u[1],u[0]]); tip=b; base=b-u*24
    d.line([tuple(a),tuple(base)],fill=col,width=w); d.polygon([tuple(tip),tuple(base+nrm*13),tuple(base-nrm*13)],fill=col)
PH=Image.open("/home/claude/advp/adv_poster.png").convert("RGB")
TS=110
def thumb(box,col):
    im=PH.crop(box).resize((TS,TS),Image.LANCZOS); m=Image.new("L",(TS,TS),0); ImageDraw.Draw(m).rounded_rectangle([0,0,TS-1,TS-1],14,fill=255); return im,m,col
TH0=thumb((50,40,470,460),BL); TH1=thumb((1130,40,1550,460),ORD)
def pthumb(im,th,x,y,a):
    if a<=0: return
    t,m,col=th; mm=m if a>=1 else m.point(lambda v:int(v*a)); im.paste(t,(x,y),mm)
    d=ImageDraw.Draw(im); c=tuple(int(PAPER[i]+(col[i]-PAPER[i])*a) for i in range(3)); d.rounded_rectangle([x-3,y-3,x+TS+2,y+TS+2],16,outline=c,width=5)
def frame(t):
    im=Image.new("RGBA",(W,H),PAPER+(255,)); 
    im.paste(REG,(PX0,PY0),m); d=ImageDraw.Draw(im)
    # boundary
    dir_=np.array([wv[1],-wv[0]]); A=c0-dir_*600; B=c0+dir_*600
    d.line([tuple(A),tuple(B)],fill=MU,width=4)
    # region labels
    d.text((70,50),"FAKE",font=F(36,"Bold"),fill=BL); d.text((660,470),"REAL",font=F(36,"Bold"),fill=ORD)
    # mask outside plane for line overflow
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov); od.rectangle([0,0,W,PY0-1],fill=PAPER+(255,)); od.rectangle([0,PY1,PX1+5,H],fill=PAPER+(255,)); od.rectangle([PX1,0,PX1+10,H],fill=PAPER+(255,))
    im.alpha_composite(ov); d=ImageDraw.Draw(im)
    a_box=seg(t,2.4,3.2)
    if a_box>0:
        col=tuple(int(c*(a_box)+p*(1-a_box)) for c,p in zip(PK,(220,220,220)))
        box=[p0[0]-e,p0[1]-e,p0[0]+e,p0[1]+e]
        for k in range(0,int(4*e*2),16):
            pass
        d.rectangle(box,outline=col,width=4)
        put(im,"epsbox",60,p0[1]+e+14,a_box)
    g=seg(t,1.2,2.4); r=seg(t,3.2,4.2); mv=seg(t,4.4,5.4)
    if g>0 and mv<1:
        end=gend*(1-r)+corner*r; end=p0+(end-p0)*g
        arrow(d,p0,end,PK if r>0 else INK)
        if r<0.5: put(im,"grad",gend[0]+12,gend[1]-10,g*(1-2*r))
        else: put(im,"sgn",corner[0]+18,corner[1]-60,(r-0.5)*2)
    pos=p0*(1-mv)+corner*mv
    if mv>0: d.line([tuple(p0),tuple(pos)],fill=PK,width=4)
    d.ellipse([p0[0]-11,p0[1]-11,p0[0]+11,p0[1]+11],fill=INK)
    put(im,"x",p0[0]-50,p0[1]-12)
    a0=seg(t,0.3,0.9)
    if a0>0:
        d.line([(p0[0]-8,p0[1]-8),(80+TS-10,100+TS-10)],fill=BL,width=3); pthumb(im,TH0,80,100,a0); d=ImageDraw.Draw(im)
    if mv>0:
        d.ellipse([pos[0]-12,pos[1]-12,pos[0]+12,pos[1]+12],fill=PK,outline=WHITE,width=3)
    if mv>=1: put(im,"xadv",corner[0]+18,corner[1]-12)
    a1=seg(t,5.4,6.0)
    if a1>0:
        d.line([(corner[0]+8,corner[1]-8),(470+10,60+TS-10)],fill=ORD,width=3); pthumb(im,TH1,470,60,a1); d=ImageDraw.Draw(im)
    flip=t>5.2
    lab="detector: REAL (fooled)" if flip else "detector: FAKE"; col=ORD if flip else BL
    f=F(32,"Bold"); w=d.textlength(lab,font=f)+48
    d.rounded_rectangle([PX0+20,PY1-76,PX0+20+w,PY1-20],28,fill=col); d.text((PX0+44,PY1-68),lab,font=f,fill=WHITE)
    # right panel
    RX=830; d.rounded_rectangle([RX,PY0,1580,PY1],28,fill=CARD)
    bx0=RX+272; bw=26; gap=12
    rows=[(110,"rowg",seg(t,1.2,2.4)),(230,"rows",seg(t,3.2,4.2)),(340,"rowe",seg(t,4.4,5.4))]
    for k,(cy,n,a) in enumerate(rows):
        if a<=0 and k>0: continue
        put(im,n,RX+30,cy-E[n].height//2,max(a,0.001) if k==0 else a)
        d.line([(bx0-6,cy),(bx0+12*(bw+gap),cy)],fill=MU,width=2)
        for i,gv in enumerate(G):
            if k==0: v=gv*a
            elif k==1: v=gv*(1-a)+np.sign(gv)*a
            else: v=np.sign(gv)*0.22*a
            h=v*48; x=bx0+i*(bw+gap)
            if abs(h)>1: d.rectangle([x,min(cy,cy-h),x+bw,max(cy,cy-h)],fill=PK if v>0 else BL)
    a=seg(t,5.6,6.2)
    if a>0:
        put(im,"delta",RX+30,400,a)
        gr=seg(t,6.2,9.0); n=int(round(math.exp(math.log(12)+(math.log(150528)-math.log(12))*gr)))
        L=40+620*gr; d.rounded_rectangle([RX+30,470,RX+30+L,510],12,fill=PK)
        d.text((RX+40+L+8 if L<500 else RX+40,472),f"n = {n:,} pixels",font=F(30,"Bold"),fill=INK if L<500 else WHITE)
    return im.convert("RGB")
if __name__=="__main__":
    if sys.argv[1]=="test":
        g=Image.new("RGB",(W,H*3))
        for k,tt in enumerate([2.2,4.0,10]): g.paste(frame(tt),(0,k*H))
        g.resize((W*3//4,H*9//4)).save("test.png")
    else:
        p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart","fg_tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for i in range(int(T*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename("fg_tmp.mp4","fgsm.mp4"); frame(10.5).save("fgsm_poster.png")
