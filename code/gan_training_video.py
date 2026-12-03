import numpy as np, pickle, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1600,900; FPS=30
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="Medium": ImageFont.truetype(I+f"Inter-{w}.otf",s)
INK=(18,24,38); MU=(74,82,99); LINE=(208,214,226); BG=(255,255,255)
PK=(208,18,127); CY=(0,132,180); TE=(14,124,134); RD=(200,40,40); OR=(232,135,30)
run=pickle.load(open("/home/claude/gantrain/run.pkl","rb")); log=np.array(run["log"]); snaps=run["snaps"]
CK=[0,250,500,1000,2000,4000,8000,12000]
L=lambda n: Image.open(n+".png").convert("RGBA")
real=Image.open("/home/claude/lloydmeta/olivetti-png/images/image-0.png").convert("L")
def face(a,size): 
    im=Image.fromarray(((a+1)*127.5).clip(0,255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
    return im.resize((size,size),Image.BICUBIC)
def put(c,im,x,y,alpha=1.0,center=False):
    if alpha<1: im=im.copy(); a=np.asarray(im.split()[3]).astype(float)*alpha; im.putalpha(Image.fromarray(a.astype(np.uint8)))
    if center: x-=im.width//2; y-=im.height//2
    c.alpha_composite(im,(int(x),int(y)))
def scaled(n,s): im=L(n); return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
lab={k:scaled(k,.8) for k in ["lz","lG","lGz","lx","lD"]}
lab2={k:scaled(k,.75) for k in ["lLD","lLG","ldx","ldg"]}
fw={c:scaled(f"fw_{c}",.75) for c in CK}; up={c:scaled(f"up_{c}",.75) for c in CK}; bw=scaled("bw",.75)
noise=Image.new("RGB",(130,130)); dn=ImageDraw.Draw(noise); r=np.random.default_rng(5)
for i in range(8):
    for j in range(8): v=int(r.uniform(40,235)); dn.rectangle([j*16+2,i*16+2,j*16+15,i*16+15],fill=(v,v,v))
# geometry
Z=(110,330); GX=(250,430); FK=(560,380); RL=(560,170); DX=(760,960); SC=(1010,190,1265,430); GRID=(1300,120)
def poly_point(pts,t):
    seg=[np.hypot(*(np.array(b)-np.array(a))) for a,b in zip(pts,pts[1:])]; Ltot=sum(seg); d=t*Ltot
    for (a,b),s in zip(zip(pts,pts[1:]),seg):
        if d<=s: f=d/s; return (a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
        d-=s
    return pts[-1]
PF=[(Z[0]+65,Z[1]),(GX[0],Z[1]),(GX[1],Z[1]),(FK[0]-70,FK[1]),(FK[0]+70,FK[1]),(DX[0],330),(DX[1],290),(SC[0],290)]
PR=[(RL[0]+70,RL[1]),(DX[0],250)]
PB=[(860,410),(860,520),(340,520),(340,440)]
def trap(d,x0,x1,cy,hl,hr,col,glow=0):
    pts=[(x0,cy-hl),(x1,cy-hr),(x1,cy+hr),(x0,cy+hl)]
    fill=tuple(int(255-(255-c)*(0.12+0.25*glow)) for c in col)
    d.polygon(pts,fill=fill,outline=col,width=5)
def frame(k,f):
    # k: round index 0..7, f: frame within round 0..59; phase
    c=CK[k]; nxt=CK[min(k+1,7)]
    phase="forward" if f<24 else ("backward" if f<42 else "update")
    if k==7 and f>=42: phase="done"
    upd=(phase=="update" and f>=50)
    cur=nxt if upd else c
    im=Image.new("RGBA",(W,H),BG+(255,)); d=ImageDraw.Draw(im)
    # header
    stepshow=cur
    d.text((40,28),f"Training step {stepshow:,}",font=F(46,"Bold"),fill=INK)
    ptxt={"forward":("FORWARD PASS",TE),"backward":("BACKWARD PASS",RD),"update":("UPDATE",OR),"done":("TRAINED: 12,000 STEPS",INK)}[phase]
    bw_=F(34,"Bold"); tw=d.textlength(ptxt[0],font=bw_)
    d.rounded_rectangle([1560-tw-60,24,1560,84],10,fill=ptxt[1]); d.text((1560-tw-30,33),ptxt[0],font=bw_,fill=(255,255,255))
    # connectors
    for pts in (PF,PR): d.line(pts,fill=LINE,width=5)
    d.line(PB,fill=(240,200,200),width=5)
    # nodes
    put(im,noise.convert("RGBA"),Z[0]-65,Z[1]-65); put(im,lab["lz"],Z[0],Z[1]+90,center=True)
    gl_g= 1 if phase=="update" and (f//4)%2==0 else 0
    trap(d,GX[0],GX[1],Z[1],70,130,PK,gl_g); put(im,lab["lG"],(GX[0]+GX[1])/2,Z[1],center=True)
    s=snaps[cur]
    fk=face(s['s'][0],140).convert("RGBA"); d.rectangle([FK[0]-74,FK[1]-74,FK[0]+74,FK[1]+74],outline=PK,width=4); put(im,fk,FK[0]-70,FK[1]-70); put(im,lab["lGz"],FK[0],FK[1]+105,center=True)
    rl=real.resize((140,140),Image.BICUBIC).convert("RGBA"); d.rectangle([RL[0]-74,RL[1]-74,RL[0]+74,RL[1]+74],outline=CY,width=4); put(im,rl,RL[0]-70,RL[1]-70); put(im,lab["lx"],RL[0]-110,RL[1],center=True)
    trap(d,DX[0],DX[1],290,140,60,CY,gl_g); put(im,lab["lD"],(DX[0]+DX[1])/2,290,center=True)
    # score panel
    x0,y0,x1,y1=SC; d.rounded_rectangle(SC,14,fill=(246,248,251),outline=LINE,width=3)
    d.text((x0+20,y0+14),"D says P(real)",font=F(26,"SemiBold"),fill=INK)
    show=(phase!="forward") or f>=20
    for j,(nm,val,col) in enumerate([("ldx",s['dx'],CY),("ldg",s['dg'],PK)]):
        yy=y0+58+j*80; put(im,lab2[nm],x0+20,yy)
        bx=x0+20; by=yy+50
        d.rounded_rectangle([bx,by,x1-80,by+16],8,fill=(225,229,236))
        if show: d.rounded_rectangle([bx,by,bx+(x1-80-bx)*val,by+16],8,fill=col); d.text((x1-70,by-10),f"{val:.2f}",font=F(26,"SemiBold"),fill=INK)
    # pulses
    if phase=="forward":
        t=f/23
        for pts,col in ((PF,TE),(PR,TE)):
            p=poly_point(pts,min(1,t*(1.0 if pts is PF else 1.6)))
            d.ellipse([p[0]-14,p[1]-14,p[0]+14,p[1]+14],fill=col)
    if phase=="backward":
        t=(f-24)/17; p=poly_point(PB,t); d.ellipse([p[0]-14,p[1]-14,p[0]+14,p[1]+14],fill=RD)
        d.line(PB[:2] if t<0.2 else PB,fill=RD,width=5) if False else None
    if phase=="backward":
        d.line(PB,fill=RD,width=5); 
    # grid of samples
    gx,gy=GRID; d.text((gx,gy-6),"16 samples of G(z)",font=F(24,"Medium"),fill=MU)
    for q in range(16):
        fi=face(s['s'][q],60).convert("RGBA"); put(im,fi,gx+(q%4)*66,gy+30+(q//4)*66)
    # text panel
    d.rounded_rectangle([30,600,1075,870],14,fill=(238,242,247))
    rows=[("Forward:",fw[cur],"forward",TE),("Backward:",bw,"backward",RD),("Update:",up[nxt if phase in("update","done") else c],"update",OR)]
    for j,(t_,img,ph,col) in enumerate(rows):
        act= ph==phase or phase=="done"
        a=1.0 if act else 0.3
        cc=col if act else (170,176,190)
        d.text((50,628+j*82),t_,font=F(26,"SemiBold"),fill=cc)
        put(im,img,182,626+j*82-4,alpha=a)
    # loss chart
    cx0,cy0,cx1,cy1=1140,640,1480,810
    d.line([(cx0,cy0),(cx0,cy1),(cx1,cy1)],fill=MU,width=2)
    for v in (1,2,3):
        yy=cy1-(cy1-cy0)*v/3.5; d.line([(cx0,yy),(cx1,yy)],fill=(232,235,240),width=1); d.text((cx0-24,yy-12),str(v),font=F(20,"Regular"),fill=MU)
    d.text((cx0+110,cy1+34),"training step",font=F(20,"Regular"),fill=MU)
    for st in (0,6000,12000): d.text((cx0+(cx1-cx0)*st/12000-10,cy1+6),f"{st//1000}k" if st else "0",font=F(18,"Regular"),fill=MU)
    lim=c
    if phase=="update": lim=c+(nxt-c)*min(1,(f-42)/14)
    if phase=="done": lim=12000
    # smoothed series
    ks=10; sx=log[:,0]; ld=np.array([log[max(0,i-ks+1):i+1,1].mean() for i in range(len(log))]); lg=np.array([log[max(0,i-ks+1):i+1,2].mean() for i in range(len(log))])
    m=sx<=lim
    if m.sum()>1:
        for ser,col in ((ld,CY),(lg,PK)):
            pts=[(cx0+(cx1-cx0)*x/12000,cy1-(cy1-cy0)*min(y,3.5)/3.5) for x,y in zip(sx[m],ser[m])]
            d.line(pts,fill=col,width=3)
    put(im,lab2["lLD"],cx1+10,cy1-(cy1-cy0)*0.65/3.5-30); put(im,lab2["lLG"],cx1+10,cy1-(cy1-cy0)*2.7/3.5-30)
    d.text((cx0,cy0-36),"losses (smoothed)",font=F(22,"Medium"),fill=MU)
    return im.convert("RGB")
if __name__=="__main__":
    if sys.argv[1]=="test":
        for k,f in [(0,10),(3,30),(5,48),(7,55)]: frame(k,f).save(f"t_{k}_{f}.png")
    else:
        p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","gan_train.tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for k in range(8):
            for f in range(60): p.stdin.write(frame(k,f).tobytes())
        last=frame(7,59)
        for _ in range(45): p.stdin.write(last.tobytes())
        p.stdin.close(); print(p.wait())
