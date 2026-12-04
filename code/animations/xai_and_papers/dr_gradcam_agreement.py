"""Rough agreement between the four Grad-CAM maps in Fig. A.10 of Karkera et al.,
Neurocomputing 2024 (diabetic retinopathy). Decodes the jet colours of the published
figure back to heat values, keeps the retina disc, and compares models.
Input: the figure image extracted from the paper PDF (pdfimages, page 10)."""
import sys, numpy as np, matplotlib
from itertools import combinations
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
cb = [(0,172),(239,411),(490,661),(740,912),(1021,1192)]   # tile columns
rb = [(0,177),(205,381),(408,585),(613,789),(816,992)]     # tile rows (row 0 = fundus)
lut = matplotlib.colormaps['jet'](np.linspace(0,1,256))[:,:3]*255
models = ['ViT','DeiT','BEiT','CaiT']; stages = ['negative','mild','moderate','severe','proliferative']
N = 24; yy, xx = np.mgrid[0:N,0:N]; mask = ((xx-(N-1)/2)**2+(yy-(N-1)/2)**2) <= (0.42*N)**2
maps = {}
for ri, m in enumerate(models, 1):
    for ci, s in enumerate(stages):
        (x0,x1),(y0,y1) = cb[ci], rb[ri]
        px = im[y0:y1+1, x0:x1+1].reshape(-1,3)
        h = (((px[:,None,:]-lut[None])**2).sum(2).argmin(1)/255.).reshape(y1-y0+1, x1-x0+1)
        small = np.asarray(Image.fromarray((h*255).astype(np.uint8)).resize((N,N), Image.BILINEAR))/255.
        maps[(m,s)] = small[mask]
r = lambda a,b: np.corrcoef(a,b)[0,1]
def iou(a,b,q=0.9):
    A = a >= np.quantile(a,q); B = b >= np.quantile(b,q); return (A&B).sum()/(A|B).sum()
for s in stages:
    pr = list(combinations(models,2))
    print(f"{s:14s} mean r={np.mean([r(maps[(a,s)],maps[(b,s)]) for a,b in pr]):.2f}  top-10% IoU={np.mean([iou(maps[(a,s)],maps[(b,s)]) for a,b in pr]):.2f}")
same = [r(maps[(a,s)],maps[(b,s)]) for s in stages for a,b in combinations(models,2)]
diff = [r(maps[(m,a)],maps[(m,b)]) for m in models for a,b in combinations(stages,2)]
si = [iou(maps[(a,s)],maps[(b,s)]) for s in stages for a,b in combinations(models,2)]
print(f"same eye, different model: r={np.mean(same):.2f}, IoU={np.mean(si):.2f}; same model, different eye: r={np.mean(diff):.2f}")
