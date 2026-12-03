"""Reproduce every computed figure in the deck (KL, forward/reverse KL, JSD vs W1,
FGSM demo, FGSM vs PGD, saliency sanity check, exact SHAP).
Run: python code/make_figures.py   (needs numpy, scipy, scikit-learn, matplotlib)
"""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.manifold import TSNE
from scipy.special import softmax, logsumexp
from scipy.optimize import minimize
import itertools, json, os
os.makedirs("figures", exist_ok=True)

BG="#F6F3EC"; INK="#1B2233"; MUTED="#5A6275"; GRID="#DDD8CC"
BLUE="#2F6BD8"; ORANGE="#D9662F"; TEAL="#2E9E8A"; GREY="#A9A59B"
plt.rcParams.update({"figure.facecolor":BG,"axes.facecolor":BG,"savefig.facecolor":BG,
 "font.size":15,"axes.edgecolor":GRID,"axes.labelcolor":MUTED,"xtick.color":MUTED,"ytick.color":MUTED,
 "axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.color":GRID,"grid.linewidth":0.8,
 "text.color":INK,"axes.titlecolor":INK,"axes.titlesize":17,"legend.frameon":False,"lines.linewidth":2.4})
div=LinearSegmentedColormap.from_list("bo",[BLUE,"#ECE8DF",ORANGE])
gray=LinearSegmentedColormap.from_list("g",[BG,INK])
out={}
def save(fig,name):
    fig.savefig(f"figures/{name}.png",dpi=200,bbox_inches="tight",pad_inches=0.15); plt.close(fig)

# ---------- F1 KL between two Gaussians
x=np.linspace(-5,7,2000)
def npdf(x,m,s): return np.exp(-(x-m)**2/(2*s*s))/(s*np.sqrt(2*np.pi))
p=npdf(x,0,1); q=npdf(x,1.5,1.5)
kl=lambda m1,s1,m2,s2: np.log(s2/s1)+(s1**2+(m1-m2)**2)/(2*s2**2)-0.5
kpq=kl(0,1,1.5,1.5); kqp=kl(1.5,1.5,0,1); out["kl"]=[kpq,kqp]
fig,ax=plt.subplots(1,2,figsize=(10,4.4))
ax[0].plot(x,p,color=BLUE,label="P = N(0, 1)"); ax[0].plot(x,q,color=ORANGE,label="Q = N(1.5, 1.5²)")
ax[0].set_title("Two distributions"); ax[0].legend(loc="upper right",fontsize=13); ax[0].set_xlabel("x")
ig=p*np.log(p/q)
ax[1].fill_between(x,ig,color=BLUE,alpha=.25,lw=0); ax[1].plot(x,ig,color=BLUE)
ax[1].axhline(0,color=MUTED,lw=1)
ax[1].set_title(f"Integrand p·log(p/q):  KL(P‖Q) = {kpq:.2f} nats"); ax[1].set_xlabel("x")
ax[1].text(3.2,0.12,f"KL(Q‖P) = {kqp:.2f} nats\n(not symmetric)",fontsize=13,color=MUTED)
fig.tight_layout(); save(fig,"kl_gaussians")

# ---------- F2 forward vs reverse KL
x=np.linspace(-9,9,4000); dx=x[1]-x[0]
P=0.5*npdf(x,-3,.8)+0.5*npdf(x,3,.8)
mu_f=0; sd_f=np.sqrt(np.sum(P*x*x)*dx)
def rev(th):
    m,ls=th; s=np.exp(ls); qq=npdf(x,m,s)+1e-300
    return np.sum(qq*(np.log(qq)-np.log(P+1e-300)))*dx
r=minimize(rev,[2.0,0.0]); mu_r,sd_r=r.x[0],np.exp(r.x[1])
fig,ax=plt.subplots(figsize=(10,4.6))
ax.fill_between(x,P,color=GREY,alpha=.35,lw=0,label="Data P (two modes)")
ax.plot(x,npdf(x,mu_f,sd_f),color=BLUE,label=f"min KL(P‖Q): mode-covering, μ={mu_f:.1f}, σ={sd_f:.2f}")
ax.plot(x,npdf(x,mu_r,sd_r),color=ORANGE,ls="--",label=f"min KL(Q‖P): mode-seeking, μ={mu_r:.1f}, σ={sd_r:.2f}")
ax.set_xlabel("x"); ax.set_ylabel("density"); ax.legend(loc="upper left",fontsize=12.5); ax.set_ylim(0,0.62)
fig.tight_layout(); save(fig,"forward_reverse_kl"); out["rev"]=[mu_r,sd_r,sd_f]

