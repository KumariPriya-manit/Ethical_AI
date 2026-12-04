import sys, math; sys.path.insert(0, "/home/claude/xai")
from common import *
W,H,T=1500,420,10.0
BGD=(18,24,38); CY=(0,229,255); PK=(255,64,129); YL=(255,214,0); GN=(0,230,118); WH=(240,244,250)
NODES=[("AI predicts","label + confidence",CY),("Explains","heat map, reasons",YL),("Human checks","accept or override",PK),("Feedback","errors fix the model",GN)]
def frame(t):
    im=Image.new("RGB",(W,H),BGD); d=ImageDraw.Draw(im,"RGBA")
    cx=[150,550,950,1350]; cy=200
    # loop path
    for i in range(4):
        a=ease((t-0.3-i*0.8)/0.6)
        if a<=0: continue
        x=cx[i]; lab,sub,col=NODES[i]
        r=int(110*a)
        for g in range(6,0,-1): d.ellipse((x-r-g*4,cy-r-g*4,x+r+g*4,cy+r+g*4),outline=col+(int(25*a),),width=4)
        d.ellipse((x-r,cy-r,x+r,cy+r),fill=(28,36,56),outline=col,width=4)
        if a>0.9:
            d.text((x,cy-14),lab,font=F(28,"Bold"),fill=WH,anchor="mm")
            d.text((x,cy+22),sub,font=F(20,"Medium"),fill=col,anchor="mm")
        if i<3:
            arrow(d,x+118,cy,cx[i+1]-118,cy,ease((t-0.8-i*0.8)/0.5),col=WH,w=4)
    # return path
    p=ease((t-3.6)/1.0)
    if p>0:
        pts=[(1350,312),(1350,370),(150,370),(150,312)]
        L=[0,58,58+1200,58+1200+58]; tot=L[-1]; cur=p*tot
        seg=[]
        for j in range(3):
            if cur>L[j]:
                f=min(1,(cur-L[j])/(L[j+1]-L[j])); a,b=pts[j],pts[j+1]
                d.line((a[0],a[1],a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f),fill=GN,width=4)
        if p>=1: d.polygon([(150,306),(140,324),(160,324)],fill=GN)
        if p>0.5: d.text((750,370),"retrain",font=F(22,"Bold"),fill=GN,anchor="mm",stroke_width=6,stroke_fill=BGD)
    # moving dot
    if t>4.8:
        s=((t-4.8)*0.35)%1
        tot=4*400+200
        pos=s*tot
        if pos<1200: x=150+pos; y=cy-120*0
        else: x=None
        if x is not None:
            d.ellipse((x-9,cy-130-9,x+9,cy-130+9),fill=YL)
    return im
if __name__=="__main__":
    if len(sys.argv)>1:
        for tt in map(float,sys.argv[1:]): frame(tt).save(f"/home/claude/xai/div_{tt}.png")
        sys.exit()
    render(frame,W,H,T,"/home/claude/xai/div",9.8)
