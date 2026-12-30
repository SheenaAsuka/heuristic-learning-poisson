"""Offline, group-specific feature selection and alternating fits. Deployment needs no fitting."""
import os
for key in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
import numpy as np, sys,json,time
import environment as env, moment_design as M, alt_pool as pool
def setup(seed,n):
    data=env.dataset(seed,n)
    e,b,u=data
    flags=[]
    banks=np.empty((len(e),22,36,36))
    for j in range(len(e)):
        U,T,B=M.prepare(e[j],b[j])
        flags.append(B)
        dx=np.stack(U);dy=np.stack(T).transpose(0,2,1)
        rhs=np.zeros_like(banks[j])
        rhs[1:,:,:-1]-=dx;rhs[1:,:,1:]+=dx
        rhs[1:,:-1]-=dy;rhs[1:,1:]+=dy
        rhs[0]=b[j,14:50,14:50]/100.
        banks[j]=M.op(.1*rhs)
    return [(banks[idx],e[idx,14:50,14:50]*.1,u[idx,14:50,14:50]) for idx in [np.array(flags)==r for r in (0,1)]]
def field(z):
    return np.stack((z[...,2:-2,1:-3]-z[...,2:-2,3:-1],z[...,1:-3,2:-2]-z[...,3:-1,2:-2]),axis=-3)
def calc(X,U,pot=.35):
    d=field(X)
    norm=np.sqrt((field(U)**2).sum((1,2,3)))
    W=d.reshape(*X.shape[:2],-1)/norm[:,None,None]
    Z=(X[:,:,2:-2,2:-2]/U[:,None,2:-2,2:-2]).reshape(*X.shape[:2],-1)/32
    return (W@W.transpose(0,2,1)+pot*(Z@Z.transpose(0,2,1))).sum(axis=0)
def sparsify(G,n,available=None,mandatory=()):
    def solve(ils):
        p=G[ils,0]
        K=G[np.ix_(ils,ils)]
        y=np.linalg.solve(K+np.diag(1.e-10*np.diag(K)+1.e-12),-p)
        return G[0,0]+y@p,y
    if available is None:available=range(1,len(G))
    chosen=list(available)
    while len(chosen)>n:
        chosen=min(([x for x in chosen if x!=i] for i in chosen if i not in mandatory),key=lambda x:solve(x)[0])
    return chosen,solve(chosen)[1]
def base(A,ind,c):
    return A[:,0]+np.einsum('nkij,k->nij',A[:,ind],c)
def score(z,u):
    p=np.mean(abs(z[:,2:-2,2:-2]/u[:,2:-2,2:-2]-1),axis=(-1,-2))
    e=np.sqrt(np.sum(field(z-u)**2,axis=(1,2,3))/np.sum(field(u)**2,axis=(1,2,3)))
    return [100*e.mean(),100*p.mean(),100*np.percentile(e,95)]
def stats(Z,Q,U):
    g=0.
    for i in range(0,len(U),16):
        z=Z[i:i+16];q=Q[i:i+16];u=U[i:i+16]
        x=np.stack([z-u]+[v for k in pool.K for v in pool.library(z,q,k)],axis=1)
        g+=calc(x,u)
    return g
def mixfit(A,Q,U,ii,co):
    gram=0.
    for i in range(0,len(U),12):
        u=U[i:i+12]
        Z=pool.readout(A[i:i+12],Q[i:i+12,None],ii,co)
        Z[:,0]-=u
        gram+=calc(Z,u)
    return gram
def fit(data,dev,r,n,m,epochs=3):
    A,Q,U=data
    V,T,L=dev
    G=mixfit(A,Q,U,[],[])
    inds,c=sparsify(G,n)
    def record(ind,c,j,d):
        z=base(V,ind,c);h=pool.readout(z,T,j,d)
        metric=score(h,L)
        return dict(active=ind,theta=list(c),readout=j,weights=list(d),dev=metric,n=len(c)+len(d))
    hist=[record(inds,c,[],[])]
    for count in range(epochs):
        z=base(A,inds,c)
        H=stats(z,Q,U)
        j,d=sparsify(H,m,[i for i in range(1,len(H)) if r or (i-1)%pool.WIDTH])
        j=[i-1 for i in j]
        gram=mixfit(A,Q,U,j,d)
        inds,c=sparsify(gram,n)
        hist.append(record(inds,c,j,d))
    return hist
def train(n,nd,options,epochs):
    t=time.perf_counter()
    a=setup(30271,n);b=setup(42397,nd)
    trials=[]
    for r in range(2):
        choices=[]
        for p,q in options[r]:
            hist=fit(a[r],b[r],r,p,q,epochs)
            print(r,p,q,np.array([d['dev'][:2] for d in hist]).round(4).tolist(),round(time.perf_counter()-t,2),flush=True)
            choices.extend(hist)
        trials.append(choices)
    def loss(pair):
        return sum(w*(d['dev'][0]+.25*d['dev'][1]) for w,d in zip([.8,.2],pair))
    selected=min(((f,g) for f in trials[0] for g in trials[1] if f['n']+g['n']<=49),key=loss)
    print('SELECT',loss(selected),[r['dev'] for r in selected])
    return dict(train=[30271,n],dev=[42397,nd],trials=trials,selected=selected)

if __name__=='__main__':
    fitlog=train(1000,500,[[(13,6),(16,8),(15,6)],[(14,11),(14,14),(15,15)]],4)
    with open(sys.argv[1],'x',encoding='utf8') as h:json.dump(fitlog,h,indent=2)