# ---------- F3 JSD saturation vs Wasserstein
x=np.linspace(-1,7,8000); dx=x[1]-x[0]; s=0.05
th=np.linspace(0,5,120); J=[]
for t in th:
    a=npdf(x,0,s); b=npdf(x,t,s); m=(a+b)/2
    J.append(0.5*np.sum(a*np.log((a+1e-300)/(m+1e-300)))*dx+0.5*np.sum(b*np.log((b+1e-300)/(m+1e-300)))*dx)
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
ax[0].plot(th,J,color=ORANGE); ax[0].axhline(np.log(2),color=MUTED,lw=1,ls=":")
ax[0].text(2.2,np.log(2)-0.09,"log 2 ≈ 0.693: flat, gradient ≈ 0",fontsize=12.5,color=MUTED)
ax[0].set_title("Jensen–Shannon divergence"); ax[0].set_xlabel("shift θ between P and Q"); ax[0].set_ylim(0,0.8)
ax[1].plot(th,th,color=BLUE); ax[1].set_title("Wasserstein-1 distance"); ax[1].set_xlabel("shift θ between P and Q")
ax[1].text(0.3,4,"grows with θ:\nuseful gradient everywhere",fontsize=12.5,color=MUTED)
fig.tight_layout(); save(fig,"jsd_vs_wasserstein")

# ---------- digits model
d=load_digits(); X=d.data/16.0; y=d.target
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.3,random_state=0,stratify=y)
clf=LogisticRegression(C=1.0,max_iter=5000).fit(Xtr,ytr)
W=clf.coef_; b=clf.intercept_
acc=clf.score(Xte,yte); out["clean_acc"]=acc
def probs(Z): return softmax(Z@W.T+b,axis=1)
def grad(Z,yy):
    P=probs(Z); Y=np.eye(10)[yy]; return (P-Y)@W
def fgsm(Z,yy,e): return np.clip(Z+e*np.sign(grad(Z,yy)),0,1)
def pgd(Z,yy,e,steps=20,seed=0):
    rng=np.random.default_rng(seed); a=e/4
    A=np.clip(Z+rng.uniform(-e,e,Z.shape),0,1)
    for _ in range(steps):
        A=A+a*np.sign(grad(A,yy)); A=np.clip(np.clip(A,Z-e,Z+e),0,1)
    return A
# FGSM demo: pick a confident 3
P0=probs(Xte); idx=[i for i in range(len(yte)) if yte[i]==3 and P0[i].argmax()==3]
i=max(idx,key=lambda k:P0[k,3]); x0=Xte[i:i+1]
for e in np.arange(0.02,0.5,0.01):
    xa=fgsm(x0,np.array([3]),e)
    if probs(xa).argmax()!=3: break
pa=probs(xa)[0]; pr=pa.argmax(); eps_demo=round(float(e),2)
out["fgsm_demo"]=dict(eps=eps_demo,orig_conf=float(P0[i,3]),adv_pred=int(pr),adv_conf=float(pa[pr]),adv_conf3=float(pa[3]))
fig,ax=plt.subplots(1,3,figsize=(10.5,4.1))
for a in ax: a.grid(False); a.set_xticks([]); a.set_yticks([])
ax[0].imshow(x0.reshape(8,8),cmap=gray,vmin=0,vmax=1,interpolation="nearest")
ax[0].set_title(f"Input x: “3” ({P0[i,3]*100:.1f}%)")
ax[1].imshow(np.sign(grad(x0,np.array([3]))).reshape(8,8),cmap=div,vmin=-1,vmax=1,interpolation="nearest")
ax[1].set_title(f"ε · sign(∇ₓL),  ε = {eps_demo}")
ax[2].imshow(xa.reshape(8,8),cmap=gray,vmin=0,vmax=1,interpolation="nearest")
ax[2].set_title(f"x + δ: “{pr}” ({pa[pr]*100:.1f}%)")
fig.tight_layout(); save(fig,"fgsm_demo")

# ---------- FGSM vs PGD curve
eps=np.linspace(0,0.3,13); fa=[];pa_=[]
for e in eps:
    fa.append((probs(fgsm(Xte,yte,e)).argmax(1)==yte).mean() if e>0 else acc)
    pa_.append((probs(pgd(Xte,yte,e)).argmax(1)==yte).mean() if e>0 else acc)
out["curve"]={"eps":eps.tolist(),"fgsm":fa,"pgd":pa_}
fig,ax=plt.subplots(figsize=(10,4.8))
ax.plot(eps,np.array(fa)*100,color=BLUE,marker="o",ms=7,label="FGSM (one step)")
ax.plot(eps,np.array(pa_)*100,color=ORANGE,marker="s",ms=7,label="PGD (20 steps, random start)")
ax.set_xlabel("perturbation budget ε  (L∞, pixels in [0, 1])"); ax.set_ylabel("test accuracy (%)")
ax.set_ylim(0,100); ax.legend(loc="upper right",fontsize=13)
fig.tight_layout(); save(fig,"fgsm_vs_pgd")

