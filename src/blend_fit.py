"""Jointly compress two learned expressions using training cases only."""
import os
for v in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[v]='1'
import numpy as np,sys,json,time
from joint_fit import base,score,stats,mixfit,sparsify
import environment as env, alt_pool as P, polar_design
def data(seed,n):
    e,b,u=env.dataset(seed,n)
    q=e[:,14:50,14:50]*.1
    gate=((q[:,1:]!=q[:,:-1]).sum((1,2))+(q[:,:,1:]!=q[:,:,:-1]).sum((1,2))>=630)
    return [(np.stack([polar_design.basis(e[i],b[i]) for i in np.where(gate==r)[0]]),q[gate==r],u[gate==r,14:50,14:50]) for r in (0,1)]
def train(n=650,nd=500):
    t=time.perf_counter()
    tr=data(30271,n)
    va=data(42397,nd)
    init=sum(mixfit(*d,[],[]) for d in tr)
    print('basis',time.perf_counter()-t,flush=True)
    hist=[]
    def assess(idx,c,p,tag):
        scores=[score(P.readout(base(A,idx,c),q,*w),u) for (A,q,u),w in zip(va,p)]
        m=np.array([.8,.2])@np.array(scores)[:,:2]
        row=dict(indices=idx,weights=c.tolist(),filters=[(j,d.tolist()) for j,d in p],label=tag,n=len(idx)+sum(len(j) for j,d in p),groups=scores,validation=m.tolist())
        print(tag,row['n'],m,[round(q[0],4) for q in scores],round(time.perf_counter()-t,1),flush=True)
        hist.append(row)
    for count,nsm,nr in [(33,6,10),(38,4,7)]:
        idx,c=sparsify(init,count)
        p=[([],np.empty(0))]*2
        assess(idx,c,p,'pruned')
        for step in range(3):
            p=[]
            for r,(A,q,u) in enumerate(tr):
                H=stats(base(A,idx,c),q,u)
                j,d=sparsify(H,(nsm,nr)[r],[i for i in range(1,len(H)) if r or (i-1)%P.WIDTH])
                p.append(([i-1 for i in j],d))
            # Linear readout features are recomputed from the same input, never nested.
            gram=sum(mixfit(A[:,[0]+idx],q,u,*a) for (A,q,u),a in zip(tr,p))
            _,c=sparsify(gram,count)
            assess(idx,c,p,'joint'+str(step+1))
    best=min(hist,key=lambda row:row['validation'][0]+.25*row['validation'][1])
    return dict(train=[30271,n],dev=[42397,nd],trials=hist,winner=best)
if __name__=='__main__':
    out=train()
    with open(sys.argv[1],'x',encoding='utf8') as h:json.dump(out,h,indent=2)
