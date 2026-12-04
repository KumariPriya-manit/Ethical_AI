import sys; sys.path.insert(0,'/home/claude/xai')
from common import *
W,H=1000,510
idx=[5,6,7,8,11,13]
truth=[["Drama","Romance"],["Biography","Drama"],["Adventure","Comedy","Fantasy"],["Comedy","Fantasy"],["Action","Drama","Sci-Fi"],["Drama","Romance","Sci-Fi"]]
pred=[["Action","Horror"],["Action","Adventure","Sci-Fi"],["Drama","Horror","Mystery"],["Drama","Mystery"],["Biography","Drama","Mystery"],["Biography","Crime","Drama"]]
PW,PH,G=150,222,18
posters=[]
for i in idx:
    im=Image.open(f'/home/claude/p4/im13/x-{i:03d}.png').convert('RGB')
    r=PW/PH; w,h=im.size
    if w/h>r: nw=int(h*r); im=im.crop(((w-nw)//2,0,(w-nw)//2+nw,h))
    else: nh=int(w/r); im=im.crop((0,(h-nh)//2,w,(h-nh)//2+nh))
    posters.append(im.resize((PW,PH),Image.LANCZOS))
PY=140; f18=F(18); f17=F(17,"Bold")
def chip(base,x,y,txt,fill,tc,a,outline=None):
    if a<=0: return
    lay=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.rounded_rectangle((x,y,x+PW,y+28),radius=14,fill=fill+(int(255*a),),outline=(outline+(int(255*a),)) if outline else None,width=2)
    tw=d.textlength(txt,font=f18); d.text((x+(PW-tw)/2,y+3),txt,font=f18,fill=tc+(int(255*a),))
    base.alpha_composite(lay)
def frame(t):
    im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im)
    a=ease((t-1.0)/0.5)
    d.text((5,0),"TRUE GENRES (IMDb)",font=f17,fill=GREY+(int(255*max(a,0)),))
    b=ease((t-2.8)/0.5)
    if b>0:
        d.text((5,372),"MODEL SAID",font=f17,fill=GREY)
        x=150; d.rounded_rectangle((x,376,x+16,392),radius=4,fill=RED); d.text((x+22,372),"wrong",font=f17,fill=GREY)
        x=250; d.rounded_rectangle((x,376,x+16,392),radius=4,fill=GREEN); d.text((x+22,372),"also true",font=f17,fill=GREY)
    for k in range(6):
        x=5+k*(PW+G)
        p=ease((t-0.15*k)/0.6)
        if p>0:
            pi=posters[k].copy().convert('RGBA'); pi.putalpha(int(255*p))
            im.alpha_composite(pi,(x,int(PY+20*(1-p))))
            d=ImageDraw.Draw(im); d.rectangle((x,PY,x+PW-1,PY+PH-1),outline=LINE+(int(255*p),),width=2)
        tr=truth[k]; y0=PY-12-len(tr)*34
        for j,g in enumerate(tr):
            chip(im,x,y0+j*34,g,(255,255,255),INK,ease((t-1.2-0.1*k-0.05*j)/0.4),outline=LINE)
        for j,g in enumerate(pred[k]):
            ok=g in tr
            chip(im,x,402+j*34,g,GREEN if ok else RED,(255,255,255),ease((t-3.2-0.55*k-0.12*j)/0.3))
    return im
render(frame,W,H,9.5,'/home/claude/mp/gv',9.0)
