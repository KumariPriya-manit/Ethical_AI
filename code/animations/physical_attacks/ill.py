import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
I="/usr/share/fonts/opentype/inter/"
F=lambda s,w="SemiBold": ImageFont.truetype(I+f"Inter-{w}.otf",s)
INK=(18,24,38); MU=(74,82,99); CARD=(237,232,221); WHITE=(255,255,255); RD=(198,40,40); GR=(30,138,90); OR=(242,137,90); BL=(37,89,184); STOP=(200,30,40)
W,H=760,560
def canvas():
    c=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(c); d.rounded_rectangle([0,0,W-1,H-1],40,fill=CARD); return c,d
def ctext(d,x,y,t,f,col): d.text((x-d.textlength(t,font=f)/2,y),t,font=f,fill=col)
def arrow(d,x0,y,x1,col=MU,w=10):
    d.line([(x0,y),(x1-18,y)],fill=col,width=w); d.polygon([(x1,y),(x1-26,y-17),(x1-26,y+17)],fill=col)
def aisays(d,cx,y,text,col):
    ctext(d,cx,y,"AI sees",F(36,"SemiBold"),MU)
    f=F(44,"Bold"); w=d.textlength(text,font=f)+50
    d.rounded_rectangle([cx-w/2,y+50,cx+w/2,y+122],36,fill=col); ctext(d,cx,y+60,text,f,WHITE)
def speed_sign(d,x,y,w,h,num,big=56):
    d.rounded_rectangle([x,y,x+w,y+h],18,fill=WHITE,outline=INK,width=6)
    ctext(d,x+w/2,y+18,"SPEED",F(34,"Bold"),INK); ctext(d,x+w/2,y+56,"LIMIT",F(34,"Bold"),INK)
    ctext(d,x+w/2,y+100,num,F(big*2,"Bold"),INK)
# 1 stop sign
c,d=canvas()
cx,cy,r=210,260,170
pts=[(cx+r*math.cos(math.pi/8+k*math.pi/4),cy+r*math.sin(math.pi/8+k*math.pi/4)) for k in range(8)]
d.polygon(pts,fill=STOP); pts2=[(cx+(r-14)*math.cos(math.pi/8+k*math.pi/4),cy+(r-14)*math.sin(math.pi/8+k*math.pi/4)) for k in range(8)]
d.polygon(pts2,outline=WHITE,width=6)
ctext(d,cx,cy-50,"STOP",F(96,"Bold"),WHITE)
for (x,y,ww,hh,col) in [(120,150,70,22,INK),(240,150,70,22,WHITE),(130,330,70,22,WHITE),(240,330,70,22,INK)]:
    d.rectangle([x,y,x+ww,y+hh],fill=col)
