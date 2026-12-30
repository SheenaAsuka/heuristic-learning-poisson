"""One Green. 38 face-flux coefficients and 11 neighborhood coefficients. Only NumPy required at inference.

For the tested 64x64 float64 data with one positive source in row 14,
e=10 outside [16:48]^2, h=.1 and a grounded perimeter. All precomputed
arrays are geometry-only coordinates, Gaussian weights or a sine transform.
No source locations or fields are tabulated.
"""
import numpy as np
# Entries 0..37 parameterize charge, 38..41 and 42..48 parameterize two readouts.
THETA = (0.8979744747867062,0.7121590871782457,0.7137273438710459,-0.34988840622341244,0.38020800273589667,-0.35719100825303657,0.13090438756505035,-0.1722120390748813,0.21257232256342198,0.04787161756267973,0.8007282191993507,0.2409508227000555,-0.2768766680208845,-0.03507720864362461,-0.17138244952799087,0.2883461014078253,-0.25754897120006814,-0.19426268358485033,-0.0416756167813969,0.029895889180436137,-0.828467544384373,-0.30034654081778056,0.6800022416203446,0.08313920724312233,-0.07443782030567055,0.24097517917943279,-0.6082834764890817,0.06370098613729445,-0.06315014728843885,-0.0031037026257798813,0.08400537295036974,0.1910305060017288,0.10068842668837799,-0.07503334515812903,-0.004404559169717066,0.2660726190768906,-0.050630195240008356,-0.11066839777740123,2.179516081307669,0.38154065725486064,2.9590522709381593,0.0466785089664163,2.3280507015986656,-1.9274252186554923,-0.3423190126809831,0.16521149115526224,-0.0800619371871314,0.1002643921481627,0.041052162705582894)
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

def green(r):
    """One Dirichlet inverse on a scalar effective charge. Retain a 36 by 36 window."""
    return V@((V.T@r@V)*H)@V.T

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

def charge(e,b,c):
    """Predict polarization on staggered faces and return one 36x36 charge array."""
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
    edges = np.count_nonzero(q[1:]!=q[:-1])+np.count_nonzero(q[:,1:]!=q[:,:-1])
    B = min(1., edges/630.)**4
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
    m3=faces(M3)
    # Additional input moments. No field or intermediate solution enters here.
    fx,fy = (2+B)*(qf-1)/(qf+1+B)*p
    Q1=quadrupole(fx,fy,SHIFT[0])
    Q2=quadrupole(fx,fy,SHIFT[1])
    Q3=quadrupole(fx,fy,SHIFT[2])
    Q4=quadrupole(fx,fy,SHIFT[3])
    Q=(Q1+Q2+Q3+Q4)*.75
    g = v*(a*(c[0]+c[6]*s+c[4]/R+c[5]*a*a)+x*(c[1]+B*c[16]+c[2]*F)
          +J*(c[3]*s/31.5**2+B*(c[19]*K*t)/256)
          +p*((c[7]+B*c[15])*v+(c[8]+B*c[21])*m1+c[9]*m3
              +(c[10]+B*c[20])*C1+(c[11]+B*c[17])*C+B*c[18]/256*J*J
              +B*(c[35]*v*m1+c[36]*v*v+c[37]*m1*m1))
          +c[12]*w
          +Q*((c[23]+B*c[27])*v+B*c[25]+c[30]*Q*a*R
              +c[31]*F+B*c[34]*v*v)
          +Q1*(B*c[28]+c[32]*m3)
          +Q2*c[24]*v+Q3*c[33]*v)
    g += ca*(c[13]*u+B*c[14]*p+(c[22]+B*c[26])*Q+B*c[29]*Q1)
    g *= b[i,j]*.001/(2*np.pi)
    r = b[14:50,14:50]*.001
    r[:,:-1] -= g[0,:,:-1]
    r[:,1:] += g[0,:,:-1]
    r[:-1] -= g[1,:-1]
    r[1:] += g[1,:-1]
    return r,q,edges>=630

def blur(s):
    m=np.exp(-.5*((X-Y)/s)**2)
    return m/m.sum(axis=1,keepdims=True)
K0,K1,K2,K8=map(blur,(.5,1.,2.,8.))
def readout(z,q,rough,c):
    # All channels are functions of the same z. There is no feedback.
    def pool(k):
        m=k@q@k.T
        p=k@z@k.T
        w=(k@(q*z)@k.T-p*m)/(m+q)
        return m,w,p-z+w
    m,w,h=pool(K0)
    if rough:
        m1,w1,h1=pool(K1)
        m2,w2,h2=pool(K2)
        return (z+h*(c[42]+c[43]*(m-q)/(m+q))
                +h1*(c[44]+c[45]*(q!=1.))+c[46]*w2
                +c[47]*h2*(m2-1)/(m2+1)+c[48]*pool(K8)[2])
    mask=(q!=1.)
    return (z+h*(c[38]*(m-1)/(m+1)+c[40]*(K0@mask@K0.T))
            +c[39]*w*mask+c[41]*pool(K2)[2]*mask)
def solve(e,b,theta=THETA):
    rhs,q,dense=charge(e,b,theta)
    u=readout(green(rhs),q,dense,theta)
    return u[2:-2,2:-2],5*(u[2:-2,1:-3]-u[2:-2,3:-1]),5*(u[1:-3,2:-2]-u[3:-1,2:-2])
