import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="SemiBold": ImageFont.truetype(I+f"Inter-{w}.otf",s)
INK=(18,24,38); MU=(74,82,99); CARD=(237,232,221); WHITE=(255,255,255); RD=(198,40,40); GR=(30,138,90); GRL=(206,232,218); RDL=(246,214,214); PK=(240,40,160)
W,H=760,560
def canvas():
    c=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(c); d.rounded_rectangle([0,0,W-1,H-1],40,fill=CARD); return c,d
def ctext(d,x,y,t,f,col): d.text((x-d.textlength(t,font=f)/2,y),t,font=f,fill=col)
def arrow(d,x0,y,x1,col=MU,w=10):
    d.line([(x0,y),(x1-18,y)],fill=col,width=w); d.polygon([(x1,y),(x1-24,y-16),(x1-24,y+16)],fill=col)
def ct_tile(c,x,y,s,seed,lesion=True,synth=False):
    rng=np.random.default_rng(seed)
    t=Image.new("L",(s,s),40); td=ImageDraw.Draw(t)
    td.ellipse([s*0.08,s*0.1,s*0.92,s*0.9],fill=110)
    if lesion:
        r=s*(0.12+0.08*rng.random()); cx=s*(0.35+0.3*rng.random()); cy=s*(0.35+0.3*rng.random())
        td.ellipse([cx-r,cy-r,cx+r,cy+r],fill=int(60+60*rng.random()))
    n=(rng.random((s,s))*30).astype(np.uint8)
    t=Image.fromarray(np.clip(np.array(t,dtype=int)+n-15,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    tile=Image.merge("RGB",[t,t,t])
    m=Image.new("L",(s,s),0); ImageDraw.Draw(m).rounded_rectangle([0,0,s-1,s-1],8,fill=255)
    c.paste(tile,(x,y),m)
    if synth: ImageDraw.Draw(c).rounded_rectangle([x,y,x+s-1,y+s-1],8,outline=GR,width=4)
def brain(c,x,y,s,tumour):
    t=Image.new("L",(s,s),20); td=ImageDraw.Draw(t)
    td.ellipse([s*0.12,s*0.06,s*0.88,s*0.94],fill=150); td.ellipse([s*0.2,s*0.14,s*0.8,s*0.86],fill=115)
    td.line([(s*0.5,s*0.14),(s*0.5,s*0.86)],fill=70,width=4)
    for k in range(6):
        a=k/6*math.pi*2; td.arc([s*0.28,s*0.24,s*0.72,s*0.76],math.degrees(a),math.degrees(a)+30,fill=90,width=3)
    if tumour: td.ellipse([s*0.56,s*0.3,s*0.74,s*0.48],fill=235)
    t=t.filter(ImageFilter.GaussianBlur(1.5)); m=Image.new("L",(s,s),0); ImageDraw.Draw(m).rounded_rectangle([0,0,s-1,s-1],14,fill=255)
    c.paste(Image.merge("RGB",[t,t,t]),(x,y),m)
# 1 liver lesions
c,d=canvas()
ctext(d,130,44,"182 real CT",F(28,"Bold"),INK); ctext(d,130,80,"lesions",F(28,"Bold"),INK)
for k in range(3): ct_tile(c,60+k*22,130+k*22,96,k)
arrow(d,240,215,300)
d.rounded_rectangle([302,165,402,265],20,fill=INK); ctext(d,352,198,"GAN",F(32,"Bold"),WHITE)
arrow(d,408,215,468)
ctext(d,600,44,"+ synthetic",F(28,"Bold"),GR); ctext(d,600,80,"lesions",F(28,"Bold"),GR)
for i in range(3):
    for j in range(3): ct_tile(c,486+j*86,122+i*62 if False else 120+i*66,60,10+i*3+j,synth=True)
# bars
d=ImageDraw.Draw(c)
d.text((60,318),"Sensitivity",font=F(30,"Bold"),fill=INK)
for y,v,col,lab in [(380,78.6,(150,158,172),"real only"),(450,85.7,GR,"+ synthetic")]:
    d.text((60,y+6),lab,font=F(26,"SemiBold"),fill=MU)
    L=(v-50)*10; d.rounded_rectangle([230,y,230+L,y+44],10,fill=col)
    d.text((242+L,y+4),f"{v}%",font=F(30,"Bold"),fill=INK)
c.save("au_liver.png")
# 2 fairness
c,d=canvas()
ctext(d,380,36,"Training images per patient group",F(28,"Bold"),INK)
tones=[(245,220,195),(225,185,150),(190,140,100),(140,95,65),(95,60,40)]
real=[300,240,120,50,25]; syn=[0,0,90,170,190]
base=420; bw=86; x0=110
for i,(tc,r,s) in enumerate(zip(tones,real,syn)):
    x=x0+i*112
    d.rounded_rectangle([x,base-r,x+bw,base],8,fill=(150,158,172))
    if s:
        d.rounded_rectangle([x,base-r-s,x+bw,base-r-4],8,fill=GRL,outline=GR,width=4)
    gx=x+bw/2; d.ellipse([gx-12,base+14,gx+12,base+38],fill=MU); d.chord([gx-24,base+40,gx+24,base+88],180,360,fill=MU)
d.rounded_rectangle([110,490,140,516],6,fill=(150,158,172)); d.text((150,488),"real",font=F(26,"SemiBold"),fill=MU)
d.rounded_rectangle([250,490,280,516],6,fill=GRL,outline=GR,width=4); d.text((290,488),"diffusion-made",font=F(26,"SemiBold"),fill=GR)
c.save("au_fair.png")
# 3 hallucinated tumour removal
c,d=canvas()
brain(c,40,120,200,True); brain(c,520,120,200,False)
d=ImageDraw.Draw(c)
d.ellipse([40+200*0.52,120+200*0.26,40+200*0.78,120+200*0.52],outline=PK,width=5)
d.ellipse([520+200*0.52,120+200*0.26,520+200*0.78,120+200*0.52],outline=RD,width=5)
d.line([(520+200*0.54,120+200*0.28),(520+200*0.76,120+200*0.5)],fill=RD,width=5)
ctext(d,140,60,"real scan",F(30,"Bold"),INK); ctext(d,620,60,"translated",F(30,"Bold"),RD)
arrow(d,256,220,318)
d.rounded_rectangle([322,160,438,280],20,fill=INK); ctext(d,380,186,"Cycle",F(28,"Bold"),WHITE); ctext(d,380,222,"GAN",F(28,"Bold"),WHITE)
arrow(d,444,220,506)
ctext(d,140,340,"tumour",F(28,"SemiBold"),INK); ctext(d,620,340,"tumour gone",F(28,"Bold"),RD)
d.rounded_rectangle([110,410,650,500],20,fill=WHITE)
ctext(d,380,420,"trained only on healthy targets,",F(28,"SemiBold"),MU); ctext(d,380,456,"so it paints the patient healthy",F(28,"Bold"),INK)
c.save("au_halluc.png")
# 4 model collapse
c,d=canvas()
ctext(d,380,36,"Each model trains on the last one’s output",F(28,"Bold"),INK)
x0,x1,base=70,690,400
def curve(sig,col,wid):
    pts=[]
    for i in range(200):
        u=-3.2+6.4*i/199; x=x0+(x1-x0)*i/199; y=base-150*math.exp(-u*u/(2*sig*sig))*(1/sig)**0.5
        pts.append((x,y))
    d.line(pts,fill=col,width=wid)
d.line([(x0,base),(x1,base)],fill=MU,width=3)
curve(1.0,(37,89,184),6); curve(0.62,(200,120,140),5); curve(0.35,RD,6)
# tails
for xx in (x0+70,x1-70): d.ellipse([xx-12,base-40,xx+12,base-16],fill=(37,89,184))
ctext(d,x0+70,base+14,"rare",F(26,"SemiBold"),(37,89,184)); ctext(d,x1-70,base+14,"rare",F(26,"SemiBold"),(37,89,184))
d.rounded_rectangle([80,470,110,496],6,fill=(37,89,184)); d.text((120,466),"real data",font=F(26,"SemiBold"),fill=MU)
d.rounded_rectangle([300,470,330,496],6,fill=RD); d.text((340,466),"generation n: tails gone",font=F(26,"SemiBold"),fill=RD)
c.save("au_collapse.png")
prev=Image.new("RGBA",(W*2+20,H*2+20),(246,243,236,255))
for k,f in enumerate(["au_liver","au_fair","au_halluc","au_collapse"]):
    prev.alpha_composite(Image.open(f+".png"),((k%2)*(W+20),(k//2)*(H+20)))
prev.convert("RGB").resize((W+10,H+10)).save("prev.png")
