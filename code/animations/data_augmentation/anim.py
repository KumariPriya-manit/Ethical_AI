import sys, os, math, subprocess
from helpers import *
FPS=30; T=7.0
ease=lambda u: 0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
def seg(t,a,b): return ease((t-a)/(b-a))
def flat(c):
    bg=Image.new("RGB",(W,H),(246,243,236)); bg.paste(c,(0,0),c); return bg
def fade_in(c,draw_fn,a):
    if a<=0: return
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); draw_fn(ov); 
    if a<1: ov.putalpha(ov.getchannel("A").point(lambda v:int(v*a)))
    c.alpha_composite(ov)
def liver(t):
    c,d=canvas()
    ctext(d,130,44,"182 real CT",F(28,"Bold"),INK); ctext(d,130,80,"lesions",F(28,"Bold"),INK)
    for k in range(3): ct_tile(c,60+k*22,130+k*22,96,k)
    d=ImageDraw.Draw(c); arrow(d,240,215,300)
    d.rounded_rectangle([302,165,402,265],20,fill=INK); ctext(d,352,198,"GAN",F(32,"Bold"),WHITE)
    # pulse dot along arrows
    u=(t%1.2)/1.2
    if t<4.2:
        x=240+u*(468-240)
        if not 300<x<404: d.ellipse([x-9,206,x+9,224],fill=PK)
    arrow(d,408,215,468)
    ctext(d,600,44,"+ synthetic",F(28,"Bold"),GR); ctext(d,600,80,"lesions",F(28,"Bold"),GR)
    for n in range(9):
        i,j=divmod(n,3); a=seg(t,0.4+n*0.35,0.7+n*0.35)
        if a>0: fade_in(c,lambda ov,i=i,j=j: ct_tile(ov,486+j*86,120+i*66,60,10+i*3+j,synth=True),a)
    d=ImageDraw.Draw(c)
    d.text((60,318),"Sensitivity",font=F(30,"Bold"),fill=INK)
    g=seg(t,3.6,4.8)
    for y,v,col,lab,gg in [(380,78.6,(150,158,172),"real only",seg(t,0.3,1.3)),(450,85.7,GR,"+ synthetic",g)]:
        d.text((60,y+6),lab,font=F(26,"SemiBold"),fill=MU)
        vv=50+(v-50)*gg; L=(vv-50)*10
        if L>4: d.rounded_rectangle([230,y,230+L,y+44],10,fill=col)
        if gg>0: d.text((242+L,y+4),f"{vv:.1f}%",font=F(30,"Bold"),fill=INK)
    return c
def fair(t):
    c,d=canvas()
    ctext(d,380,36,"Training images per patient group",F(28,"Bold"),INK)
    real=[300,240,120,50,25]; syn=[0,0,90,170,190]; base=420; bw=86; x0=110
    for i,(r,s) in enumerate(zip(real,syn)):
        x=x0+i*112; rr=r*seg(t,0.2+i*0.12,1.2+i*0.12)
        if rr>6: d.rounded_rectangle([x,base-rr,x+bw,base],8,fill=(150,158,172))
        ss=s*seg(t,2.2+(i-2)*0.4,3.4+(i-2)*0.4)
        if s and ss>8: d.rounded_rectangle([x,base-r-ss,x+bw,base-r-4],8,fill=GRL,outline=GR,width=4)
        gx=x+bw/2; d.ellipse([gx-12,base+14,gx+12,base+38],fill=MU); d.chord([gx-24,base+40,gx+24,base+88],180,360,fill=MU)
    d.rounded_rectangle([110,490,140,516],6,fill=(150,158,172)); d.text((150,488),"real",font=F(26,"SemiBold"),fill=MU)
    d.rounded_rectangle([250,490,280,516],6,fill=GRL,outline=GR,width=4); d.text((290,488),"diffusion-made",font=F(26,"SemiBold"),fill=GR)
    return c
