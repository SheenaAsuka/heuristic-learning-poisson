"""Closed-form dielectric-aware bilateral neighborhood pooling."""
import numpy as np

def kernel(s):
    g=np.exp(-.5*(np.subtract.outer(np.arange(36),np.arange(36))/s)**2)
    return g/g.sum(axis=1,keepdims=True)
K=tuple(kernel(s) for s in (.5,1.,2.,4.,8.))
WIDTH=9

def library(z,q,k):
    m=k@q@k.T
    h=k@z@k.T
    a=k@(q*z)@k.T
    # Bilateral versus unweighted channel. The learned mixing depends
    # on dielectric imbalance, mean contrast and center mask.
    w=(a-h*m)/(m+q)
    r=h-z+w
    p=(q!=1.)
    t=(m-q)/(m+q)
    b=(m-1)/(m+1)
    return (r,w,r*t,r*b,r*p,w*t,w*b,w*p,r*(k@p.astype(float)@k.T))

def readout(z,q,idx,coeff):
    out=z.copy()
    for s in sorted({j//WIDTH for j in idx}):
        block=library(z,q,K[s])
        for j,c in zip(idx,coeff):
            if j//WIDTH==s:
                out+=c*block[j%WIDTH]
    return out
