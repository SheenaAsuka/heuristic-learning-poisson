"""Synthesize a k-pole exterior impedance by fitting a positive chain."""
import numpy as np
from scipy.optimize import least_squares

def response(x,s):
    k=len(x)//2
    a=np.exp(x)
    y=np.ones_like(s)/a[-1]
    jac=np.zeros((len(s),len(a)))
    jac[:,-1]=-y
    for j in reversed(range(k)):
        y=y+s*a[2*j+1]
        t=1/(1+a[2*j]*y)
        jac[:,2*j+1]=s*a[2*j+1]
        jac[:,2*j]=-a[2*j]*y*y
        jac*=t[:,None]**2
        y=y*t
    return y,jac

def exact(s,layers=13):
    y=np.ones_like(s)
    for _ in range(layers):
        y=1-1/(1+s+y)
    return y

def fit(k,power=0.0,layers=13,count=256,max_eval=2000):
    s=np.geomspace(.0002, 8,count)
    y=exact(s,layers)
    w=(.01+s)**(-power)/y
    # Positive ladder initialised by a graded geometrical mesh
    d=np.geomspace(1,2*(layers+1)/(k+1),k+1)
    d*= (layers+1)/d.sum()
    x=np.empty(2*k+1)
    x[::2]=d
    x[1::2]=.5*(d[1:]+d[:-1])
    def fun(x):
        z,jac=response(x,s)
        return (z-y)*w
    def deriv(x):
        z,jac=response(x,s)
        return jac*w[:,None]
    out=least_squares(fun,np.log(x),jac=deriv,method='lm',xtol=1e-14,ftol=1e-14,gtol=1e-14,max_nfev=max_eval)
    return np.exp(out.x), out.nfev

if __name__=='__main__':
    for k in range(1,9):
        s=np.geomspace(.0001,8,2048)
        a,n=fit(k)
        print(k,n,max(abs(response(np.log(a),s)[0]/exact(s)-1)),a)
