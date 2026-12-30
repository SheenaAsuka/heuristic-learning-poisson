"""Astra one-Green HL-2 approximation. Only NumPy required at inference.

Input is a 64x64 float64 sample with one positive point source in [14:50]^2,
e=10 outside [16:48]^2, h=.1 and a grounded perimeter. All precomputed
arrays are geometry-only coordinates, Gaussian weights or a sine transform.
No source locations or fields are tabulated.
"""
import numpy as np
THETA = (0.8994512893704661, 0.7622503614530023, 0.8577742889891056, -0.44408773699329634, 0.7919906554690376, -0.3336059300860999, 0.16582239086395636, -0.29885251988846917, 0.42178043170240614, -0.1945425832898341, 0.27469170016281436, 1.0029694243489484, 0.2871904164135058, -0.3785597283150972, -0.3071335962956928, 0.464574504113247, -0.05716086934798623, 0.1361007919474533, 0.5656584765696309, 0.6563687856274912, -0.35365160707591753, -0.35191657199718446, 0.013622633815707821, -0.39420589075557183, 0.02460778653825525, -0.001396281577767126, -1.3580045441016602, 1.0155039201907965, -1.275922937945156, -0.9090882838711568, -0.4186577126327571, 0.13566723857246593)
MANUAL = (1.,)+(0.,)*31
T = np.arange(1,63)
V = np.sqrt(2/63)*np.sin(np.pi*np.outer(T[13:49],T)/63)
D = 4*np.sin(np.pi*T/126)**2
H = 1/(D[:,None]+D[None,:])
Y,X = np.mgrid[14.:50.,14.:50.]
U = np.stack([X+.5,Y+.5])
W = np.stack([Y,X])
J = U-31.5
K = W-31.5
ORI = np.array([1.,-1.])[:,None,None]

def greens(r):
    """One Dirichlet inverse on a scalar effective charge. Return ROI and -grad."""
    z = V@((V.T@r@V)*H)@V.T
    return z[2:-2,2:-2],5*(z[2:-2,1:-3]-z[2:-2,3:-1]),5*(z[1:-3,2:-2]-z[3:-1,2:-2])

def moments(s):
    x=np.subtract.outer(np.arange(36),np.arange(36))/s
    k=np.exp(-x*x*.5)/(np.sqrt(2*np.pi)*s)
    return k,k*x,k*x*x
BANKS = tuple(moments(s) for s in (1.,3.,9.))

def faces(x):
    a=np.empty((2,36,36))
    a[0,:,:-1] = x[:,:-1]+x[:,1:]
    a[0,:,-1] = x[:,-1]*2
    a[1,:-1] = x[:-1]+x[1:]
    a[1,-1] = x[-1]*2
    return .5*a

def tensors(c,bank):
    """Zeroth and traceless second moments of geometry alone."""
    k,d,z = bank
    kc=k@c
    return kc@k.T,kc@z.T-z@c@k.T,2*(d@c@d.T)

def solve(e,b,theta=None):
    """Predict polarization on staggered faces then apply one sine inverse."""
    c = THETA if theta is None else theta
    i,j = divmod(b.argmax(),64)
    du = U-np.array([j,i])[:,None,None]
    dw = W-np.array([i,j])[:,None,None]
    q = .1*e[14:50,14:50]
    qf = faces(q)
    v = 2*(qf-1)/(qf+1)
    z = 2*(q-1)/(q+1)
    # Radial angular factors are proportional to the free-space log gradient.
    # They enter the face formula algebraically, with no auxiliary PDE solve.
    R = du*du+dw*dw
    a = du/R
    h = dw/R
    x = np.array([j-31.5,i-31.5])[:,None,None]/31.5**2
    y = x[::-1]
    p=a+x
    t=h+y
    B = min(1., 2*(np.count_nonzero(q[1:]!=q[:-1])+np.count_nonzero(q[:,1:]!=q[:,:-1]))/1260)**4
    ca = faces(2*(q-1)/(q+1+B))
    s = ((j-31.5)**2+(i-31.5)**2)/31.5**2
    F = x*J+y*K
    M1,A1,D1=tensors(z,BANKS[0])
    M2,A2,D2=tensors(z,BANKS[1])
    M3,A3,D3=tensors(z,BANKS[2])
    XX=faces(A1+A2+A3)*ORI
    XY=faces(D1+D2+D3)
    X1=faces(A1)*ORI
    Y1=faces(D1)
    C1=X1*X1+Y1*Y1
    C=XX*XX+XY*XY
    m1=faces(M1)
    u=XX*p+XY*t
    w=XX*x+XY*y
    u1=X1*p+Y1*t
    # The 32-term basis is factored to avoid materializing a feature stack.
    signal = v*(a*(c[0]+c[6]*s+c[4]/R+c[5]*a*a)+x*(c[1]+B*c[20]+(c[2]+B*c[23])*F)
          +J*(c[3]*s/31.5**2+B*c[24]/256)+B*c[25]*K*t*y*(31.5/16)
          +p*((c[7]+B*c[19])*v+(c[8]+B*c[30])*m1+faces(c[9]*M2+c[10]*M3)
              +(c[11]+B*c[29])*C1+(c[12]+B*c[21])*C+B*c[22]/256*J*J)
          +c[13]*w+c[14]*F*u+c[16]*v*u+u1*(c[17]*v+B*(c[27]+c[31]*m1))) \
          +ca*(c[15]*u+B*(c[18]*p+c[28]*u1))+B*c[26]*(2*(qf-1)/(qf+4))*p
    # Corrected charge has the same total charge as b*h^2/10.
    g = signal*(b[i,j]*.001/(2*np.pi))
    r = b[14:50,14:50]*.001
    r[:,:-1] -= g[0,:,:-1]
    r[:,1:] += g[0,:,:-1]
    r[:-1] -= g[1,:-1]
    r[1:] += g[1,:-1]
    return greens(r)

def solve_manual(e,b):
    """Same code path. Retain only the uncalibrated contrast times radial term."""
    return solve(e,b,MANUAL)
