"""Matched explicit, fixed-kernel controls and P403 on identical inputs."""
from pathlib import Path
import numpy as np
import environment as env, p403, fast_policy,flux_policy,alt_policy,mini16,joint49,explicit49,compact49
HERE=Path(__file__).resolve().parent
DEVELOPMENT=[(30271,1500),(42397,600),(803701,50),(803702,150),(1729,100),(8147,100),(8784025938795175771,2000),(895732790658396309,10000)]

def uniform(e,b):return fast_policy.greens(.001*b[14:50,14:50])
def no_readout(e,b):
    r,_,_=explicit49.charge(e,b,explicit49.THETA)
    u=explicit49.green(r)
    return u[2:-2,2:-2],5*(u[2:-2,1:-3]-u[2:-2,3:-1]),5*(u[1:-3,2:-2]-u[3:-1,2:-2])
def direct(e,b):return env.fields(env.reference(e,b))
def registry():
    return dict(p403=p403.f,previous32=fast_policy.solve,mini16=mini16.solve,polar49=flux_policy.solve,
                smooth48=alt_policy.solve,joint49=joint49.solve,blend49=explicit49.solve,
                packed49=compact49.solve,truncated38=no_readout,uniform=uniform,full=direct)

def score(pred,truth,e,b):
    p,x,y=pred
    u,X,Y=truth
    if any(a.shape!=(32,32) or not np.isfinite(a).all() for a in pred):
        raise ValueError("non-finite or malformed output")
    phi=100*np.abs((p-u)/u).mean()
    E=100*np.sqrt((np.sum((x-X)**2)+np.sum((y-Y)**2))/(np.sum(X**2)+np.sum(Y**2)))
    er=e[16:48,16:48]
    jx=(er[:,1:]+er[:,:-1])*.5*np.diff(p,axis=1)
    jy=(er[1:]+er[:-1])*.5*np.diff(p,axis=0)
    r=np.diff(jx,axis=1)[1:-1]+np.diff(jy,axis=0)[:,1:-1]+.01*b[17:47,17:47]
    return phi,E,100*np.linalg.norm(r)/(.01*np.linalg.norm(b))

def summary(a):
    return dict(mean=float(np.mean(a)),median=float(np.median(a)),p95=float(np.percentile(a,95)),maximum=float(np.max(a)))
