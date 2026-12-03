import numpy as np, subprocess, sys
from scipy.stats import norm
from PIL import Image, ImageDraw, ImageFont
W,H=1600,700; FPS=30
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="Medium": ImageFont.truetype(I+f"Inter-{w}.otf",s)
INK=(18,24,38); MU=(74,82,99); BL=(37,89,184); OR=(210,96,26); BG=(255,255,255); LINE=(216,210,196); GR=(46,140,90); RD=(190,40,40)
def L(n,s=1.0):
    im=Image.open(n+".png").convert("RGBA"); return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS) if s!=1 else im
lab={k:L(k,.62) for k in ["P","Q","Qm","lp","lq","klpq","x","n"]}; lab["ex"]=L("ex",.55); lab["klf"]=L("klf",.6); lab["eqz"]=L("eqz",.75); lab["avg"]=L("avg",.5); lab["integ"]=L("integ",.55)
lab["klbig"]=L("klpq",.85)
r=np.random.default_rng(8); XS=r.normal(0,1,20)
# plot geometry
X0,X1,XMIN,XMAX=70,1000,-4,6.5; BASE=600; SY=1050
px=lambda x: X0+(x-XMIN)/(XMAX-XMIN)*(X1-X0)
py=lambda d: BASE-d*SY
xs=np.linspace(XMIN,XMAX,500)
def kl(m,s): return np.log(s)+(1+m**2)/(2*s**2)-0.5
def put(c,im,x,y,center=False):
    if center: x-=im.width//2; y-=im.height//2
    c.alpha_composite(im,(int(x),int(y)))
def curve(d,mu,s,col,w=5):
    pts=[(px(x),py(norm.pdf(x,mu,s))) for x in xs]; d.line(pts,fill=col,width=w)
def base(d,c,mu,s,shade=False):
    d.line([(X0,BASE),(X1,BASE)],fill=MU,width=2)
    for t in range(-4,7,2): d.line([(px(t),BASE),(px(t),BASE+8)],fill=MU,width=2); d.text((px(t)-8,BASE+12),str(t),font=F(22,"Regular"),fill=MU)
    put(c,lab["x"],X1+10,BASE-14)
    if shade:
        sh=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
        p=norm.pdf(xs,0,1); q=norm.pdf(xs,mu,s); g=p*np.log(p/q)
        for i in range(len(xs)-1):
            y=g[i]; col=(46,140,90,90) if y>=0 else (190,40,40,90)
            sd.rectangle([px(xs[i]),min(py(0),py(y)),px(xs[i+1]),max(py(0),py(y))],fill=col)
        c.alpha_composite(sh)
    curve(d,0,1,BL); curve(d,mu,s,OR)
    put(c,lab["P"],px(-3.9),py(0.36)); put(c,lab["Qm" if (mu,s)!=(1.5,1.5) else "Q"],px(2.6),py(0.29))
