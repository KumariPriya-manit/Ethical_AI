import sys; sys.path.insert(0, "/home/claude/xai"); sys.path.insert(0, "/home/claude/xai/cam")
from common import *
import numpy as np
from matplotlib import cm
from cam import load, gradcam
from viz import overlay
from sklearn.datasets import load_digits

W, H, T = 1664, 580, 11.0
x2 = np.load("/home/claude/xai/cam/x2.npy")
GC = overlay(x2, gradcam(load("/home/claude/xai/cam/net_fixed.pt"), x2)["L"], 120)
Z = np.load("/home/claude/xai/tsne_digits.npy"); _, Y = load_digits(return_X_y=True)

def shap_thumb(s=(150, 120)):
    im = Image.new("RGB", s, (255, 255, 255)); d = ImageDraw.Draw(im)
    vals = [.147, -.081, -.269, -.091]
    X = lambda v: 8+(v-0.12)/(0.66-0.12)*134
    x = 0.473
    d.line((X(0.473), 4, X(0.473), 116), fill=GREY, width=1)
    for i, v in enumerate(vals):
        y = 10+i*26; x0, x1 = X(x), X(x+v)
        d.rectangle((min(x0, x1), y, max(x0, x1), y+18), fill=GREEN if v > 0 else RED)
        x += v
    return im

def tsne_thumb(s=150):
    im = Image.new("RGB", (s, s), (255, 255, 255)); d = ImageDraw.Draw(im)
    mn, mx = Z.min(0), Z.max(0)
    for (a, b), c in zip(Z[::3], Y[::3]):
        px = 6+(a-mn[0])/(mx[0]-mn[0])*(s-12); py = 6+(b-mn[1])/(mx[1]-mn[1])*(s-12)
        col = tuple(int(255*v) for v in cm.tab10(c)[:3])
        d.ellipse((px-1.6, py-1.6, px+1.6, py+1.6), fill=col)
    return im

def score_thumb(s=(150, 120)):
    im = Image.new("RGB", s, (255, 255, 255)); d = ImageDraw.Draw(im)
    rows = [("age > 60", "+2"), ("prior > 2", "+3"), ("employed", "−1")]
    for i, (a, b) in enumerate(rows):
        d.text((8, 10+i*30), a, font=F(18, "Medium"), fill=INK)
        d.text((140, 10+i*30), b, font=F(18, "Bold"), fill=BLUE, anchor="ra")
    d.line((8, 100, 142, 100), fill=INK, width=2)
    return im

def cbm_thumb(s=(150, 120)):
    im = Image.new("RGB", s, (255, 255, 255)); d = ImageDraw.Draw(im)
    rows = [("irregular", 0.9), ("ruler", 0.0), ("dark spot", 0.7)]
    for i, (a, v) in enumerate(rows):
        y = 8+i*34
        d.text((4, y), a, font=F(15, "Medium"), fill=INK)
        d.rectangle((4, y+20, 4+int(84*v), y+28), fill=GREEN if v > 0 else LINE)
        if v == 0: d.rectangle((4, y+20, 88, y+28), outline=LINE)
    d.line((94, 60, 108, 60), fill=INK, width=2)
    d.polygon([(108, 54), (116, 60), (108, 66)], fill=INK)
    d.text((122, 60), "M", font=F(22, "Bold"), fill=RED, anchor="lm")
    return im

THUMBS = [GC, shap_thumb(), tsne_thumb(120), cbm_thumb()]
LEAVES = [("WHERE DID IT LOOK?", "Grad-CAM → AttnLRP (transformers)", "Achtibat et al., ICML 2024"),
          ("WHICH INPUTS MATTERED?", "SHAP → FastSHAP (one forward pass)", "Jethani et al., ICLR 2022"),
          ("WHAT DID IT LEARN?", "t-SNE → sparse autoencoders", "Gao et al., ICLR 2025 · 16M features"),
          ("NO BLACK BOX AT ALL", "concept bottleneck models", "Oikarinen et al., ICLR 2023")]

def frame(t):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    # root
    a = ease((t-0.2)/0.5)
    if a > 0:
        d.rounded_rectangle((10, 230, 300, 350), 20, fill=INK)
        d.text((155, 270), "EXPLAIN", font=MONO(24), fill=(246, 243, 236), anchor="mm")
        d.text((155, 310), "a model's decision", font=F(24, "Medium"), fill=(246, 243, 236), anchor="mm")
    # branches
    br = [("POST-HOC", "explain a trained black box", 150, BLUE), ("BY DESIGN", "the model is the explanation", 470, GREEN)]
    for i, (lab, sub, y, col) in enumerate(br):
        p = ease((t-0.8-0.5*i)/0.5)
        if p <= 0: continue
        arrow(d, 300, 290, 400, y, p, col=INK, w=3)
        if p >= 1:
            d.rounded_rectangle((410, y-55, 760, y+55), 18, fill=(255, 255, 255), outline=col, width=3)
            d.text((430, y-38), lab, font=MONO(24), fill=col)
            d.text((430, y+2), sub, font=F(22, "Medium"), fill=INK)
    # leaves
    ys = [60, 200, 340, 470]
    for i, (q, m, scope) in enumerate(LEAVES):
        p = ease((t-2.2-0.9*i)/0.6)
        if p <= 0: continue
        src_y = 150 if i < 3 else 470
        col = BLUE if i < 3 else GREEN
        arrow(d, 760, src_y, 840, ys[i]+12, p, col=INK, w=3)
        if p < 1: continue
        y = ys[i]-50
        d.rounded_rectangle((850, y, 1654, y+125), 18, fill=(255, 255, 255), outline=LINE, width=2)
        th = THUMBS[i]
        im.paste(th, (866, y+(125-th.size[1])//2))
        d.text((1036, y+18), q, font=MONO(22), fill=col)
        d.text((1036, y+54), m, font=F(28, "Bold"), fill=INK)
        d.text((1036, y+90), scope, font=F(22, "Bold"), fill=RED)
        d.rounded_rectangle((1580, y+14, 1640, y+48), 12, fill=RED)
        d.text((1610, y+31), "A*", font=F(22, "Bold"), fill=(255, 255, 255), anchor="mm")
    return im

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for tt in map(float, sys.argv[1:]): frame(tt).save(f"/home/claude/xai/tax_{tt}.png")
        sys.exit()
    render(frame, W, H, T, "/home/claude/xai/tax", 10.8)
