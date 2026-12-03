import numpy as np, jax, jax.numpy as jnp, optax, glob, time
from PIL import Image
files=sorted(glob.glob("/home/claude/lloydmeta/olivetti-png/images/*.png"))
R=32
X=np.stack([np.asarray(Image.open(f).convert("L").resize((R,R),Image.LANCZOS),dtype=np.float32)/127.5-1 for f in files]).reshape(len(files),-1)
X=np.concatenate([X, X.reshape(-1,R,R)[:,:,::-1].reshape(len(X),-1)])
print(X.shape)
key=jax.random.PRNGKey(0)
def init(key,sizes):
    ps=[]
    for a,b in zip(sizes,sizes[1:]):
        key,k=jax.random.split(key); ps.append((jax.random.normal(k,(a,b))*np.sqrt(2/a),jnp.zeros(b)))
    return ps
ZD=64
G=init(jax.random.PRNGKey(1),[ZD,256,512,1024,R*R]); D=init(jax.random.PRNGKey(2),[R*R,512,256,1])
lrelu=lambda x: jnp.where(x>0,x,0.2*x)
def gf(p,z):
    h=z
    for W,b in p[:-1]: h=lrelu(h@W+b)
    W,b=p[-1]; return jnp.tanh(h@W+b)
def df(p,x):
    h=x
    for W,b in p[:-1]: h=lrelu(h@W+b)
    W,b=p[-1]; return (h@W+b)[:,0]
og=optax.adam(2e-4,b1=0.5); od=optax.adam(2e-4,b1=0.5)
sg=og.init(G); sd=od.init(D)
def dloss(D,G,x,z,noise):
    f=gf(G,z); x=x+noise
    return jnp.mean(optax.sigmoid_binary_cross_entropy(df(D,x),0.9*jnp.ones(x.shape[0])))+jnp.mean(optax.sigmoid_binary_cross_entropy(df(D,f),jnp.zeros(z.shape[0])))
def gloss(G,D,z):
    return jnp.mean(optax.sigmoid_binary_cross_entropy(df(D,gf(G,z)),jnp.ones(z.shape[0])))
@jax.jit
def step(G,D,sg,sd,x,key):
    k1,k2,k3=jax.random.split(key,3)
    z=jax.random.normal(k1,(x.shape[0],ZD)); noise=0.05*jax.random.normal(k3,x.shape)
    ld,gd=jax.value_and_grad(dloss)(D,G,x,z,noise); u,sd=od.update(gd,sd); D=optax.apply_updates(D,u)
    z=jax.random.normal(k2,(x.shape[0],ZD))
    lg,gg=jax.value_and_grad(gloss)(G,D,z); u,sg=og.update(gg,sg); G=optax.apply_updates(G,u)
    return G,D,sg,sd,ld,lg
rng=np.random.default_rng(0); t=time.time()
zfix=jax.random.normal(jax.random.PRNGKey(9),(16,ZD)); zev=jax.random.normal(jax.random.PRNGKey(11),(400,ZD))
Xall=jnp.array(X[:400]); sig=lambda v: 1/(1+jnp.exp(-v))
log=[]; snaps={}
CK={0,250,500,1000,2000,4000,8000,12000}
def snap(it):
    snaps[it]=dict(s=np.asarray(gf(G,zfix)).reshape(-1,R,R),dx=float(jnp.mean(sig(df(D,Xall)))),dg=float(jnp.mean(sig(df(D,gf(G,zev))))))
snap(0)
for it in range(1,12001):
    idx=rng.integers(0,len(X),64); key,k=jax.random.split(key)
    G,D,sg,sd,ld,lg=step(G,D,sg,sd,jnp.array(X[idx]),k)
    if it%50==0: log.append((it,float(ld),float(lg)))
    if it in CK: snap(it); print(it,snaps[it]['dx'],snaps[it]['dg'])
    if False:
        s=np.asarray(gf(G,zfix)).reshape(-1,R,R)
        grid=np.concatenate([np.concatenate(list(s[r*4:(r+1)*4]),1) for r in range(4)],0)
        Image.fromarray(((grid+1)*127.5).clip(0,255).astype(np.uint8)).resize((4*R*4,4*R*4),Image.NEAREST).save(f"s_{it}.png")
        np.save(f"samples_{it}.npy",s)
        print(it,float(ld),float(lg),round(time.time()-t))
import pickle; pickle.dump(dict(log=log,snaps=snaps),open("run.pkl","wb"))
