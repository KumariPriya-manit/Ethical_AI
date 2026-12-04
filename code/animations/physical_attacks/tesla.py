import math, numpy as np, sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="SemiBold": ImageFont.truetype(I+f"Inter-{w}.otf",s)
SG=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",s)
CARD=(237,232,221); INK=(18,24,38); RD=(198,40,40); WHITE=(255,255,255); PAPER=(246,243,236)
W,H=760,560; FPS=30; T=6.0
ease=lambda u: 0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
seg=lambda t,a,b: ease((t-a)/(b-a))
def ctext(d,x,y,t,f,c): d.text((x-d.textlength(t,font=f)/2,y),t,font=f,fill=c)
# static background with sign
def base():
    c=Image.new("RGB",(W,H),PAPER); d=ImageDraw.Draw(c); d.rounded_rectangle([0,0,W-1,H-1],40,fill=CARD)
    # pole
    d.rectangle([150,330,170,470],fill=(120,124,130)); d.rectangle([150,330,156,470],fill=(150,154,160))
    # shadow
    sh=Image.new("L",(W,H),0); ImageDraw.Draw(sh).rounded_rectangle([58,58,270,346],14,fill=120); sh=sh.filter(ImageFilter.GaussianBlur(8))
    c.paste((60,60,60),(0,0),sh); d=ImageDraw.Draw(c)
    d.rounded_rectangle([50,50,262,338],14,fill=WHITE); d.rounded_rectangle([58,58,254,330],10,outline=INK,width=6)
    ctext(d,156,74,"SPEED",SG(42),INK); ctext(d,156,120,"LIMIT",SG(42),INK)
    f=SG(124); ctext(d,156,170,"35",f,INK)
    tw=d.textlength("35",font=f); bb=d.textbbox((156-tw/2,170),"3",font=f); my=(bb[1]+bb[3])/2+2
    d.rectangle([bb[0]+2,my-6,bb[0]+(bb[2]-bb[0])*0.6,my+6],fill=(25,25,28))
    d.line([(bb[0]+4,my-4),(bb[0]+(bb[2]-bb[0])*0.6,my-4)],fill=(80,80,86),width=1)
    ctext(d,160,486,"+ 2-inch tape",F(38,"Bold"),INK)
    return c
BASE=base()
GX,GY,GR=550,250,150
def gauge(c,speed,read):
    g=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(g)
    for k in range(14,0,-1):   # chrome bezel gradient
        v=int(90+12*k); d.ellipse([GX-GR-k,GY-GR-k,GX+GR+k,GY+GR+k],outline=(v,v,v+6),width=2)
    # dial radial gradient
    for r in range(GR,0,-6):
        v=int(10+28*(1-r/GR)); d.ellipse([GX-r,GY-r,GX+r,GY+r],fill=(v,v+2,v+8))
    a0,a1=225,-45  # degrees for 0 and 140 mph (math angle)
    ang=lambda s: math.radians(a0+(a1-a0)*s/140)
    for s in range(0,141,5):
        A=ang(s); major=s%20==0; r1=GR-14; r2=r1-(26 if major else 12)
        col=(220,60,60) if s>=100 else (230,232,238)
        d.line([(GX+r1*math.cos(A),GY-r1*math.sin(A)),(GX+r2*math.cos(A),GY-r2*math.sin(A))],fill=col,width=4 if major else 2)
        if major:
            rr=r2-22; ctext(d,GX+rr*math.cos(A),GY-rr*math.sin(A)-12,str(s),F(21,"SemiBold"),col)
    ctext(d,GX,GY+40,"mph",F(24,"SemiBold"),(170,176,190))
    # digital readout
    d.rounded_rectangle([GX-56,GY+70,GX+56,GY+114],10,fill=(5,6,10),outline=(60,64,74),width=2)
    ctext(d,GX,GY+73,f"{int(round(speed))}",F(30,"Bold"),(255,90,90) if speed>40 else (120,230,160))
    # needle
    A=ang(speed); L=GR-40
    tip=(GX+L*math.cos(A),GY-L*math.sin(A)); bk=(GX-26*math.cos(A),GY+26*math.sin(A))
    nx,ny=-math.sin(A)*6,-math.cos(A)*6
    d.polygon([tip,(bk[0]+nx,bk[1]+ny),(bk[0]-nx,bk[1]-ny)],fill=(240,50,50))
    d.ellipse([GX-20,GY-20,GX+20,GY+20],fill=(60,62,70)); d.ellipse([GX-10,GY-10,GX+10,GY+10],fill=(20,20,24))
    # speed-limit sign icon on cluster
    sx,sy=318,40
    d.rounded_rectangle([sx,sy,sx+80,sy+70],8,fill=WHITE,outline=INK,width=3)
    ctext(d,sx+40,sy+2,"LIMIT",F(16,"Bold"),INK); ctext(d,sx+40,sy+18,"85" if read else "35",F(38,"Bold"),RD if read else INK)
    c.paste(g,(0,0),g)
def frame(t):
    c=BASE.copy(); read=t>1.2
    u=seg(t,1.4,3.6); speed=35+50*u
    gauge(c,speed,read); d=ImageDraw.Draw(c)
    if read:
        a=seg(t,1.2,1.6); col=tuple(int(CARD[i]+(RD[i]-CARD[i])*a) for i in range(3))
        f=F(34,"Bold"); tx="reads 85, speeds up"; w=d.textlength(tx,font=f)+44
        d.rounded_rectangle([GX-w/2,470,GX+w/2,530],30,fill=col); ctext(d,GX,478,tx,f,tuple(int(CARD[i]+(255-CARD[i])*a) for i in range(3)))
    return c
if __name__=="__main__":
    if sys.argv[1]=="test": frame(5).save("tesla_test.png")
    else:
        p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart","t_tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for i in range(int(T*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename("t_tmp.mp4","tesla.mp4"); frame(5.5).save("tesla_poster.png")
