from v import *
lab={k:L(k,.75) for k in ["pd","pg","ds","x"]}; lab["m"]=L("m",.62)
lab.update({k:L(k,.6) for k in ["klm1","klm2","jsd","l4"]}); lab["cg"]=L("cg",.56)
P=pdata(xs); dx=xs[1]-xs[0]
def KL(p,q): m=(p>1e-12); return float(np.sum(p[m]*np.log(p[m]/q[m]))*dx)
NM=240; NH=60; NF=20+NM+NH
def frame(t):
    u=min(1,max(0,(t-20)/NM)); u=u*u*(3-2*u)
    G=pg(xs,u); M=0.5*(P+G); Ds=P/(P+G)
    c=Image.new("RGBA",(W,H),BG+(255,)); d=ImageDraw.Draw(c)
    axes(d,c,lab,dax=True)
    d.line([(X0,pyD(0.5)),(X1,pyD(0.5))],fill=(200,230,215),width=2)
    curve(d,py(M),GY,w=4,dash=True)
    curve(d,py(P),BL); curve(d,py(G),PK,w=5)
    d.line([(px(x),pyD(v)) for x,v in zip(xs,Ds)],fill=GR,width=5)
    put(c,lab["pd"],px(-3.9),py(0.30)); put(c,lab["pg"],px(3.9),py(0.26))
    d.line([(X0+150,24),(X0+200,24)],fill=GR,width=6); put(c,lab["ds"],X0+208,-4)
    for k in range(0,48,14): d.line([(X0+420+k,24),(X0+427+k,24)],fill=GY,width=4)
    put(c,lab["m"],X0+480,2)
    k1=KL(P,M); k2=KL(G,M); js=0.5*(k1+k2); cg=-np.log(4)+2*js
    R=950; y=10
    for nm,v,col in (("klm1",k1,BL),("klm2",k2,PK),("jsd",js,INK)):
        put(c,lab[nm],R,y); d.text((R+370,y+8),f"= {v:.3f}",font=F(32,"SemiBold"),fill=col); y+=74
    put(c,lab["cg"],R,y+4); d.text((R+lab["cg"].width+12,y+10),f"= {cg:+.2f}",font=F(32,"Bold"),fill=GR)
    # bar of C(G) vs -log 4
    B0,B1,BY=980,1560,420
    lo,hi=-1.45,0.05
    X=lambda v: B0+(v-lo)/(hi-lo)*(B1-B0)
    d.rounded_rectangle([B0,BY,B1,BY+34],12,fill=(236,232,222))
    d.rounded_rectangle([B0,BY,X(cg),BY+34],12,fill=GR)
    xl=X(-np.log(4)); 
    for k in range(BY-20,BY+56,12): d.line([(xl,k),(xl,k+6)],fill=INK,width=3)
    put(c,lab["l4"],xl-10,BY+50); d.text((xl+150,BY+56),"= −1.386, the minimum",font=F(26,"Medium"),fill=MU)
    d.text((B0+60,BY-40),"C(G)",font=F(26,"SemiBold"),fill=MU)
    if t>=20+NM: d.text((990,BY+100) if False else (B0,BY-80),"p_g = p_data  ⇒  JSD = 0" if False else "",font=F(26),fill=INK)
    return c.convert("RGB")
if __name__=="__main__":
    if sys.argv[1]=="test": [frame(t).save(f"s2_{t}.png") for t in (10,150,NF-1)]
    else: print(save("step2.mp4",NF,frame))