ctext(d,cx,470,"+ 4 stickers",F(40,"Bold"),INK)
arrow(d,400,260,460)
speed_sign(d,500,110,220,250,"45",50)
aisays(d,610,390,"Limit 45",RD)
c.save("ph_stop.png")
# 2 tape 35 -> 85
c,d=canvas()
speed_sign(d,50,70,240,280,"35",54)
# tape across middle of 3
f=F(108,"Bold"); tw=d.textlength("35",font=f); x0=50+120-tw/2
bb=d.textbbox((x0,170),"3",font=f)
my=(bb[1]+bb[3])/2; d.rectangle([bb[0]-4,my-7,bb[0]+(bb[2]-bb[0])*0.55,my+7],fill=INK)
d.ellipse([bb[0]-30,my-34,bb[0]+50,my+34],outline=(240,40,160),width=5)
ctext(d,170,380,"+ 2-inch tape",F(40,"Bold"),INK)
arrow(d,320,220,390)
# dashboard gauge
gx,gy,gr=575,230,150
d.ellipse([gx-gr,gy-gr,gx+gr,gy+gr],fill=INK)
d.arc([gx-gr+18,gy-gr+18,gx+gr-18,gy+gr-18],140,400,fill=(80,90,110),width=14)
d.arc([gx-gr+18,gy-gr+18,gx+gr-18,gy+gr-18],140,330,fill=RD,width=14)
ctext(d,gx,gy-60,"85",F(110,"Bold"),WHITE); ctext(d,gx,gy+66,"mph",F(36,"SemiBold"),(200,206,220))
aisays(d,575,390,"Limit 85",RD)
c.save("ph_tape.png")
# 3 glasses
c,d=canvas()
fx,fy=200,250
d.chord([fx-150,fy+80,fx+150,fy+330],180,360,fill=(70,80,100))
d.rectangle([fx-28,fy+40,fx+28,fy+100],fill=(205,165,130))
d.ellipse([fx-95,fy-130,fx+95,fy+95],fill=(222,180,145))
d.chord([fx-100,fy-145,fx+100,fy-10],180,360,fill=(50,38,30))
# colourful glasses
rng=np.random.default_rng(4); pal=[(240,40,160),(0,190,235),(250,200,40),(30,180,90),(120,60,220),(240,120,40)]
for sx in (-48,48):
    x0,y0,x1,y1=fx+sx-46,fy-40,fx+sx+46,fy+12
    d.rounded_rectangle([x0,y0,x1,y1],16,outline=(40,40,40),width=3)
    for k in range(26):
        a=k/26*2*math.pi; px=(x0+x1)/2+42*math.cos(a); py=(y0+y1)/2+24*math.sin(a)
        d.ellipse([px-8,py-8,px+8,py+8],fill=pal[rng.integers(0,6)])
    d.ellipse([fx+sx-8,fy-22,fx+sx+8,fy-6],fill=(40,30,30))
d.line([(fx-2,fy-14),(fx+2,fy-14)],fill=pal[0],width=8)
d.arc([fx-28,fy+30,fx+28,fy+62],20,160,fill=(130,45,50),width=5)
ctext(d,fx,470,"printed glasses",F(40,"Bold"),INK)
arrow(d,400,250,460)
# ID card
d.rounded_rectangle([490,110,730,350],20,fill=WHITE,outline=MU,width=4)
d.ellipse([570,140,650,220],fill=(150,158,172)); d.chord([540,225,680,320],180,360,fill=(150,158,172))
ctext(d,610,300,"Person B",F(40,"Bold"),INK)
aisays(d,610,390,"wrong ID",RD)
c.save("ph_glasses.png")
# 4 turtle
c,d=canvas()
tx,ty=210,260
for (lx,ly) in [(-90,60),(90,60),(-90,-40),(90,-40)]:
    d.ellipse([tx+lx-30,ty+ly-22,tx+lx+30,ty+ly+22],fill=(110,140,80))
d.ellipse([tx-25,ty-170,tx+25,ty-110],fill=(110,140,80))
d.ellipse([tx-130,ty-120,tx+130,ty+110],fill=(90,120,60))
for k in range(40):
    a=rng.random()*2*math.pi; rr=rng.random()*100
    px=tx+rr*math.cos(a)*1.1; py=ty-5+rr*math.sin(a)*0.9
    d.ellipse([px-14,py-10,px+14,py+10],fill=pal[rng.integers(0,6)])
ctext(d,tx,430,"3D-printed turtle",F(40,"Bold"),INK)
arrow(d,400,250,460)
# rifle silhouette
d.polygon([(480,250),(700,230),(712,240),(712,256),(560,268),(530,300),(495,300),(510,268),(480,270)],fill=INK)
d.rectangle([600,215,640,232],fill=INK)
aisays(d,600,390,"rifle",RD)
c.save("ph_turtle.png")
prev=Image.new("RGBA",(W*2+20,H*2+20),(246,243,236,255))
for k,f in enumerate(["ph_stop","ph_tape","ph_glasses","ph_turtle"]):
    prev.alpha_composite(Image.open(f+".png"),((k%2)*(W+20),(k//2)*(H+20)))
prev.convert("RGB").resize((W+10,H+10)).save("prev.png")
