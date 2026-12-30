"""Multipoint approximation of the exact scalar strip admittance.

Reweight the 13 spectral residues by an interpolation polynomial, apply
k-point Gaussian quadrature, then recover the masses and resistances by
a tridiagonal recurrence. No field or source solution is used here.
"""
import numpy as np

def lanczos(lam,w,k):
    q=np.sqrt(w/w.sum())
    qold=np.zeros_like(q)
    d=np.empty(k)
    l=np.zeros(k)
    # Fully reorthogonalised vectors protect the small quadrature rule.
    basis=[]
    for j in range(k):
        basis.append(q)
        v=q*lam
        d[j]=q@v
        v-=d[j]*q+l[j-1]*qold
        for z in basis:
            v-=z*(z@v)
        l[j]=np.sqrt(v@v)
        qold,q=q,v/l[j]
    return d,l[:-1]

def interpolate(points,layers=13):
    k=len(points)//2
    t=np.pi*np.arange(1,layers+1)/(layers+1)
    lam=4*np.sin(.5*t)**2
    w=(2./(layers+1))*np.sin(t)**2
    def poly(z):
        return np.prod(np.add.outer(z,points),axis=1)
    wt=w/poly(lam)
    d,l=lanczos(lam,wt,k)
    nodes,v=np.linalg.eigh(np.diag(d)+np.diag(l,1)+np.diag(l,-1))
    weights=v[0]**2*poly(nodes)*sum(wt)
    s=points[0]
    c=1.-np.sum(w/(lam+s))+np.sum(weights/(nodes+s))
    d,l=lanczos(nodes,weights,k)
    m=c*c/sum(weights)
    r=[1./c]
    for j in range(k):
        r.append(m)
        c=m*d[j]-c
        r.append(1./c)
        if j<k-1:
            m=(c/l[j])**2/m
    return np.array(r)

def grid(k,p=0.,scale=4.):
    # First few exact Dirichlet modes and mid/high frequencies.
    low=4*np.sin(np.arange(1,k+2)*np.pi/126)**2
    high=np.geomspace(low[-1],scale,k+1)[1:]
    return np.r_[low,high]
