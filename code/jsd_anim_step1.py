from v import *
lab={k:L(k,.75) for k in ["pd","pg","ds","x","y"]}; lab.update({k:L(k,.62) for k in ["a","b","fy","ystar"]})
P=pdata(xs); G=g1(xs); Ds=P/(P+G)
NS=210; NH=45; NF=NS+NH
def frame(t):
    c=Image.new("RGBA",(W,H),BG+(255,)); d=ImageDraw.Draw(c)
    axes(d,c,lab,dax=True)
    d.line([(X0,pyD(0.5)),(X1,pyD(0.5))],fill=(200,230,215),width=2)
    curve(d,py(P),BL); curve(d,py(G),PK)
    put(c,lab["pd"],px(-3.9),py(0.30)); put(c,lab["pg"],px(3.6),py(0.30))
    d.line([(X0+330,24),(X0+390,24)],fill=GR,width=6); put(c,lab["ds"],X0+400,-4)
    u=min(1,t/NS); i=int(5+u*(len(xs)-11))
    pts=[(px(x),pyD(v)) for x,v in zip(xs[:i+1],Ds[:i+1])]
    if len(pts)>1: d.line(pts,fill=GR,width=6)
    x=xs[i]; a=P[i]; b=G[i]; ys=a/(a+b)
    d.line([(px(x),TOP),(px(x),BASE)],fill=GY,width=2)
    for v,col in ((py(a),BL),(py(b),PK),(pyD(ys),GR)): d.ellipse([px(x)-11,v-11,px(x)+11,v+11],fill=col)
    # right panel
    R0,R1,RT,RB=1010,1540,330,540
    put(c,lab["fy"],960,0)
    put(c,lab["a"],960,66); d.text((960+lab["a"].width+12,70),f"= {a:.3f}",font=F(30,"SemiBold"),fill=INK)
    put(c,lab["b"],960,128); d.text((960+lab["b"].width+12,132),f"= {b:.3f}",font=F(30,"SemiBold"),fill=INK)
    put(c,lab["ystar"],960,186); d.text((960+lab["ystar"].width+14,206),f"= {ys:.2f}",font=F(32,"Bold"),fill=GR)
    yy=np.linspace(0.01,0.99,300); f=a*np.log(yy)+b*np.log(1-yy)
    fmax=a*np.log(ys)+b*np.log(1-ys); fmin=f.min()
    Yf=lambda v: RT+(fmax-v)/(fmax-fmin+1e-12)*(RB-RT-10)+6
    d.line([(R0,RB),(R1,RB)],fill=MU,width=3); d.line([(R0,RT-10),(R0,RB)],fill=MU,width=3)
    d.line([(R0+(R1-R0)*y,Yf(v)) for y,v in zip(yy,f)],fill=INK,width=5)
    xs_=R0+(R1-R0)*ys
    for k in range(int(Yf(fmax)),RB,14): d.line([(xs_,k),(xs_,k+7)],fill=GR,width=3)
    d.ellipse([xs_-13,Yf(fmax)-13,xs_+13,Yf(fmax)+13],fill=GR)
    put(c,lab["y"],R1+10,RB-24); d.text((R0-8,RB+8),"0",font=F(26,"Regular"),fill=MU); d.text((R1-14,RB+8),"1",font=F(26,"Regular"),fill=MU)
    d.text((xs_-12,RB+8),"y*",font=F(26,"SemiBold"),fill=GR) if 0.08<ys<0.92 else None
    return c.convert("RGB")
if __name__=="__main__":
    if sys.argv[1]=="test": [frame(t).save(f"s1_{t}.png") for t in (60,150)]
    else: print(save("step1.mp4",NF,frame))
