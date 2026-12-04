import numpy as np
from PIL import Image
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from scipy.special import softmax
d=load_digits(); X=d.data/16.0; y=d.target
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.3,random_state=0,stratify=y)
clf=LogisticRegression(C=1.0,max_iter=5000).fit(Xtr,ytr)
W=clf.coef_; b=clf.intercept_
def probs(Z): return softmax(Z@W.T+b,axis=1)
def grad(Z,yy): P=probs(Z); Y=np.eye(10)[yy]; return (P-Y)@W
im=Image.open('/mnt/user-data/uploads/fe6dd0f9-image.png').convert('L'); a=np.array(im)
c0,c1=419,443
ink=(a[:,c0:c1+1]<160)
rows=np.where(ink.any(1))[0]; r0,r1=rows[0],rows[-1]
print("bbox",c0,c1,r0,r1)
def to8(r0,r1,c0,c1,mode):
    crop=255-a[r0:r1+1,c0:c1+1].astype(float)   # ink high
    ci=Image.fromarray(crop.astype(np.uint8))
    h,w=crop.shape
    if mode=="stretch": big=ci.resize((32,32),Image.BILINEAR)
    else:
        s=32/max(h,w); nw,nh=max(1,round(w*s)),max(1,round(h*s)); big=Image.new("L",(32,32),0); big.paste(ci.resize((nw,nh),Image.BILINEAR),((32-nw)//2,(32-nh)//2))
    B=(np.array(big)>100).astype(float)
    return B.reshape(8,4,8,4).mean((1,3)).reshape(1,64)
for mode in ["stretch","aspect"]:
    x=to8(r0,r1,c0,c1,mode); p=probs(x)[0]; print(mode, p.argmax(), round(p.max(),3), np.round(p,2))
x=to8(r0,r1,c0,c1,"stretch")
for e in np.arange(0.02,0.4,0.02):
    xa=np.clip(x+e*np.sign(grad(x,np.array([4]))),0,1); p=probs(xa)[0]
    print(round(e,2), p.argmax(), round(p.max(),3), round(p[4],3))
