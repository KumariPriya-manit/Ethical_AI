import numpy as np, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="SemiBold": ImageFont.truetype(I+f"Inter-{w}.otf",s)
PAPER=(246,243,236); INK=(18,24,38); MU=(74,82,99); RD=(198,40,40); GR=(30,138,90); PK=(240,40,160); CY=(0,190,235); WHITE=(255,255,255)
W,H=1600,600; S=420; FPS=30; T=9.0
X=[50,590,1130]; Y=40
ease=lambda u: 0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
seg=lambda t,a,b: ease((t-a)/(b-a))
ph=Image.open("/mnt/user-data/uploads/4cae8055-image.jpg").convert("RGB").resize((S,S),Image.LANCZOS)
rng=np.random.default_rng(3)
z=rng.standard_normal((S//6+1,S//6+1,3)); z=np.repeat(np.repeat(z,6,0),6,1)[:S,:S]
z=z+0.6*rng.standard_normal((S,S,3)); sgn=np.sign(z)
eps=4/255
adv=np.clip(np.asarray(ph)/255+eps*sgn,0,1)
advim=Image.fromarray((adv*255).astype(np.uint8))
noise_vis=Image.fromarray(((0.5+0.45*sgn)*255).astype(np.uint8))
print("max pixel change", np.abs(np.asarray(advim,int)-np.asarray(ph,int)).max())
def rmask(s,r=24):
    m=Image.new("L",(s,s),0); ImageDraw.Draw(m).rounded_rectangle([0,0,s-1,s-1],r,fill=255); return m
MK=rmask(S)
def ctext(d,x,y,t,f,c): d.text((x-d.textlength(t,font=f)/2,y),t,font=f,fill=c)
def paste_a(im,src,x,y,a):
    if a<=0: return
    m=MK if a>=1 else MK.point(lambda v:int(v*a)); im.paste(src,(x,y),m)
def pill(d,cx,y,text,col,a):
    if a<=0: return
    f=F(34,"Bold"); w=d.textlength(text,font=f)+56
    c=tuple(int(PAPER[i]+(col[i]-PAPER[i])*a) for i in range(3))
    d.rounded_rectangle([cx-w/2,y,cx+w/2,y+60],30,fill=c); ctext(d,cx,y+9,text,f,tuple(int(PAPER[i]+(255-PAPER[i])*a) for i in range(3)))
def scan(d,x,t,a,b):
    if a<t<b:
        yy=Y+S*(t-a)/(b-a); d.rectangle([x,yy-3,x+S,yy+3],fill=CY)
        d.rectangle([x,Y,x+S,Y+S],outline=CY,width=4)
def frame(t):
    im=Image.new("RGB",(W,H),PAPER); d=ImageDraw.Draw(im)
    paste_a(im,ph,X[0],Y,seg(t,0,0.5))
    d=ImageDraw.Draw(im); scan(d,X[0],t,0.6,1.9)
    pill(d,X[0]+S/2,Y+S+30,"Detector: FAKE",GR,seg(t,1.9,2.3))
    a=seg(t,2.4,3.1)
    if a>0:
        ctext(d,(X[0]+S+X[1])/2,Y+S/2-50,"+",F(80,"Bold"),INK)
        paste_a(im,noise_vis,X[1],Y,a); d=ImageDraw.Draw(im)
        ctext(d,X[1]+S/2,Y+S+20,"noise, ε = 4/255",F(34,"Bold"),INK)
        ctext(d,X[1]+S/2,Y+S+66,"(shown ×30 so you can see it)",F(28,"Regular"),MU)
    # noise travels to the right slot
    m=seg(t,3.4,4.6)
    if m>0:
        ctext(d,(X[1]+S+X[2])/2,Y+S/2-50,"=",F(80,"Bold"),INK)
        if m<1:
            x=int(X[1]+(X[2]-X[1])*m); 
            base=Image.blend(ph,advim,m); paste_a(im,base,X[2],Y,m)
            nv=noise_vis.copy(); paste_a(im,nv,x,Y,0.55*(1-m))
        else: paste_a(im,advim,X[2],Y,1)
    d=ImageDraw.Draw(im)
    scan(d,X[2],t,4.9,6.2)
    pill(d,X[2]+S/2,Y+S+30,"Detector: REAL  (fooled)",RD,seg(t,6.2,6.6))
    return im
if __name__=="__main__":
    if sys.argv[1]=="test":
        g=Image.new("RGB",(W,H*3))
        for k,tt in enumerate([1.2,4.0,8.0]): g.paste(frame(tt),(0,k*H))
        g.resize((W//2,H*3//2)).save("test.png")
    else:
        p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart","adv_tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for i in range(int(T*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename("adv_tmp.mp4","adv.mp4"); frame(8.5).save("adv_poster.png")