# ---------- saliency + sanity check
rng=np.random.default_rng(1); Wr=rng.normal(0,np.std(W),W.shape)
sel=[]
for c in [0,2,4,7]:
    sel.append([k for k in range(len(yte)) if yte[k]==c and P0[k].argmax()==c][0])
fig,ax=plt.subplots(3,4,figsize=(10,7.6))
for j,k in enumerate(sel):
    xx=Xte[k]; c=yte[k]
    s1=xx*W[c]; s2=xx*Wr[c]
    for r_,(img,cm,v) in enumerate([(xx,gray,(0,1)),(s1,div,None),(s2,div,None)]):
        a=ax[r_,j]; a.grid(False); a.set_xticks([]); a.set_yticks([])
        if v is None: m=np.abs(img).max(); v=(-m,m)
        a.imshow(img.reshape(8,8),cmap=cm,vmin=v[0],vmax=v[1],interpolation="nearest")
ax[0,0].set_ylabel("input",fontsize=15,color=INK); ax[1,0].set_ylabel("trained model",fontsize=15,color=INK); ax[2,0].set_ylabel("random weights",fontsize=15,color=INK)
fig.tight_layout(); save(fig,"saliency_sanity")

# ---------- SHAP exact on a toy loan model
feat=["Income (₹ lakh/yr)","Credit history (yrs)","Debt-to-income","Missed payments"]
rng=np.random.default_rng(7); n=500
bg=np.column_stack([rng.lognormal(np.log(8),0.5,n),rng.uniform(0,15,n),rng.uniform(0.05,0.7,n),rng.poisson(1.0,n)])
def f(Z):
    z=-1.0+0.18*Z[:,0]+0.12*Z[:,1]-4.0*Z[:,2]-0.6*Z[:,3]+0.25*Z[:,0]*(Z[:,2]<0.3)
    return 1/(1+np.exp(-z))
xq=np.array([14.0,3.0,0.55,2.0])
M=4; phi=np.zeros(M)
from math import factorial
def v(S):
    Z=bg.copy(); 
    for j in S: Z[:,j]=xq[j]
    return f(Z).mean()
for j in range(M):
    others=[k for k in range(M) if k!=j]
    for r_ in range(M):
        for S in itertools.combinations(others,r_):
            w=factorial(len(S))*factorial(M-len(S)-1)/factorial(M)
            phi[j]+=w*(v(list(S)+[j])-v(list(S)))
base=v([]); fx=f(xq[None])[0]
out["shap"]=dict(base=base,fx=fx,phi=phi.tolist(),check=base+phi.sum())
fig,ax=plt.subplots(figsize=(10,4.8))
order=np.argsort(-np.abs(phi)); cur=base; ys=[]
labels=[f"{feat[j]} = {xq[j]:g}" for j in order]
for r_,j in enumerate(order):
    yy=len(order)-r_
    col=ORANGE if phi[j]<0 else BLUE
    ax.barh(yy,phi[j],left=cur,color=col,height=0.6)
    ax.text(cur+phi[j]+(0.006 if phi[j]>0 else -0.006),yy,f"{phi[j]:+.3f}",va="center",ha="left" if phi[j]>0 else "right",fontsize=14,color=INK,bbox=dict(fc=BG,ec="none",pad=1.5),zorder=5)
    cur+=phi[j]
ax.set_yticks(range(len(order),0,-1)); ax.set_yticklabels(labels,fontsize=14,color=INK)
ax.axvline(base,color=MUTED,lw=1,ls=":"); ax.axvline(fx,color=INK,lw=1.2,zorder=0)
ax.set_xlabel("predicted probability of approval")
ax.text(base,len(order)+0.75,f"E[f(x)] = {base:.3f}",ha="center",fontsize=13,color=MUTED,bbox=dict(fc=BG,ec="none",pad=1.5))
ax.text(fx,-0.15,f"f(x) = {fx:.3f}",ha="center",fontsize=13,color=INK,bbox=dict(fc=BG,ec="none",pad=1.5))
ax.set_ylim(-0.4,len(order)+1.2); ax.set_xlim(0.08,0.52); ax.grid(axis="y",visible=False)
fig.tight_layout(); save(fig,"shap_waterfall")

# ---------- t-SNE on digits
json.dump(out,open("figures/numbers.json","w"),indent=1,default=float)
print(json.dumps(out,indent=1,default=float))
