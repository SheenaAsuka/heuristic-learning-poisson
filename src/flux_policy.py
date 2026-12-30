"""Astra HL-2 staggered-face, single-Green approximation. Only NumPy required at inference.

Input is a 64x64 float64 sample with one positive point source in [14:50]^2,
e=10 outside [16:48]^2, h=.1 and a grounded perimeter. All precomputed
arrays are geometry-only coordinates, Gaussian weights or a sine transform.
No source locations or fields are tabulated.
"""
import numpy as np
THETA = (0.9168353691192539, 0.7207755085538157, 0.7224286280566335, -0.39206876070649666, 0.5216113288783599, -0.5317786591880701, 0.08440018047517947, -0.22862784300962719, 0.28170247575845336, -0.052873262725096896, 0.1559351566994724, 0.7383943755593806, 0.2893085593013515, -0.27250561951427243, -0.07125136827776739, -0.07082276330139108, -0.2047513679932524, 0.38844022363860387, -0.2552328096158389, -0.2339896968388506, -0.018320352700730493, 0.0026493839792082205, 0.030615893547666834, -0.7514448369756977, -0.3753787234014191, 0.7230351066158195, 0.0567438071645909, -0.02336208357621177, -0.056715764325227784, 0.17409228864001794, -0.6597444589170984, 0.18042758162076075, 0.2915996176398738, -0.30362165264769947, 0.13778010159438034, 0.09475335300975767, 0.24693779978415709, 2.739799694689777, -0.11143458402237527, 0.2543388223177953, -0.0796149404060047, -0.07991519368450228, -0.06022082776291461, -2.8042484906799574, -0.12319322682312865, 0.05010102733798399, 0.38867174654513026, -0.12830228451024486, -0.17065826043225824)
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


def shifted(s):
    xp = (np.subtract.outer(np.arange(36),np.arange(36))+.5)/s
    dp = np.exp(-xp*xp*.5)*xp/(np.sqrt(2*np.pi)*s)
    k,_,z = moments(s)
    return k,z,dp,-dp.T

SCALES = (2/3,5/3,4.,10.)
SHIFT = tuple(shifted(s) for s in SCALES)

def quadrupole(horizontal,vertical,bank):
    """Traceless Gaussian moments on mutually shifted sets of face midpoints."""
    k,z,dp,dm=bank
    a = k@horizontal@z.T-z@horizontal@k.T+2*(dm@vertical@dp.T)
    b = 2*(dp@horizontal@dm.T)-k@vertical@z.T+z@vertical@k.T
    return np.stack((a,b))

def scalar_rhs(e,b,theta=None):
    """Predict polarization on staggered faces and return one 36x36 charge array."""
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
    m2=faces(M2)
    m3=faces(M3)
    # Additional input moments. No field or intermediate solution enters here.
    fx,fy = (2+B)*(qf-1)/(qf+1+B)*p
    Q1=quadrupole(fx,fy,SHIFT[0])
    Q2=quadrupole(fx,fy,SHIFT[1])
    Q3=quadrupole(fx,fy,SHIFT[2])
    Q4=quadrupole(fx,fy,SHIFT[3])
    Q=(Q1+Q2+Q3+Q4)*.75
    # Factor the 49 parity-preserving scalar terms for efficient evaluation.
    g = v*(a*(c[0]+c[6]*s+c[4]/R+c[5]*a*a)+x*(c[1]+B*c[18]+c[2]*F)
          +J*(c[3]*s/31.5**2+B*(c[21]+c[22]*K*t)/256)
          +p*((c[7]+B*c[17])*v+(c[8]+B*c[24])*m1+c[9]*m2+c[10]*m3
              +(c[11]+B*c[23])*C1+(c[12]+B*c[19])*C+B*c[20]/256*J*J
              +B*(c[46]*v*m1+c[47]*v*v+c[48]*m1*m1))
          +c[13]*w+(c[14]*F+B*c[45])*u
          +Q*((c[26]+B*c[31])*v+B*c[29]+(c[34]+B*c[41])*Q*a*R
              +c[35]*m3+c[36]*F+(c[37]+B*c[43])/R+B*c[42]*v*v)
          +Q1*(B*c[32]+c[38]*m2+c[39]*m3+B*c[44]*C1)
          +Q2*(c[27]+c[28]*v)+Q3*c[40]*v)
    g += ca*(c[15]*u+B*c[16]*p+(c[25]+B*c[30])*Q+B*c[33]*Q1)
    g *= b[i,j]*.001/(2*np.pi)
    r = b[14:50,14:50]*.001
    r[:,:-1] -= g[0,:,:-1]
    r[:,1:] += g[0,:,:-1]
    r[:-1] -= g[1,:-1]
    r[1:] += g[1,:-1]
    return r

def solve(e,b,theta=None):
    """Return potential, Ex and Ey for the central 32x32 region."""
    return greens(scalar_rhs(e,b,theta))
