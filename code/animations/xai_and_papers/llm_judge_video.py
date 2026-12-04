import sys; sys.path.insert(0,'/home/claude/xai')
from common import *
W,H=1664,470
WH=(255,255,255); CREAM=(237,232,221)
FACE=Image.open('/mnt/user-data/uploads/a14b82e7-image.jpg').convert('RGB').resize((84,84),Image.LANCZOS)
def sig(f,w):
    im=Image.open(f).convert('RGB'); im=im.resize((w,int(im.size[1]*w/im.size[0])),Image.LANCZOS); return im.point(lambda v: v if v<200 else 255)
SREF=sig('ref.png',128); SQ=sig('query.png',128)
def mix(c,p,bg=BG): return tuple(int(bg[k]+(c[k]-bg[k])*p) for k in range(3))
def box(d,x0,y0,x1,y1,p,fill=WH,out=LINE,w=2,r=16):
    if p<=0: return
    d.rounded_rectangle((x0,y0,x1,y1),r,fill=mix(fill,p),outline=mix(out,p),width=w)
def step(d,x,n,title,p,col=RED):
    if p<=0: return
    d.ellipse((x,8,x+40,48),fill=mix(col,p)); d.text((x+20,28),str(n),font=F(22,"Bold"),fill=mix(WH,p,col),anchor='mm')
    d.text((x+52,28),title,font=F(24,"Bold"),fill=mix(INK,p),anchor='lm')
def frame(t):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    # step 1: inputs
    p=ease((t-0.2)/0.5); step(d,0,1,"Two verifier answers",p)
    box(d,0,64,380,166,p,CREAM,CREAM)
    if p>0.5:
        im.paste(FACE,(12,73)); d.text((106,74),"Akash Das · same writer?",font=F(16,"SemiBold"),fill=INK)
        for k,(sg,lab) in enumerate([(SREF,"reference"),(SQ,"query")]):
            x=106+k*138; im.paste(sg,(x,98)); d.text((x+64,98+sg.size[1]+2),lab,font=F(13,"Medium"),fill=GREY,anchor='ma')
    q=ease((t-0.7)/0.5); box(d,0,176,380,240,q)
    if q>0: d.text((18,186),"Verifier A",font=F(16,"SemiBold"),fill=mix(GREY,q)); d.text((18,208),"Forged: strokes look different.",font=F(19,"Medium"),fill=mix(INK,q))
    q=ease((t-1.1)/0.5); box(d,0,250,380,314,q)
    if q>0: d.text((18,260),"Verifier B",font=F(16,"SemiBold"),fill=mix(GREY,q)); d.text((18,282),"Genuine: same slant, loops, spacing.",font=F(19,"Medium"),fill=mix(INK,q))
    # step 2: prompt with rubric
    X2=440; a=ease((t-1.8)/0.5)
    arrow(d,388,190,X2-12,190,ease((t-1.6)/0.4),col=INK,w=4)
    step(d,X2,2,"Judge prompt + rubric",a)
    box(d,X2,64,X2+380,310,a)
    if a>0:
        lines=[("You are a fair judge.",INK,"SemiBold"),("Which verifier is right?",INK,"Medium"),("✓ correct verdict",GREEN,"Bold"),("✓ cites visible evidence",GREEN,"Bold"),("✓ allows natural variation",GREEN,"Bold"),("Explain first, then",INK,"Medium"),("say “A”, “B” or “tie”.",INK,"Medium")]
        for i,(s,c,w) in enumerate(lines):
            d.text((X2+20,84+i*31),s,font=F(20,w),fill=mix(c,ease((t-2.0-i*0.12)/0.3)))
    # step 3: judge LLM
    X3=880; b=ease((t-3.2)/0.5)
    arrow(d,X2+388,190,X3-12,190,ease((t-3.0)/0.4),col=INK,w=4)
    step(d,X3,3,"Judge LLM answers",b)
    box(d,X3,64,X3+380,310,b,WH,BLUE,3)
    if b>0:
        d.text((X3+20,82),"🤖" if False else "Reasoning:",font=F(18,"SemiBold"),fill=mix(GREY,b))
        txt=["A gives no evidence; small","shifts are normal. B matches","slant, loops and spacing."]
        for i,s in enumerate(txt): d.text((X3+20,110+i*30),s,font=F(20,"Medium"),fill=mix(INK,ease((t-3.6-i*0.3)/0.3)))
        c=ease((t-4.7)/0.4)
        if c>0:
            d.rounded_rectangle((X3+20,226,X3+360,290),14,fill=mix(BLUE,c))
            d.text((X3+190,258),"Verdict: B",font=F(30,"Bold"),fill=WH,anchor='mm')
    # step 4: swap check
    X4=1320; e=ease((t-5.4)/0.5)
    arrow(d,X3+388,190,X4-12,190,ease((t-5.2)/0.4),col=INK,w=4)
    step(d,X4,4,"Swap A and B",e)
    box(d,X4,64,W-2,310,e)
    if e>0:
        d.text((X4+20,84),"Ask again with the",font=F(20,"Medium"),fill=mix(INK,e))
        d.text((X4+20,112),"order flipped.",font=F(20,"Medium"),fill=mix(INK,e))
        f=ease((t-6.1)/0.4)
        if f>0:
            d.rounded_rectangle((X4+20,152,W-22,200),12,fill=mix(BLUE,f)); d.text(((X4+W-2)//2,176),"Still picks “Genuine”",font=F(20,"Bold"),fill=WH,anchor='mm')
            g=ease((t-6.7)/0.4)
            d.rounded_rectangle((X4+20,216,W-22,290),12,fill=mix(GREEN,g))
            d.text(((X4+W-2)//2,240),"Same verdict",font=F(20,"Bold"),fill=mix(WH,g,GREEN),anchor='mm')
            d.text(((X4+W-2)//2,268),"→ keep it",font=F(20,"Bold"),fill=mix(WH,g,GREEN),anchor='mm')
    # bottom: scale
    h=ease((t-7.4)/0.6)
    if h>0:
        y=338
        d.rounded_rectangle((0,y,W-2,H-2),16,fill=mix(WH,h),outline=mix(LINE,h),width=2)
        d.text((24,y+20),"Repeat for thousands of verifications",font=F(24,"Bold"),fill=mix(INK,h))
        d.text((24,y+58),"→ a cheap, fast way to grade AI verifiers, used instead of human raters",font=F(21,"Medium"),fill=mix(GREY,h))
        k=ease((t-8.0)/0.5)
        if k>0:
            d.text((W-520,y+18),"80%+",font=F(58,"Bold"),fill=mix(BLUE,k))
            d.text((W-330,y+30),"agreement with humans",font=F(19,"SemiBold"),fill=mix(INK,k))
            d.text((W-330,y+56),"(Zheng et al., NeurIPS 2023)",font=F(19,"SemiBold"),fill=mix(INK,k))
            d.text((W-520,y+94),"GPT-4 on MT-Bench: as often as humans agree with each other",font=F(15,"Medium"),fill=mix(GREY,k))
    return im
if len(sys.argv)>1: frame(float(sys.argv[1])).save('j.png')
else: render(frame,W,H,9.5,"judge2",9.3)
