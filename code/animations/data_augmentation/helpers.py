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
