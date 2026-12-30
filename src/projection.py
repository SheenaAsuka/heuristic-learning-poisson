"""Training only. Weight impedance error by its projected effect on actual fields."""
import numpy as np
from scipy.optimize import least_squares
import strip

t=np.arange(1,63)
s=4*np.sin(t*np.pi/126)**2
V=np.sqrt(2./63)*np.sin(np.pi*t[:,None]*t/63)
g=np.arccosh(1+s*.5)
T=V[14:48,:]
L=(np.sinh(14*g)/np.sinh(63*g))*np.sinh(np.outer(63-t[14:48],g))/np.sinh(g)

def gram(data):
    """Sensitivity squared, via propagation of training trace perturbations
    through the homogeneous strip response on all four sides.
    """
    H=np.zeros((62,62))
    P=np.zeros_like(H)
    for u in data[2]:
        a,b,c,d=(u[14,1:-1]@V,u[49,1:-1]@V,u[1:-1,14]@V,u[1:-1,49]@V)
        R=(L*a+L[::-1]*b)[:,None,:]*T[None,:,:]
        R+=T[:,None,:]*(L*c+L[::-1]*d)[None,:,:]
        dx=R[1:-1,:-2]-R[1:-1,2:]
        dy=R[:-2,1:-1]-R[2:,1:-1]
        B=np.concatenate([dx.reshape(-1,62),dy.reshape(-1,62)])
        rx=u[16:48,15:47]-u[16:48,17:49]
        ry=u[15:47,16:48]-u[17:49,16:48]
        H+=(B.T@B)/(np.sum(rx**2)+np.sum(ry**2))
        D=(R[1:-1,1:-1]/u[16:48,16:48,None]).reshape(-1,62)
        P+=(D.T@D)/1024
    return H/len(data[2]),P/len(data[2])

def tune(a,grams,rho=.33,max_eval=500,diag=False):
    H,P=grams
    D=H+P*(rho**2)
    W=(np.diag(np.sqrt(D.diagonal())) if diag else
       np.linalg.cholesky(D+1e-16*np.eye(len(s))).T)
    target=strip.exact(s)
    def objective(x):
        y,_=strip.response(x,s)
        return W@(y-target)
    def jacobian(x):
        _,J=strip.response(x,s)
        return W@J
    ans=least_squares(objective,np.log(a),jac=jacobian,method='lm',
                      xtol=1e-13,ftol=1e-13,gtol=1e-13,max_nfev=max_eval)
    return np.exp(ans.x),ans.nfev
