"""One variable Green operator. Each call factors one SPD band and acts on a single RHS."""
import numpy as np
from scipy.linalg.lapack import dpbsv

def graded(k,layers=13):
    # Geometric progression with trapezoidal quadrature
    d=np.geomspace(1., 2*(layers+1)/(k+1), k+1)
    d*= (layers+1)/d.sum()
    x=np.empty(2*k+1)
    x[::2]=d
    x[1::2]=.5*(d[1:]+d[:-1])
    return x

def base(a):
    k=len(a)//2
    n=36+2*k
    d,m=np.asarray(a)[::2],np.asarray(a)[1::2]
    # A rectangle with one Dirichlet edge beyond each side
    inv=1/np.r_[d[::-1],np.ones(35),d]
    mass=np.r_[m[::-1],np.ones(36),m]
    x=mass[:,None]*inv[None,:]
    y=x.T
    ab=np.zeros((n+1,n*n),order='F')
    ab[0].reshape(n,n)[:]=x[:,:-1]+x[:,1:]+y[:-1]+y[1:]
    ab[1].reshape(n,n)[:,:-1]=-x[:,1:-1]
    ab[n].reshape(n,n)[:-1]=-y[1:-1]
    return ab

def assemble(e,ab,n,s):
    # Affine perturbation of the five diagonals. Half of each endpoint
    # contrast enters an edge. Nonzero edges are entirely in the 34-square.
    c=.5*e[15:49,15:49]-5.
    x=c[:,:-1]+c[:,1:]
    y=c[:-1]+c[1:]
    out=ab.copy(order='F')
    diag=out[0].reshape(n,n)[s,s]
    diag[:,:-1]+=x
    diag[:,1:]+=x
    diag[:-1]+=y
    diag[1:]+=y
    out[1].reshape(n,n)[s,s][:,:-1]-=x
    out[n].reshape(n,n)[s,s][:-1]-=y
    return out

def solve_chain(a):
    """Input e=10 outside [16:48]^2 and b supported in [14:50]^2."""
    k=len(a)//2
    n=36+2*k
    s=slice(k+1,k+35)
    t=slice(k,k+36)
    blank=10.*base(a)
    def solve(e,b):
        ab=assemble(e,blank,n,s)
        rhs=np.zeros((n,n))
        rhs[t,t]=b[14:50,14:50]*.01
        _,u,info=dpbsv(ab,rhs.reshape(-1,1),lower=1,overwrite_ab=1,overwrite_b=1)
        if info:
            raise ArithmeticError('Green factorization failed with info='+str(info))
        v=u.reshape(n,n)[s,s]
        return (v[1:-1,1:-1],5*(v[1:-1,:-2]-v[1:-1,2:]),
                5*(v[:-2,1:-1]-v[2:,1:-1]))
    return solve
