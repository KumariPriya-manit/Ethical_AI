import numpy as np, sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
exec(open("model.py").read().split("for mode in")[0])
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="SemiBold": ImageFont.truetype(I+f"Inter-{w}.otf",s)
PAPER=(246,243,236); CARD=(237,232,221); INK=(18,24,38); MU=(74,82,99); GR=(30,138,90); RD=(198,40,40); PK=(208,18,127); BLc=(37,89,184); ORc=(242,137,90); WHITE=(255,255,255)
EPS=0.16
x=to8(r0,r1,c0,c1,"stretch"); xa=np.clip(x+EPS*np.sign(grad(x,np.array([4]))),0,1)
p0=probs(x)[0]; pa=probs(xa)[0]
print("orig",p0.argmax(),p0.max(),"adv",pa.argmax(),pa.max())
delta=(xa-x).reshape(8,8); sg=np.sign(grad(x,np.array([4]))).reshape(8,8)
# perturbed full-res equation
A=a.astype(float).copy(); h=r1-r0+1; w=c1-c0+1
for i in range(8):
    for j in range(8):
        ys=r0+int(round(i*h/8)); ye=r0+int(round((i+1)*h/8)); xs=c0+int(round(j*w/8)); xe=c0+int(round((j+1)*w/8))
        A[ys:ye,xs:xe]=np.clip(A[ys:ye,xs:xe]-delta[i,j]*255,0,255)
EQ0=Image.fromarray(a).convert("RGB"); EQ1=Image.fromarray(A.astype(np.uint8)).convert("RGB")
S=1.85; EW,EH=int(596*S),int(111*S); EX,EY=50,45
EQ0=EQ0.resize((EW,EH),Image.LANCZOS); EQ1=EQ1.resize((EW,EH),Image.LANCZOS)
B4=(EX+c0*S-6,EY+r0*S-6,EX+(c1+1)*S+6,EY+(r1+1)*S+6)
def eqimg(n,k):
    im=Image.open(f"eq/{n}.png").convert("RGBA"); return im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
ANS4=eqimg("ans4",0.95); ANS7=eqimg("ans7",0.95); NL=eqimg("noise",0.42)
W,H=1600,560; FPS=30; T=10.0
ease=lambda u: 0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
seg=lambda t,a_,b_: ease((t-a_)/(b_-a_))
def alpha(img,a_):
    if a_>=1: return img
    im=img.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*a_))); return im
def grid(d,X0,Y0,cs,vals,kind):
    for i in range(8):
        for j in range(8):
            v=vals[i,j]
            if kind=="ink": g=int(255*(1-v)); col=(g,g,g)
            else: col=ORc if v>0 else BLc
            d.rectangle([X0+j*cs,Y0+i*cs,X0+(j+1)*cs-2,Y0+(i+1)*cs-2],fill=col)
def pill(d,x,y,text,col):
    f=F(32,"Bold"); w_=d.textlength(text,font=f)+48
    d.rounded_rectangle([x,y,x+w_,y+58],29,fill=col); d.text((x+24,y+9),text,font=f,fill=WHITE)
GX,GY,CS=1262,92,34
def frame(t):
    im=Image.new("RGBA",(W,H),PAPER+(255,)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([EX-20,EY-20,EX+EW+20,EY+EH+20],24,fill=WHITE)
    m=seg(t,4.2,5.2)
    eqi=EQ0 if m<=0 else Image.blend(EQ0,EQ1,m)
    im.paste(eqi,(EX,EY)); d=ImageDraw.Draw(im)
    d.text((EX-20,EY+EH+28),"INPUT",font=F(28,"Bold"),fill=MU)
    a1=seg(t,0.8,1.3)
    if a1>0: d.rounded_rectangle(B4,10,outline=PK,width=5)
    # right panel
    d.rounded_rectangle([1210,25,1575,535],28,fill=CARD)
    a2=seg(t,1.4,2.0)
    if a2>0:
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
        od.text((1240,40),"model sees (8×8)",font=F(28,"Bold"),fill=INK)
        cur=(x*(1-m)+xa*m).reshape(8,8)
        grid(od,GX,GY,CS,cur,"ink")
        im.alpha_composite(alpha(ov,a2)); d=ImageDraw.Draw(im)
        if a1>0: d.line([(B4[2],B4[1]),(GX,GY)],fill=PK,width=3)
    if t>2.3:
        if m<1: pill(d,1240,390,f"reads 4 · {p0.max()*100:.1f}%",GR)
        else: pill(d,1240,390,f"reads 7 · {pa.max()*100:.1f}%",RD)
        d.text((EX-20,365),"MODEL OUTPUT",font=F(28,"Bold"),fill=GR if m<1 else RD)
        d.rounded_rectangle([EX-20,405,EX+ANS4.width+280,535],22,outline=GR if m<1 else RD,width=4,fill=WHITE)
        im.alpha_composite(ANS4 if m<1 else ANS7,(EX+4,412)); d=ImageDraw.Draw(im)
        mark="✓ correct" if m<1 else "✗ wrong"
        d.text((EX+ANS4.width+30,438),mark,font=F(44,"Bold"),fill=GR if m<1 else RD)
    # noise
    a3=seg(t,3.0,3.6)
    if a3>0 and m<1:
        NX,NY,NC=900,300,20
        bx=NX+(B4[0]+6-NX)*m; by=NY+(B4[1]+6-NY)*m
        cw=NC+((B4[2]-B4[0]-12)/8-NC)*m; ch=NC+((B4[3]-B4[1]-12)/8-NC)*m
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
        for i in range(8):
            for j in range(8):
                col=ORc if sg[i,j]>0 else BLc
                od.rectangle([bx+j*cw,by+i*ch,bx+(j+1)*cw-1,by+(i+1)*ch-1],fill=col+(255,))
        im.alpha_composite(alpha(ov,a3*(1-0.7*m)))
        if m<0.3: im.alpha_composite(alpha(NL,a3*(1-m/0.3)),(NX+80-NL.width//2,NY+8*NC+16))
    return im.convert("RGB")
if __name__=="__main__":
    if sys.argv[1]=="test":
        g=Image.new("RGB",(W,H*3))
        for k,tt in enumerate([2.6,3.9,9]): g.paste(frame(tt),(0,k*H))
        g.resize((W*3//4,H*9//4)).save("test.png")
    else:
        p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart","eq_tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for i in range(int(T*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename("eq_tmp.mp4","eqadv.mp4"); frame(9.5).save("eqadv_poster.png")
