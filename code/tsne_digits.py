"""t-SNE map of the scikit-learn digits used on the t-SNE slide.
Run: python code/tsne_digits.py
"""
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
BG="#F6F3EC"; INK="#1B2233"; MUTED="#5A6275"; GRID="#DDD8CC"; BLUE="#2F6BD8"; ORANGE="#D9662F"; GREY="#B9B4A8"
plt.rcParams.update({"figure.facecolor":BG,"axes.facecolor":BG,"savefig.facecolor":BG,"font.size":15,"text.color":INK})
from sklearn.manifold import TSNE
d=load_digits(); X=d.data/16.0; y=d.target
emb=TSNE(n_components=2,perplexity=30,random_state=0,init="pca").fit_transform(X)
fig,ax=plt.subplots(figsize=(9,7))
for c in range(10):
    m=y==c; col={1:BLUE,8:ORANGE}.get(c,GREY)
    ax.scatter(emb[m,0],emb[m,1],s=16,color=col,edgecolors=BG,linewidths=0.4,alpha=0.95 if c in(1,8) else 0.8)
for c in range(10):
    m=y==c; mx,my=np.median(emb[m],axis=0)
    ax.text(mx,my,str(c),fontsize=24,fontweight="bold",ha="center",va="center",color=INK,
            bbox=dict(boxstyle="circle,pad=0.25",fc=BG,ec=INK if c in (1,8) else GREY,lw=1.5))
ax.set_xticks([]);ax.set_yticks([])
for s in ax.spines.values(): s.set_visible(False)
fig.tight_layout(); fig.savefig("figures/tsne_digits.png",dpi=200,bbox_inches="tight",pad_inches=0.1)
