"""Astra direct dielectric readout. Requires NumPy only. 64x64, h=.1.
Single positive point source, background 10 outside [16:48]^2.
One fixed scalar sine Green and an explicit sum of bilateral channels.
The tuple has 49 positions, including a permanently fixed zero at 25.
The 31 charge and 17 readout coefficients are fitted offline.
"""
import numpy as np
THETA = (0.8818373326242575, 0.6989276495214884, 0.6711269141643078, -0.31274917137277825, 0.33935471029479886, -0.0687123620456303, 0.15290811868366808, -0.2847009543009719, 0.42852306588949435, -0.1813669876634414, 0.16836827386273825, 1.1953795968629342, 0.20919782651364915, -0.4021456879211945, -0.2216809919414443, 0.42675306846876865, -0.08134907567435987, 0.18612386738790407, 0.3325746573074957, 0.5404403267139987, -0.3628129118308116, -0.3120753205626713, -0.022277860200111743, -0.3897663030837657, 0.01836823142252121, 0.0, -0.9867903119897441, 0.2034230261414688, -0.15592262848261973, -1.0214664345206628, -0.3415448937679483, -0.1306550664014898, 3.08551908770986, 1.6134068396005388, 2.0753908310425415, 1.0446580977882793, 1.042250717754834, 0.10657225682195952, 0.10766140950177569, 0.8098479835846571, 2.885514861848895, -0.38483274185046057, -0.16330131755561114, 0.4048363934269006, -3.6965122347831723, -0.4656399435427722, 0.720495181862798, 0.6934470824982633, -0.011273898070626037)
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
          +J*(c[3]*s/31.5**2+B*c[24]/256)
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
    z = V@((V.T@r@V)*H)@V.T
    if B==1.:
        u=z.copy()
        k=POOL[0]
        m=k@q@k.T
        h=k@z@k.T
        w=(k@(q*z)@k.T-h*m)/(m+q)
        a=h-z+w
        u+=c[40]*a+c[44]*(a*((m-q)/(m+q)))+c[46]*(w*((m-q)/(m+q)))+c[47]*(w*((m-1)/(m+1)))
        k=POOL[1]
        m=k@q@k.T
        h=k@z@k.T
        w=(k@(q*z)@k.T-h*m)/(m+q)
        a=h-z+w
        u+=c[43]*(a*(q!=1.))+c[45]*a+c[48]*w
        k=POOL[3]
        m=k@q@k.T
        h=k@z@k.T
        w=(k@(q*z)@k.T-h*m)/(m+q)
        a=h-z+w
        u+=c[42]*w
        k=POOL[4]
        m=k@q@k.T
        h=k@z@k.T
        w=(k@(q*z)@k.T-h*m)/(m+q)
        a=h-z+w
        u+=c[39]*(a*((m-1)/(m+1)))+c[41]*(a*(k@(q!=1.).astype(float)@k.T))
    else:
        u=z.copy()
        k=POOL[0]
        m=k@q@k.T
        h=k@z@k.T
        w=(k@(q*z)@k.T-h*m)/(m+q)
        a=h-z+w
        u+=c[32]*(a*(k@(q!=1.).astype(float)@k.T))+c[33]*(a*((m-1)/(m+1)))+c[34]*(a*((m-q)/(m+q)))+c[35]*(w*((m-1)/(m+1)))+c[36]*(w*(q!=1.))
        k=POOL[2]
        m=k@q@k.T
        h=k@z@k.T
        w=(k@(q*z)@k.T-h*m)/(m+q)
        a=h-z+w
        u+=c[37]*(a*(q!=1.))+c[38]*(a*((m-q)/(m+q)))
    return u[2:-2,2:-2],5*(u[2:-2,1:-3]-u[2:-2,3:-1]),5*(u[1:-3,2:-2]-u[3:-1,2:-2])

def kernel(s):
    g=np.exp(-.5*(np.subtract.outer(np.arange(36),np.arange(36))/s)**2)
    return g/g.sum(axis=1,keepdims=True)
POOL=tuple(kernel(s) for s in (.5,1.,2.,4.,8.))