def frame(t):
    c=Image.new("RGBA",(W,H),BG+(255,)); d=ImageDraw.Draw(c)
    T1=20*14  # sampling frames
    if t<T1:
        k=t//14; f=t%14
        d.text((40,24),"1 · Draw x from the truth P and measure the extra surprise of using Q",font=F(34,"SemiBold"),fill=INK)
        base(d,c,1.5,1.5)
        for j in range(k): d.line([(px(XS[j]),BASE-14),(px(XS[j]),BASE)],fill=BL,width=3)
        x=XS[k]; fall=min(1,f/6); yy=150+(BASE-150)*fall
        if fall<1: d.ellipse([px(x)-11,yy-11,px(x)+11,yy+11],fill=INK)
        else:
            pp,qq=norm.pdf(x,0,1),norm.pdf(x,1.5,1.5)
            d.line([(px(x),BASE),(px(x),min(py(pp),py(qq))-10)],fill=(150,150,160),width=2)
            d.ellipse([px(x)-10,py(pp)-10,px(x)+10,py(pp)+10],fill=BL); d.ellipse([px(x)-10,py(qq)-10,px(x)+10,py(qq)+10],fill=OR)
            d.ellipse([px(x)-11,BASE-11,px(x)+11,BASE+11],fill=INK)
        n=k+1 if fall>=1 else k
        # right panel
        R0=1060
        d.text((R0,110),f"sample {k+1} of 20:  x = {x:+.2f}",font=F(28,"SemiBold"),fill=INK)
        if fall>=1:
            lp=-norm.logpdf(x,0,1); lq=-norm.logpdf(x,1.5,1.5); e=lq-lp
            sc=95
            for j,(nm,v,col) in enumerate([("lp",lp,BL),("lq",lq,OR)]):
                yy=165+j*62; put(c,lab[nm],R0,yy)
                d.rounded_rectangle([R0+170,yy+10,R0+170+v*sc,yy+36],8,fill=col); d.text((R0+180+v*sc,yy+6),f"{v:.2f}",font=F(24,"SemiBold"),fill=INK)
            yy=165+2*62+6; put(c,lab["ex"],R0,yy-12)
            zero=R0+270; col=GR if e>=0 else RD
            d.line([(zero,yy-8),(zero,yy+48)],fill=MU,width=2)
            d.rounded_rectangle([min(zero,zero+e*sc),yy+8,max(zero,zero+e*sc),yy+34],8,fill=col)
            d.text((max(zero,zero+e*sc)+10,yy+4),f"{e:+.2f}",font=F(24,"SemiBold"),fill=col)
        # running average chart
        cx0,cy0,cx1,cy1=1080,420,1540,620
        d.text((R0,372),"running average of the extra surprise",font=F(24,"Medium"),fill=MU)
        d.line([(cx0,cy0),(cx0,cy1),(cx1,cy1)],fill=MU,width=2)
        ymax=2.0; Y=lambda v: cy1-(cy1-cy0)*(v+0.5)/(ymax+0.5)
        d.line([(cx0,Y(0)),(cx1,Y(0))],fill=LINE,width=1)
        yk=Y(0.63)
        for xx in range(cx0,cx1,16): d.line([(xx,yk),(xx+8,yk)],fill=GR,width=2)
        d.text((cx1-215,yk-32),"true KL = 0.63",font=F(22,"SemiBold"),fill=GR)
        e_all=norm.logpdf(XS,0,1)-norm.logpdf(XS,1.5,1.5); avg=np.cumsum(e_all)/np.arange(1,21)
        if n>=1:
            pts=[(cx0+(cx1-cx0)*(i)/19,Y(avg[i])) for i in range(n)]
            if len(pts)>1: d.line(pts,fill=INK,width=3)
            d.ellipse([pts[-1][0]-6,pts[-1][1]-6,pts[-1][0]+6,pts[-1][1]+6],fill=INK)
            d.text((cx0,cy1+10),f"after {n} draw{'s' if n>1 else ''}: average = {avg[n-1]:.2f} nats",font=F(24,"SemiBold"),fill=INK)
        return c.convert("RGB")
    t2=t-T1; T2=150; T3=75
    a=min(1,max(0,(t2-20)/(T2-40))); a=a*a*(3-2*a)
    mu=1.5*(1-a); s=1.5-0.5*a
    shade=True
    d.text((40,24),"2 · Move Q towards P: the shaded area is KL and it shrinks to 0" if t2<T2 else "3 · When Q matches P there is no extra surprise",font=F(34,"SemiBold"),fill=INK)
    base(d,c,mu,s,shade)
    R0=1060
    put(c,lab["klf"],R0,110)
    put(c,lab["klbig"],R0,250); v=kl(mu,s)
    d.text((R0+200,248),f"= {v:.2f} nats",font=F(44,"Bold"),fill=GR if v>0.005 else INK)
    if t2<T2: put(c,lab["integ"],R0,340); d.text((R0+190,352),"shaded: green above 0, red below",font=F(22,"Regular"),fill=MU)
    else: put(c,lab["eqz"],R0,335)
    # mini chart of KL over the move
    cx0,cy0,cx1,cy1=1080,440,1540,620
    d.line([(cx0,cy0),(cx0,cy1),(cx1,cy1)],fill=MU,width=2)
    aa=np.linspace(0,a,60); aa=aa*aa*(3-2*aa) if False else aa
    pts=[(cx0+(cx1-cx0)*u,cy1-(cy1-cy0)*kl(1.5*(1-u),1.5-0.5*u)/0.7) for u in np.linspace(0,a,80)]
    if len(pts)>1: d.line(pts,fill=GR,width=3)
    d.text((cx0,cy1+10),"Q's distance travelled towards P",font=F(22,"Regular"),fill=MU)
    d.text((cx0+8,cy0-4),"KL",font=F(20,"SemiBold"),fill=GR)
    return c.convert("RGB")
NF=20*14+150+75
if __name__=="__main__":
    if sys.argv[1]=="test":
        for t in [20,8*14+10,19*14+12,280+90,NF-1]: frame(t).save(f"t{t}.png")
    else:
        p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","kl.tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for t in range(NF): p.stdin.write(frame(t).tobytes())
        p.stdin.close(); print(p.wait())
