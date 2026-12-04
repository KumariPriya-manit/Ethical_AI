import sys; sys.path.insert(0, "/home/claude/xai")
from common import *

W, H, T = 1664, 520, 12.0

def card(d, x0, x1, title, sub, red=False):
    d.rounded_rectangle((x0, 10, x1, 510), 20, fill=(255, 255, 255), outline=RED if red else LINE, width=3 if red else 2)
    d.text((x0+24, 30), title, font=MONO(22), fill=RED if red else INK)
    d.text((x0+24, 64), sub, font=F(22, "Medium"), fill=GREY)

def vbar(d, x, base, w, val, vmax, h, col, label, vtxt, p, neg=False):
    hh = h*abs(val)/vmax*p
    if not neg: d.rounded_rectangle((x, base-hh, x+w, base), 8, fill=col)
    else: d.rounded_rectangle((x, base, x+w, base+hh), 8, fill=col)
    if p > 0.95:
        ty = base-hh-40 if not neg else base+hh+6
        d.text((x+w/2, ty), vtxt, font=F(32, "Bold"), fill=col, anchor="ma")
    d.text((x+w/2, base+(12 if not neg else -40) if not neg else base-36), label, font=F(22, "SemiBold"), fill=INK, anchor="ma")

def frame(t):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    # panel 1
    if t > 0.2:
        card(d, 10, 560, "HUMAN + AI TEAM", "302 raters · 13,428 skin-lesion ratings")
        base = 420
        p1 = ease((t-0.6)/0.9); p2 = ease((t-1.6)/0.9)
        d.line((60, base, 520, base), fill=INK, width=2)
        vbar(d, 110, base, 140, 63.6, 80, 280, GREY, "Doctor alone", "63.6%", p1)
        vbar(d, 320, base, 140, 77.0, 80, 280, GREEN, "Doctor + AI", "77.0%", p2)
        if t > 2.7:
            d.rounded_rectangle((40, 100, 220, 144), 12, fill=GREEN)
            d.text((130, 122), "+13.3 points", font=F(24, "Bold"), fill="white", anchor="mm")
    # panel 2
    if t > 3.4:
        card(d, 580, 1110, "WHEN THE AI IS WRONG", "change in accuracy · 155 raters", red=True)
        zero = 300
        d.line((620, zero, 1070, zero), fill=INK, width=2)
        p1 = ease((t-3.8)/0.8); p2 = ease((t-4.8)/0.8)
        hh = 160*9.5/10*p1
        d.rounded_rectangle((680, zero-hh, 820, zero), 8, fill=GREEN)
        if p1 > 0.95: d.text((750, zero-hh-40), "+9.5", font=F(32, "Bold"), fill=GREEN, anchor="ma")
        d.text((750, zero+12), "Correct AI", font=F(22, "SemiBold"), fill=INK, anchor="ma")
        hh2 = 160*6.3/10*p2
        d.rounded_rectangle((880, zero, 1020, zero+hh2), 8, fill=RED)
        if p2 > 0.95: d.text((950, zero+hh2+6), "−6.3", font=F(32, "Bold"), fill=RED, anchor="ma")
        d.text((950, zero-36), "Misleading AI", font=F(22, "SemiBold"), fill=INK, anchor="ma")
        if t > 5.8:
            d.text((845, 470), "Experts were fooled too", font=F(24, "Bold"), fill=RED, anchor="ma")
    # panel 3
    if t > 6.4:
        card(d, 1130, 1654, "WHO FOLLOWS THE AI?", "changed their first diagnosis after AI advice")
        base = 420
        d.line((1180, base, 1610, base), fill=INK, width=2)
        p1 = ease((t-6.8)/0.8); p2 = ease((t-7.6)/0.8)
        vbar(d, 1220, base, 150, 26.0, 30, 260, AMBER, "Least experienced", "26.0%", p1)
        vbar(d, 1420, base, 150, 14.7, 30, 260, BLUE, "Experts", "14.7%", p2)
    return im

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for tt in map(float, sys.argv[1:]): frame(tt).save(f"/home/claude/xai/hitl_{tt}.png")
        sys.exit()
    render(frame, W, H, T, "/home/claude/xai/hitl", 11.8)
