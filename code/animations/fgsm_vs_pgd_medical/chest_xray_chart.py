import numpy as np, sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="SemiBold": ImageFont.truetype(I+f"Inter-{w}.otf",s)
PAPER=(246,243,236); INK=(18,24,38); MU=(74,82,99); GRID=(222,216,204); BL=(37,89,184); OR=(232,120,70)
W,H=1760,830; FPS=30; T=7.0
X0,X1,Y0,Y1=230,1500,90,700   # plot box: y0 top (100%), y1 bottom (0%)
ease=lambda u: 0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
seg=lambda t,a,b: ease((t-a)/(b-a))
E=[0,0.3,1.0]; FG=[93.99,16.26,1.90]; PG=[93.99,0.56,0.00]
px=lambda e: X0+(X1-X0)*e/1.0; py=lambda v: Y1-(Y1-Y0)*v/100
def ctext(d,x,y,t,f,c): d.text((x-d.textlength(t,font=f)/2,y),t,font=f,fill=c)
def path(vals,u):
    pts=[(px(e),py(v)) for e,v in zip(E,vals)]
    # cumulative along x
    xe=X0+(X1-X0)*u; out=[pts[0]]
    for a,b in zip(pts,pts[1:]):
        if b[0]<=xe: out.append(b)
        else:
            if a[0]<xe: r=(xe-a[0])/(b[0]-a[0]); out.append((xe,a[1]+(b[1]-a[1])*r))
            break
    return out
def frame(t):
    im=Image.new("RGB",(W,H),PAPER); d=ImageDraw.Draw(im)
    for v in (0,25,50,75,100):
        d.line([(X0,py(v)),(X1,py(v))],fill=GRID,width=2)
        d.text((X0-30-d.textlength(f"{v}%",font=F(44,"Regular")),py(v)-26),f"{v}%",font=F(44,"Regular"),fill=MU)
    for e,l in zip(E,["0","0.3/255","1/255"]):
        ctext(d,px(e),Y1+18,l,F(44,"Regular"),MU)
    ctext(d,(X0+X1)/2,Y1+80,"perturbation budget ε (max change per pixel)",F(44,"SemiBold"),INK)
    d.text((X0,12),"Chest X-ray classifier: accuracy under attack",font=F(48,"Bold"),fill=INK)
    u=seg(t,0.4,3.4)
    for vals,col in ((FG,BL),(PG,OR)):
        p=path(vals,u)
        if len(p)>1: d.line(p,fill=col,width=6,joint="curve")
        for k,(e,v) in enumerate(zip(E,vals)):
            if px(e)<=X0+(X1-X0)*u+0.5:
                x,y=px(e),py(v); d.ellipse([x-11,y-11,x+11,y+11],fill=col,outline=PAPER,width=4)
    # value labels at final points
    a=seg(t,3.4,3.9)
    if a>0:
        def lab(x,y,s,col): 
            c=tuple(int(PAPER[i]+(col[i]-PAPER[i])*a) for i in range(3)); d.text((x,y),s,font=F(44,"Bold"),fill=c)
        lab(px(0)+20,py(93.99)-60,"94.0% clean",INK)
        lab(px(0.3)+22,py(16.26)-66,"16.3%",BL); lab(px(0.3)+22,py(0.56)-56,"0.6%",OR)
        lab(px(1)+24,py(1.9)-92,"1.9%",BL); lab(px(1)+24,py(0)-40,"0.0%",OR)
        lab(X1+60,py(60),"FGSM",BL); lab(X1+60,py(60)+60,"PGD",OR)
        d.line([(X1+20,py(60)+28),(X1+50,py(60)+28)],fill=tuple(int(PAPER[i]+(BL[i]-PAPER[i])*a) for i in range(3)),width=6)
        d.line([(X1+20,py(60)+88),(X1+50,py(60)+88)],fill=tuple(int(PAPER[i]+(OR[i]-PAPER[i])*a) for i in range(3)),width=6)
    return im
if __name__=="__main__":
    if sys.argv[1]=="test": frame(6).resize((W//2,H//2)).save("test.png")
    else:
        p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart","c_tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for i in range(int(T*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename("c_tmp.mp4","cxr.mp4"); frame(6.5).save("cxr_poster.png")