def halluc(t):
    c,d=canvas()
    brain(c,40,120,200,True); d=ImageDraw.Draw(c)
    d.ellipse([40+104,120+52,40+156,120+104],outline=PK,width=5)
    ctext(d,140,60,"real scan",F(30,"Bold"),INK); ctext(d,140,340,"tumour",F(28,"SemiBold"),INK)
    arrow(d,256,220,318)
    d.rounded_rectangle([322,160,438,280],20,fill=INK); ctext(d,380,186,"Cycle",F(28,"Bold"),WHITE); ctext(d,380,222,"GAN",F(28,"Bold"),WHITE)
    arrow(d,444,220,506)
    u=seg(t,0.3,1.6)
    if 0.3<t<1.7:
        x=256+u*(506-256)
        if not 318<x<442: d.ellipse([x-9,211,x+9,229],fill=PK)
    a=seg(t,1.5,2.0)
    if a>0:
        tum=1-seg(t,2.4,4.0)
        tmp=Image.new("RGBA",(W,H),(0,0,0,0)); brain(tmp,520,120,200,False)
        if tum>0:
            t2=Image.new("RGBA",(W,H),(0,0,0,0)); brain(t2,520,120,200,True)
            t2.putalpha(t2.getchannel("A").point(lambda v:int(v*tum))); tmp.alpha_composite(t2)
        if a<1: tmp.putalpha(tmp.getchannel("A").point(lambda v:int(v*a)))
        c.alpha_composite(tmp); d=ImageDraw.Draw(c)
        ctext(d,620,60,"translated",F(30,"Bold"),RD)
        if 1.6<t<4.0:
            y=120+200*((t-1.6)/2.4); d.line([(520,y),(720,y)],fill=PK,width=4)
        b=seg(t,4.0,4.5)
        if b>0:
            col=tuple(int(246+(v-246)*b) for v in RD)
            d.ellipse([520+104,120+52,520+156,120+104],outline=col,width=5)
            d.line([(520+108,120+56),(520+152,120+100)],fill=col,width=5)
            ctext(d,620,340,"tumour gone",F(28,"Bold"),col)
    b=seg(t,4.4,4.9)
    if b>0:
        fade_in(c,lambda ov: (ImageDraw.Draw(ov).rounded_rectangle([110,410,650,500],20,fill=WHITE),
            ctext(ImageDraw.Draw(ov),380,420,"trained only on healthy targets,",F(28,"SemiBold"),MU),
            ctext(ImageDraw.Draw(ov),380,456,"so it paints the patient healthy",F(28,"Bold"),INK)),b)
    return c
def collapse(t):
    c,d=canvas()
    ctext(d,380,36,"Each model trains on the last one’s output",F(28,"Bold"),INK)
    x0,x1,base=70,690,400
    def curve(sig,col,wid):
        pts=[(x0+(x1-x0)*i/199, base-150*math.exp(-((-3.2+6.4*i/199)**2)/(2*sig*sig))*(1/sig)**0.5) for i in range(200)]
        d.line(pts,fill=col,width=wid)
    d.line([(x0,base),(x1,base)],fill=MU,width=3)
    curve(1.0,(37,89,184),6)
    g=seg(t,0.8,4.6); sig=1.0-0.65*g
    if g>0: curve(sig,RD,6)
    gen=int(round(g*9))
    tail=1-seg(t,1.6,3.6)
    for xx in (x0+70,x1-70):
        col=tuple(int(237+(v-237)*tail) for v in (37,89,184))
        d.ellipse([xx-12,base-40,xx+12,base-16],fill=col)
        ctext(d,xx,base+14,"rare",F(26,"SemiBold"),col)
    if g>0:
        d.rounded_rectangle([520,80,700,130],14,fill=RD); ctext(d,610,88,f"generation {gen}",F(26,"Bold"),WHITE)
    d.rounded_rectangle([80,470,110,496],6,fill=(37,89,184)); d.text((120,466),"real data",font=F(26,"SemiBold"),fill=MU)
    d.rounded_rectangle([300,470,330,496],6,fill=RD); d.text((340,466),"later generations: tails gone",font=F(26,"SemiBold"),fill=RD)
    return c
FN={"liver":liver,"fair":fair,"halluc":halluc,"collapse":collapse}
def render(name):
    f=FN[name]; out=f"av_{name}.mp4"
    p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",out+".tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    for i in range(int(T*FPS)): p.stdin.write(flat(f(i/FPS)).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(out+".tmp.mp4",out); flat(f(6.5)).save(f"av_{name}_poster.png")
if __name__=="__main__":
    if sys.argv[1]=="test":
        ts=[1.0,2.6,4.2,6.5]; im=Image.new("RGB",(W*4,H*4))
        for r,n in enumerate(FN):
            for k,tt in enumerate(ts): im.paste(flat(FN[n](tt)),(k*W,r*H))
        im.resize((W*2,H*2)).save("anim_test.png")
    else: render(sys.argv[1])
