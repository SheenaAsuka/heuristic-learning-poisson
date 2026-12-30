"""Paper-inspired 2-D electrostatic environment. Arrays are [row,column]."""
import numpy as np
from scipy.linalg import solveh_banded
h = 0.1
roi = np.s_[16:48, 16:48]
Y, X = np.mgrid[:64,:64] - 31.5
VALUES = [1.25, 2.5, 5., 20., 40., 80.]

def case(kind, rng):
    e = np.full((64,64), 10.)
    b = np.zeros_like(e)
    b[14, 16 + 3*rng.integers(11)] = 100.
    def put(x0, y0, limit, v):
        a, c = rng.uniform(1, limit, size=2)
        theta = rng.uniform(np.pi/20, np.pi)
        C, S = np.cos(theta), np.sin(theta)
        x, y = X-x0, Y-y0
        e[((x*C+y*S)/a)**2 + ((x*S-y*C)/c)**2 <= 1] = v
    if kind == 1:
        put(0, 0, 16, rng.choice(VALUES))
    elif kind in (2,3):
        v = rng.choice(VALUES)
        for u in (-8,8):
            for t in (-8,8):
                put(u,t,8, v if kind==2 else rng.choice(VALUES))
    elif kind == 4:
        put(*rng.uniform(-5,5,2), 11, rng.choice(VALUES))
    elif kind == 5:
        e[roi] = rng.uniform(2.5,80,(16,16)).repeat(2,0).repeat(2,1)
    elif kind == 6:
        e[roi] = rng.choice([1.25,80.],(32,32))
    elif kind == 7:
        e[roi] = 80.
    elif kind != 0:
        raise ValueError(kind)
    return e,b

def reference(e,b):
    """Full 62^2 interior unknowns. Cholesky on lower bands of h^2 A."""
    x = (e[1:-1,1:] + e[1:-1,:-1])*0.5
    y = (e[1:,1:-1] + e[:-1,1:-1])*0.5
    ab = np.zeros((63,62**2), order='F')
    ab[0] = (x[:,1:]+x[:,:-1]+y[1:]+y[:-1]).ravel()
    ab[1].reshape(62,62)[:,:-1] = -x[:,1:-1]
    ab[62,:-62] = -y[1:-1].ravel()
    rhs = b[1:-1,1:-1].ravel() * h**2
    u = np.zeros_like(e,dtype=float)
    u[1:-1,1:-1] = solveh_banded(ab,rhs,lower=True,overwrite_ab=True,
        overwrite_b=True,check_finite=False).reshape(62,62)
    return u

def fields(u):
    return (u[...,16:48,16:48],(u[...,16:48,15:47]-u[...,16:48,17:49])/(2*h),
            (u[...,15:47,16:48]-u[...,17:49,16:48])/(2*h))

def dataset(seed, count):
    rng = np.random.default_rng(seed)
    out = np.empty((3,count,64,64))
    for j in range(count):
        e,b = case(1+j%5,rng)
        out[:,j] = e,b,reference(e,b)
    return tuple(out)
