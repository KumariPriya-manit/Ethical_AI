import numpy as np, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="SemiBold": ImageFont.truetype(I+f"Inter-{w}.otf",s)
PAPER=(246,243,236); CARD=(237,232,221); INK=(18,24,38); MU=(74,82,99); GR=(30,138,90); BL=(37,89,184); OR=(242,137,90); RD=(198,40,40); WHITE=(255,255,255)
W,H=1280,720; FPS=30; T=8.0
ease=lambda u: 0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
seg=lambda t,a,b: ease((t-a)/(b-a))
def ctext(d,x,y,t,f,c): d.text((x-d.textlength(t,font=f)/2,y),t,font=f,fill=c)
# mole image 360x360
S=360; rng=np.random.default_rng(1)
sk=np.ones((S,S,3))*np.array([226,184,152]); sk+=rng.normal(0,4,(S,S,1))
m=Image.fromarray(np.clip(sk,0,255).astype(np.uint8)); dm=ImageDraw.Draw(m)
pts=[(S/2+ (95+18*math.sin(3*a)+12*math.cos(5*a))*math.cos(a), S/2+(80+14*math.cos(4*a))*math.sin(a)) for a in np.linspace(0,2*math.pi,60)]
dm.polygon(pts,fill=(120,72,48))
pts2=[(S/2+10+(50+8*math.sin(4*a))*math.cos(a), S/2-5+(40+6*math.cos(3*a))*math.sin(a)) for a in np.linspace(0,2*math.pi,40)]
dm.polygon(pts2,fill=(82,46,32))
MOLE=m.filter(ImageFilter.GaussianBlur(3))
mk=Image.new("L",(S,S),0); ImageDraw.Draw(mk).ellipse([0,0,S-1,S-1],fill=255)
NOISE=Image.fromarray((np.sign(rng.standard_normal((S//6,S//6,3))).repeat(6,0).repeat(6,1)*0.5+0.5).astype(np.uint8)*255)
BARS=[("clean",87.62,GR,0.6,1.6),("FGSM",29.98,BL,2.4,3.4),("PGD",0.43,OR,3.8,4.6)]
def frame(t):
    im=Image.new("RGB",(W,H),PAPER); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,W-1,H-1],40,fill=CARD)
    MX,MY=50,150
    im.paste(MOLE,(MX,MY),mk)
    a=seg(t,1.8,2.3)
    if a>0:
        k=0.22*(1-seg(t,2.3,3.0))
        if k>0.005: sh=Image.blend(MOLE,NOISE,k); im.paste(sh,(MX,MY),mk.point(lambda v:int(v*a)))
        d=ImageDraw.Draw(im)
        ctext(d,MX+S/2,MY+S+30,"+ noise, ε = 1/255",F(42,"Bold"),INK)
        if t>3.0: ctext(d,MX+S/2,MY+S+84,"(looks the same)",F(36,"Regular"),MU)
    else:
        d=ImageDraw.Draw(im); ctext(d,MX+S/2,MY+S+30,"skin-lesion photo",F(42,"Bold"),INK)
    ctext(d,MX+S/2,60,"model accuracy",F(1,"Bold"),CARD)
    # bars
    BX,BY0,BH=520,620,470
    d.text((BX,40),"Classifier accuracy",font=F(48,"Bold"),fill=INK)
    d.line([(BX,BY0),(1240,BY0)],fill=MU,width=3)
    for k,(lab,v,col,t0,t1) in enumerate(BARS):
        g=seg(t,t0,t1); x=BX+30+k*240; hh=BH*v/100*g
        if g>0:
            if hh>3: d.rounded_rectangle([x,BY0-hh,x+170,BY0],12,fill=col)
            vv=v*g if lab!="PGD" else 100-(100-v)*g if False else v
            txt=f"{v*g:.1f}%" if lab!="PGD" else f"{v:.1f}%"
            ctext(d,x+85,BY0-hh-62,txt,F(46,"Bold"),RD if lab=="PGD" else INK)
        ctext(d,x+85,BY0+14,lab,F(42,"Bold"),col)
    return im
if __name__=="__main__":
    if sys.argv[1]=="test":
        g=Image.new("RGB",(W,H*2))
        for k,tt in enumerate([1.2,7]): g.paste(frame(tt),(0,k*H))
        g.resize((W//2,H)).save("test.png")
    else:
        p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart","d_tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for i in range(int(T*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename("d_tmp.mp4","derm.mp4"); frame(7.5).save("derm_poster.png")
