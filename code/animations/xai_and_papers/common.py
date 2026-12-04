import subprocess
from PIL import Image, ImageDraw, ImageFont
BG=(246,243,236); INK=(18,24,38); RED=(198,40,40); GREY=(110,116,128); BLUE=(37,89,184); GREEN=(46,125,50); LINE=(214,210,200); AMBER=(217,142,4)
F=lambda s,w="SemiBold": ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf",s)
MONO=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",s)
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def render(frame,W,H,T,out,poster_t,fps=30):
    p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-",
        "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out+".tmp.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    for i in range(int(T*fps)): p.stdin.write(frame(i/fps).convert('RGB').tobytes())
    p.stdin.close(); p.wait()
    import os; os.replace(out+".tmp.mp4",out+".mp4")
    frame(poster_t).convert('RGB').save(out+"_poster.png")
def arrow(d,x0,y0,x1,y1,p,col=INK,w=4):
    if p<=0: return
    xe=x0+(x1-x0)*p; ye=y0+(y1-y0)*p; d.line((x0,y0,xe,ye),fill=col,width=w)
    if p>=1:
        import math; a=math.atan2(y1-y0,x1-x0); L=14
        d.polygon([(x1+2*math.cos(a),y1+2*math.sin(a)),(x1-L*math.cos(a)+8*math.sin(a),y1-L*math.sin(a)-8*math.cos(a)),(x1-L*math.cos(a)-8*math.sin(a),y1-L*math.sin(a)+8*math.cos(a))],fill=col)
