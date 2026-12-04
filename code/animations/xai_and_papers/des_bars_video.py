import sys; sys.path.insert(0,'/home/claude/xai')
from common import *
W,H=1000,352
groups=[("Stable Diffusion v1.5",[("no defence",78.04,(170,174,184)),("AdvUnlearn (best before)",1.44,(140,146,160)),("DES",0.52,GREEN)]),
        ("FLUX.1",[("no defence",56.38,(170,174,184)),("EraseAnything (best before)",43.23,(140,146,160)),("DES",8.86,GREEN)])]
def mix(c,p,bg=(255,255,255)): return tuple(int(bg[k]+(c[k]-bg[k])*p) for k in range(3))
X0,X1=330,860
sx=lambda v:X0+v/100*(X1-X0)
def frame(t):
    im=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,W-2,H-2),18,outline=LINE,width=2)
    d.text((20,16),"ADVERSARIAL PROMPTS THAT STILL GET THROUGH (TABLE 2)",font=MONO(17),fill=RED)
    y=56; k=0
    for gname,rows in groups:
        d.text((20,y),gname,font=F(20,"Bold"),fill=INK); y+=32
        for lab,v,c in rows:
            p=ease((t-0.3-k*0.35)/0.6); k+=1
            d.text((36,y+13),lab,font=F(17,"SemiBold" if lab=="DES" else "Medium"),fill=INK if lab=="DES" else GREY,anchor='lm')
            d.rounded_rectangle((X0,y,X0+max(4,(sx(v)-X0)*p),y+26),5,fill=mix(c,p))
            if p>0.95: d.text((max(sx(v),X0+4)+8,y+13),f"{v:.2f}%",font=F(18,"Bold"),fill=GREEN if lab=="DES" else GREY,anchor='lm')
            y+=34
        y+=14
    return im
if len(sys.argv)>1: frame(float(sys.argv[1])).save('b.png')
else: render(frame,W,H,3.5,"bars",3.3)
