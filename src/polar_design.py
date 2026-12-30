"""Offline training only. Vectorized linear basis for independent coefficient probes."""
from flux_policy import *
def basis(e,b):
    """Predict polarization on staggered faces and return one 36x36 charge array."""
    c = np.eye(50)[1:,:,None,None,None]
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
    rhs=np.zeros((50,36,36))
    rhs[0]=b[14:50,14:50]*.001
    rhs[:,:,:-1]-=g[:,0,:,:-1]
    rhs[:,:,1:]+=g[:,0,:,:-1]
    rhs[:,:-1]-=g[:,1,:-1]
    rhs[:,1:]+=g[:,1,:-1]
    return V@((V.T@rhs@V)*H)@V.T
