import numpy as np, subprocess, sys
from scipy.stats import norm
from PIL import Image, ImageDraw, ImageFont
W,H=1608,600; FPS=30
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="Medium": ImageFont.truetype(I+f"Inter-{w}.otf",int(s*1.25))
INK=(18,24,38); MU=(74,82,99); BL=(37,89,184); PK=(208,18,127); GR=(30,138,90); BG=(255,255,255); LN=(216,210,196); GY=(140,146,160)
def L(n,s):
    s=s*1.25; im=Image.open(n+".png").convert("RGBA"); return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
xs=np.linspace(-4,6,600)
pdata=lambda x: 0.6*norm.pdf(x,-1,0.6)+0.4*norm.pdf(x,1.5,0.7)
g0=lambda x: norm.pdf(x,3.2,1.0)
g1=lambda x: norm.pdf(x,2.0,1.1)
pg=lambda x,t: (1-t)*g0(x)+t*pdata(x)
X0,X1,BASE,TOP=80,860,530,70; SY=(BASE-TOP)/0.5
px=lambda x: X0+(x+4)/10*(X1-X0); py=lambda d: BASE-d*SY
pyD=lambda v: BASE-v*(BASE-TOP)*0.95
def put(c,im,x,y,center=False):
    if center: x-=im.width//2; y-=im.height//2
    c.alpha_composite(im,(int(x),int(y)))
def axes(d,c,lab,dax=False):
    d.line([(X0,BASE),(X1,BASE)],fill=MU,width=3)
    if dax:
        d.line([(X1+6,pyD(0)),(X1+6,pyD(1))],fill=GR,width=3)
        for v,tx in ((0,"0"),(0.5,"½"),(1,"1")): d.line([(X1+6,pyD(v)),(X1+16,pyD(v))],fill=GR,width=3); d.text((X1+22,pyD(v)-20),tx,font=F(28,"SemiBold"),fill=GR)
    for t in range(-4,7,2): d.line([(px(t),BASE),(px(t),BASE+10)],fill=MU,width=3); d.text((px(t)-14,BASE+14),str(t),font=F(28,"Regular"),fill=MU)
    put(c,lab["x"],X1-40,BASE-48)
def curve(d,ys,col,w=6,dash=False):
    pts=[(px(x),y) for x,y in zip(xs,ys)]
    if not dash: d.line(pts,fill=col,width=w)
    else:
        for i in range(0,len(pts)-6,12): d.line(pts[i:i+7],fill=col,width=w)
def save(fn,nf,frame):
    p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",fn],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    for t in range(nf): p.stdin.write(frame(t).tobytes())
    p.stdin.close(); return p.wait()
