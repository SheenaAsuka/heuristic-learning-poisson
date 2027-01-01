"""H10 | 5 GHz feed-symmetric PEC patches, 64 x 64 mm, no vias.

Readable, standalone direct solver. NumPy and SciPy only.
Top metal is mask[y,x]. The 4 x 4 central pad must cover the feed.
Values are optimized for the original single-cell substrate reference.
For speed use h10.py, which fuses the sums and folds the boundary rows.
"""
import numpy as np
import scipy.sparse as sp
from scipy.sparse import coo_matrix
from scipy.linalg import solve_banded
from scipy.linalg.lapack import zsysv


def predict(mask):
    Z, b, e, R = assemble(mask)
    A = Z + np.einsum("k,kij->ij", C, R)
    v = solve(A, b)

    Q = moments(e, v)[LINK]
    Et, Ep = np.einsum("k,ks,kspij->pij", W, Q, PSI)
    P = abs(Et)**2 + abs(Ep)**2
    return Et, Ep, P / P.max()


# C[k] weighs boundary operator R[k]. W[k] weighs a selected radiation link.
# LINK reuses 64 moment pairs across 144 links. PSI is an analytic basis.
# s = cosine/sine, p = theta/phi polarization, i,j = the angular grid.
# Six shared, learned shape parameters. All complex parameters appear below.
DELTA, DECAY, ALPHA = 1.0168, 0.7749, -0.4456
TILT, CURVE, STRETCH = 0.2051, 1.0476, 0.1287


def assemble(mask):
    Z, b, e, _, _ = schur(mask)
    kernels = dict(terms(e, len(b)))
    return Z, b, e, np.stack([kernels[name] for name in BOUNDARY])


def solve(A, b):
    """Complex symmetric direct solve, with no online iterations."""
    _, _, v, info = zsysv(A, b, lwork=64*len(b))
    if info:
        raise np.linalg.LinAlgError(info)
    return v


# 1. Interior propagation in the 1.524 mm RO4003C substrate, 50 ohm port.
H=1.524
K=2*np.pi*5/299.792458
DCT=.965/np.sqrt(2+H**-2)
WAVE=2*np.sin(K*DCT/2)/DCT
FAVG=np.cos(K*DCT/2)
MASS=3.55*WAVE**2*(1-.0027j*K/WAVE*FAVG)
FEED=1j*WAVE*H*376.730313668/50
TH,PH=np.deg2rad(np.mgrid[0:181:10,0:360:15])
WEIGHT=np.sin(TH);WEIGHT/=WEIGHT.sum()

def orbit(m,fold=True):
    m=np.asarray(m)
    if m.shape!=(64,64) or not ((m==0)|(m==1)).all() or not m[30:34,30:34].all():
        raise ValueError('Expected 64x64 binary top metal with centered pad')
    q=np.arange(65*65).reshape(65,65)
    inv=q.copy(); mult=1
    for a,b in [(m[::-1],q[::-1]),(m[:,::-1],q[:,::-1]),(m.T,q.T),
                (m[::-1,::-1],q[::-1,::-1]),(m[::-1,::-1].T,q[::-1,::-1].T),
                (m.T[::-1],q.T[::-1]),(m.T[:,::-1],q.T[:,::-1])]:
        if (a==m).all():
            mult+=1
            if fold:np.minimum(inv,b,out=inv)
    if mult==1:raise ValueError('An exact feed-preserving grid symmetry is required')
    return inv


def schur(m):
    # One unknown per vertex orbit. Retain all contour nodes, including reentrant corners.
    m=np.asarray(m)
    rep=orbit(m)
    y,x=np.nonzero(m)
    n=y*65+x
    cells=np.stack([n,n+1,n+66,n+65])
    count=np.bincount(cells.ravel(),minlength=4225)
    B=np.flatnonzero((count>0)&(count<4)&(rep.ravel()==np.arange(4225)))
    I=np.flatnonzero((count==4)&(rep.ravel()==np.arange(4225)))
    nb=len(B); sz=nb+len(I)
    index=np.full(4225,-1)
    idx=np.r_[B,I]
    index[idx]=np.arange(sz)
    index=index[rep.ravel()]
    port=index[32*65+32]
    c=index[cells]
    r=np.roll(c,-1,axis=0)
    # Each metal cell adds a half conductance per side and 1/4 of the mass per corner.
    a=coo_matrix((np.r_[np.bincount(c.ravel(),minlength=sz)*(1-MASS/4),np.full(c.size*2,-.5),FEED*FAVG],
                  (np.r_[np.arange(sz),c.ravel(),r.ravel(),port],np.r_[np.arange(sz),r.ravel(),c.ravel(),port])),shape=(sz,sz)).tocsc()
    u=a[nb:,nb:]
    t=a[nb:,:nb].toarray()
    rhs=np.zeros((len(I),nb+1),dtype=complex,order='F')
    rhs[:,:-1]=t
    rhs[port-nb,-1]=FEED
    h=u.tocoo()
    k=int(np.max(abs(h.row-h.col)))
    v=np.zeros((2*k+1,len(I)),complex)
    v[k+h.row-h.col,h.col]=h.data
    sol=solve_banded((k,k),v,rhs,overwrite_b=True,check_finite=False)
    Z=a[:nb,:nb].toarray()
    y=a[:nb,nb:]@sol
    Z-=y[:,:-1]
    b=-y[:,-1]
    # Oriented exterior links; normal points out of the metal.
    j,i=np.nonzero(m)
    k=np.pad(m,1)
    side,cell=np.nonzero(np.stack([k[j,i+1],k[j+1,i+2],k[j+2,i+1],k[j+1,i]])==0)
    l=c[side,cell];r=r[side,cell]
    nx=np.array([0,1,0,-1])[side];ny=np.array([-1,0,1,0])[side]
    x2=2*i[cell]-63+nx;y2=2*j[cell]-63+ny
    assert (l>=0).all() and (l<nb).all() and (r<nb).all() and (r>=0).all()
    return Z,b,(l,r,x2,y2,nx,ny),B,rep


def edgevol(e,z):
    l,r=e[:2]
    return (z[l]+z[r])/2,z[r]-z[l]


def incidence(e,n):
    l,r=e[:2]
    i=np.arange(len(l))
    d=sp.csr_matrix((np.ones(len(l)),(i,l)),shape=(len(l),n))
    f=sp.csr_matrix((np.ones(len(l)),(i,r)),shape=(len(l),n))
    return .5*(d+f),f-d


def shear(B,x):
    return (B.T@(B.T@x).T)


# 2. Explicit 26-term boundary operator dictionary.
def terms(e,n):
    l,r,x,y,nx,ny=e
    P,D=incidence(e,n)
    dx=.5*(x[None,:]-x[:,None])
    dy=.5*(y[None,:]-y[:,None])
    r2=dx*dx+dy*dy
    u=np.sqrt(r2)
    inn=nx[:,None]*nx+ny[:,None]*ny
    face=nx[:,None]*dx+ny[:,None]*dy
    a=(face>0)&(face.T>0)
    b=(face<0)&(face.T<0)
    gain=H/(2*np.pi)
    E=np.sqrt(r2+.19)
    green=np.exp(-1j*K*E)/E*gain
    def mass(x):return -MASS.real*shear(P,x)
    def gap(x):return mass(np.diag(x.sum(1))-x)
    def diag(x):return -MASS.real*(P.T@P.multiply(np.asarray(x)[:,None])).toarray()
    yield 'local',-MASS.real*(P.T@P).toarray()
    yield 'gradient',(D.T@D).toarray()
    yield 'mutual',shear(D,green)-K*K*shear(P,green*inn)
    yield 'magnetic',-K*K*shear(P,green*inn)
    yield 'gap2',gap(np.exp(-u/2)*a*(inn==-1))
    yield 'gap1',gap(np.exp(-u)*a)
    yield 'curl',shear(D,np.exp(-u/1.5))
    # Convex, concave and straight corners.
    for t,name in [(a,'notch'),(b,'tip')]:
        w=((r2==.5)&t).sum(1)
        yield name,diag(w)
        yield name+'D',(D.T@D.multiply(w[:,None])).toarray()
    yield 'corner',mass((r2==.5).astype(float))
    yield 'convex',mass(np.exp(-u/1.4)*b)
    yield '1mm',gap((u==1)&a)
    yield '2mm',gap((u==2)&a)
    yield 'gap3',gap(np.exp(-u/4)*a*(inn==-1))
    yield 'thin',shear(D,np.exp(-u/2)*b)
    yield 'step',shear(D,(r2==.5).astype(float))
    yield 'slot',shear(D,np.exp(-u/2)*a)
    yield 'end',diag((np.exp(-u*.5)*a).sum(1))
    yield 'ends',diag((np.exp(-u*.5)*b).sum(1))
    yield 'shift',mass(np.exp(-1j*K*u))
    yield 'radial',mass(np.exp(-1j*K*u)*inn)
    yield 'slope',shear(D,np.exp(-1j*K*u))
    yield 'neighbors',mass(np.exp(-u/2)*inn)
    yield 'fringing',mass(green)


# 3. Complex edge moments and polarized angular functions.
def moments(e,v):
    _,_,x,y,nx,ny=e
    n=nx+1j*ny
    z=(x+1j*y)/64+DELTA*n/32
    a=(z*z.conj()).real
    # Lower orders use conjugate coordinates, never conjugated voltage.
    R=np.array([z**i for i in range(8)])
    def monomial(i):return np.where(i[:,None]<0,R[-i].conj(),R[i])
    N=n*monomial(np.arange(7)-1)
    S=n*n*monomial(np.arange(7)-2)
    T=n.conj()*R[1:]
    A=n**3*monomial(np.arange(7)-3)
    forms=np.array([N,R[:7],T,S,-1j*N,1j*T,-1j*S,N*abs(z),A])
    V,dV=edgevol(e,v)
    shape=np.exp(-DECAY*a)*np.array([np.ones_like(a),a,a*a])
    f=forms[FAMILY,ORDER]*shape[POWER]
    # Each pair gives the cosine and sine moments of one complex edge phasor.
    x,y=f.real,f.imag
    grad=(FAMILY>=4)&(FAMILY<=6)
    mix=ALPHA*((FAMILY==0).astype(int)-(FAMILY==2))*(POWER<2)
    u=np.where(grad,x@dV,x@V)+mix*(y@dV)
    w=np.where(grad,y@dV,y@V)-mix*(x@dV)
    return np.stack((u, w), axis=1)


def angular(m,t=TH,p=PH,n=6,mode=0):
    u,v=np.cos(t),np.sin(t)
    w=np.arange(n)[:,None,None]
    a=np.cos(w*t)
    if m==0:return v*a
    if mode==1:return v**(m-1)*(1+(-1.)**w*u)*np.cos((w//2)*t)
    return v**(m-1)*a


def angular_basis(m,n):
    p=PH;t=TH
    if m==0:
        f=angular(0,n=n)
        return np.stack([f,f*0],1)[None], np.stack([f*0,f],1)[None]
    u,v=np.cos(m*p),np.sin(m*p)
    f=angular(m,n=n,mode=1)
    # HE invariant: opposite tangential/transverse signs at poles.
    b=f*(-1.)**np.arange(n)[:,None,None]
    return np.stack([np.stack([f*u,-b*v],1),np.stack([f*v,b*u],1)]),


def lift(m,b,n,tilt=0,curve=0,stretch=0):
    a=angular_basis(m,n)[b]
    w=np.tile(WEIGHT.ravel(),2)
    z=np.cos(TH)
    scale=np.exp(tilt*z+curve*z*z)
    a=a*scale[None,None,None]
    if m and stretch:
        a[:,:,1]*=1+stretch*(1-z*z)
    a=a.reshape(len(a),n,-1)
    U=np.linalg.cholesky((a[0]*w)@a[0].T)
    return np.linalg.solve(U,a)


orders = [(0, 0, 8), (0, 1, 6), (1, 0, 12), (2, 0, 12), (3, 0, 10), (4, 0, 10), (5, 0, 6), (6, 0, 6)]

def unpack(code):
    k,negative=divmod(int(code),2)
    k,h=divmod(k,7)
    k,i=divmod(k,3)
    k,f=divmod(k,9)
    j,r=divmod(k,12)
    return j,r,('NOTSGFURA'[f],i,h),1-2*negative


def link_map():
    """Decode only the geometry and angular basis selectors. Keep W separate."""
    decoded = [unpack(code) for code, _ in LINKS]
    keys = sorted({key for _, _, key, _ in decoded})
    link = np.array([keys.index(key) for _, _, key, _ in decoded])
    psi = np.zeros((len(decoded), 2, 2, 19, 24))
    modes = [lift(*spec, TILT, CURVE, STRETCH) for spec in orders]
    for k, (j, i, key, sign) in enumerate(decoded):
        U = modes[j][:, i].reshape(-1, 2, 19, 24)
        if j < 2:
            psi[k, j] = U[0]            # azimuthal order zero
        else:
            psi[k, 0] = U[0]
            psi[k, 1] = sign * U[1]
    family, power, order = zip(*keys)
    fam = np.array(["NOTSGFURA".index(f) for f in family])
    return fam, np.array(power), np.array(order), link, psi


# Editable parameters. Each connection has a single integer ID and a complex weight.
BOUNDARY = {
    'local': (0.8193773720354197-0.17748479761219982j),
    'gradient': (0.7062250593946349+0.23007913031311483j),
    'mutual': (1.0508485270629113+0.03724163911733863j),
    'magnetic': (-0.17269956181169788+0.5164396643117821j),
    'gap2': (0.23399681347310333+0.18960659515575926j),
    'gap1': (-0.21409405823027278-0.6353874772614231j),
    'curl': (-0.012493264948372728-0.10033422280550001j),
    'notch': (-0.360910641847865-0.11527377395257796j),
    'notchD': (0.21110807559988037-0.06322031059995975j),
    'tip': (0.1575089100282404+0.054853243593232154j),
    'tipD': (-0.04706179678501499-0.016996124647136863j),
    'corner': (-0.00955917453735522-0.0013741633575414833j),
    'convex': (0.4245094744229359-0.05590450456257245j),
    '1mm': (-12.113143949987922+7.158491714300684j),
    '2mm': (-1.3127946984919758-0.6782234053461598j),
    'gap3': (-0.04194287093939717-0.03937648463081925j),
    'thin': (-0.28598349120431155+0.057452516464143816j),
    'step': (-0.043387767928636786+0.02013198730554293j),
    'slot': (0.4967651112002339-0.04720401462499864j),
    'end': (-0.13271082964564757+0.05395085373453063j),
    'ends': (-0.04784857316625027-0.010188972652576084j),
    'shift': (-0.0002579885502274761-0.0010264320497096438j),
    'radial': (0.0019560455628951615-0.003107280519926858j),
    'slope': (0.003621107610759662-0.00809282695260846j),
    'neighbors': (0.0761052025111929-0.054934508583369665j),
    'fringing': (0.02390341190484299+0.0886160655183866j),
}

LINKS = [
    (    0, (0.010758095362433906-0.0010818224918193648j)),  # N00+ -> group 0, mode 0
    (  168, (-0.018452726782458066+0.0028514063234532276j)),  # G00+ -> group 0, mode 0
    (  358, (-0.009964260357697624-0.0016311210157418426j)),  # A14+ -> group 0, mode 0
    (   42, (0.0006099693670468485-0.0001598851243747153j)),  # O00+ -> group 0, mode 0
    (  126, (0.0034906531259695666-0.0010246691331279104j)),  # S00+ -> group 0, mode 0
    (  140, (-0.004626878657018734+0.0022377792328248185j)),  # S10+ -> group 0, mode 0
    (  294, (0.006054238571030309+0.0029148847557249123j)),  # R00+ -> group 0, mode 0
    (  252, (-0.005380227354106006-0.00019753827506091486j)),  # U00+ -> group 0, mode 0
    (  378, (0.0059606667297547895+0.003709755667256788j)),  # N00+ -> group 0, mode 1
    (  568, (0.01032251382726071-0.008144764596254597j)),  # G14+ -> group 0, mode 1
    (  546, (-0.010560404610802186-0.008085900829337578j)),  # G00+ -> group 0, mode 1
    (  686, (-0.0008088412625402786-0.0036795304741666117j)),  # R10+ -> group 0, mode 1
    (  386, (-0.003751683210879689+0.0028853847566680866j)),  # N04+ -> group 0, mode 1
    (  420, (0.00038586239117226374+0.0001290383260778241j)),  # O00+ -> group 0, mode 1
    (  504, (0.0034974122193137786+0.00035877738234494575j)),  # S00+ -> group 0, mode 1
    (  560, (-0.00261827721625373+0.014610333206147724j)),  # G10+ -> group 0, mode 1
    (  484, (0.0009016777519303528-0.0032701359843308325j)),  # T14+ -> group 0, mode 1
    (  518, (-0.00538890887079689-0.0001306248414190106j)),  # S10+ -> group 0, mode 1
    ( 1100, (-0.00403634468500434-0.0006090530152242543j)),  # A04+ -> group 0, mode 2
    ( 1064, (0.00752827650534658+0.0008948019826226603j)),  # R10+ -> group 0, mode 2
    (  924, (0.004300639064636638-0.00031914551918914606j)),  # G00+ -> group 0, mode 2
    (  798, (-0.00014102804264233223+6.409283655931873e-05j)),  # O00+ -> group 0, mode 2
    ( 1478, (0.0001830485897279798-0.003594149765338359j)),  # A04+ -> group 0, mode 3
    ( 1184, (-0.0008290740373325287-0.0005092167951896127j)),  # O04+ -> group 0, mode 3
    ( 1302, (-0.00011708961558890422+0.004280036310695012j)),  # G00+ -> group 0, mode 3
    ( 1148, (0.0003159092301851053+0.004467184520573647j)),  # N10+ -> group 0, mode 3
    ( 1582, (-0.0007234495200773612-0.00024249595250230624j)),  # O20+ -> group 0, mode 4
    ( 1512, (0.0002546210965224114+0.00030952641335070297j)),  # N00+ -> group 0, mode 4
    ( 4536, (0.004728780898528694-0.0016123249949971197j)),  # N00+ -> group 1, mode 0
    ( 4704, (-0.010023290976197368+0.005151545962519501j)),  # G00+ -> group 1, mode 0
    ( 4558, (0.002883499291131297-0.0011425096082398971j)),  # N14+ -> group 1, mode 0
    ( 4914, (0.0047267031924754154+0.0004756541900616212j)),  # N00+ -> group 1, mode 1
    ( 5082, (-0.00754413193767312-0.0011429420714434517j)),  # G00+ -> group 1, mode 1
    ( 4964, (-0.00036246502003774373-0.00029773084510941903j)),  # O04+ -> group 1, mode 1
    ( 5510, (0.003133572067938536-0.012690932091090706j)),  # F04+ -> group 1, mode 2
    ( 5636, (0.00026734466740496987-0.0016822402525816878j)),  # A04+ -> group 1, mode 2
    ( 5670, (-0.000704999719768643-0.0002292068793724249j)),  # N00+ -> group 1, mode 3
    ( 9074, (8.780272348575213e-05-0.00830521568284789j)),  # N01+ -> group 2, mode 0
    ( 9242, (0.000560883856787783+0.008808044550931766j)),  # G01+ -> group 2, mode 0
    ( 9172, (-0.0016627007599358823+0.004189119438940067j)),  # T11+ -> group 2, mode 0
    ( 9088, (0.001224589696735949+0.004445623414812295j)),  # N11+ -> group 2, mode 0
    ( 9247, (-0.002887579887245665-0.0024968196332219735j)),  # G03- -> group 2, mode 0
    ( 9810, (0.002684779711702783+0.0042484420719078875j)),  # A15+ -> group 2, mode 1
    ( 9452, (0.00018544285432570224-0.0008452202464992451j)),  # N01+ -> group 2, mode 1
    ( 9807, (-0.0012501780300575294+0.0008069872951245095j)),  # A13- -> group 2, mode 1
    ( 9886, (0.001625242059674104-0.004246039197993542j)),  # O11+ -> group 2, mode 2
    ( 9877, (0.0012378226984437071-0.0009503736712381902j)),  # O03- -> group 2, mode 2
    (10054, (-0.009250058971766596+0.011465264670340085j)),  # F11+ -> group 2, mode 2
    (10171, (0.0011843413839517176+0.001067804018663127j)),  # A03- -> group 2, mode 2
    ( 9844, (-0.0025466600764333827-0.005145900700156934j)),  # N11+ -> group 2, mode 2
    ( 9894, (0.00019274236273256255-0.00128466836699775j)),  # O15+ -> group 2, mode 2
    (10306, (0.0015343158262995757+0.010066013814079322j)),  # T11+ -> group 2, mode 3
    (10208, (0.000824789936548574-0.0017951469207679379j)),  # N01+ -> group 2, mode 3
    (10264, (0.0005836084864480511+0.003860637829976027j)),  # O11+ -> group 2, mode 3
    (10297, (0.0013374402158701055-0.001969616237407592j)),  # T03- -> group 2, mode 3
    (10418, (-0.0009222158798629422-0.008504746221747515j)),  # F01+ -> group 2, mode 3
    (10222, (-0.0019403052613359687+0.00036947324177261136j)),  # N11+ -> group 2, mode 3
    (10586, (-0.001536638260261372+0.0016726102002754828j)),  # N01+ -> group 2, mode 4
    (10600, (0.003911139105145685-0.00539274197289013j)),  # N11+ -> group 2, mode 4
    (10591, (0.0009122790719734941+0.0020408715247173534j)),  # N03- -> group 2, mode 4
    (10670, (0.002711314682928127+0.0002366381350642099j)),  # T01+ -> group 2, mode 4
    (11263, (-0.0016201793262639397-0.0026327641939106632j)),  # R03- -> group 2, mode 5
    (10964, (0.0013304931649971343+0.00020031354633861986j)),  # N01+ -> group 2, mode 5
    (10978, (-0.0032589319215968137-0.0012366110886865367j)),  # N11+ -> group 2, mode 5
    (11048, (-0.003443091907165489+0.00261964403625953j)),  # T01+ -> group 2, mode 5
    (11440, (0.0003888272722578854+0.0014628548165937516j)),  # T11+ -> group 2, mode 6
    (11790, (0.0016736108571881578-0.000978988166662685j)),  # O21+ -> group 2, mode 7
    (13612, (0.0076077529054124895-0.0008109468481489782j)),  # N02+ -> group 3, mode 0
    (13780, (-0.015120876014560965-0.000717066072249068j)),  # G02+ -> group 3, mode 0
    (13795, (0.0035131099756453275-0.011350846465410189j)),  # G12- -> group 3, mode 0
    (13907, (0.0031880684857308384+0.0012417781150487154j)),  # R02- -> group 3, mode 0
    (13738, (-0.00039233210732174276-8.231476613163293e-06j)),  # S02+ -> group 3, mode 0
    (13641, (-0.0072211337824194975-0.001723652961898308j)),  # N22- -> group 3, mode 0
    (13662, (0.0017958826864014723-0.003374421003448796j)),  # O06+ -> group 3, mode 0
    (13705, (-0.003201703067390941+0.002095223576016172j)),  # T06- -> group 3, mode 0
    (13906, (0.007493754701202931+0.0019170325951723339j)),  # R02+ -> group 3, mode 0
    (13682, (-0.009277199852086087+0.001116194187913296j)),  # O22+ -> group 3, mode 0
    (13789, (-0.018608569141831722+0.009400094220327603j)),  # G06- -> group 3, mode 0
    (13794, (-0.014597009061507961+0.012678329607246379j)),  # G12+ -> group 3, mode 0
    (13788, (0.010703861687630734-0.02608214793966032j)),  # G06+ -> group 3, mode 0
    (13991, (-0.0008568591956687561-0.0012794464718710182j)),  # N02- -> group 3, mode 1
    (14327, (0.0009099897696299432+0.0005432099721585411j)),  # A02- -> group 3, mode 1
    (14089, (0.002054703412614302+0.0013295875332144688j)),  # T12- -> group 3, mode 1
    (14214, (0.003899094536311966-0.006785018235987153j)),  # F12+ -> group 3, mode 1
    (14368, (-0.00035725381173334745+0.0013908140051591487j)),  # N02+ -> group 3, mode 2
    (14438, (0.003532905012677081-0.0012802538201533034j)),  # O22+ -> group 3, mode 2
    (14369, (0.0009459710808391488-0.00017143973975983006j)),  # N02- -> group 3, mode 2
    (14712, (0.00018759974408838093+0.002419151688859673j)),  # A06+ -> group 3, mode 2
    (14439, (-0.0010600899251820579+0.0005253189413394657j)),  # O22- -> group 3, mode 2
    (14746, (0.002208787898421179+0.0015977939565584836j)),  # N02+ -> group 3, mode 3
    (14844, (-0.004154639725919154+0.0014004648064136315j)),  # T12+ -> group 3, mode 3
    (14956, (0.009914445115465822-0.001557009295038105j)),  # F02+ -> group 3, mode 3
    (14747, (0.0009681097318792809-0.00028766794475088963j)),  # N02- -> group 3, mode 3
    (14817, (-0.0018285945330082953+0.0014869573142116095j)),  # O22- -> group 3, mode 3
    (14774, (-0.0015292718764748953-0.0024070563782924337j)),  # N22+ -> group 3, mode 3
    (15124, (-0.0008865904460738602-0.0009523809572924429j)),  # N02+ -> group 3, mode 4
    (15152, (0.0025279656243790056+0.000785149284513083j)),  # N22+ -> group 3, mode 4
    (15236, (-0.0014833652508165296+0.0020042713996486464j)),  # T22+ -> group 3, mode 4
    (15125, (-0.00022650556166031968+0.00034807361073242694j)),  # N02- -> group 3, mode 4
    (15502, (-0.0009054414124918643+0.0003358257568228423j)),  # N02+ -> group 3, mode 5
    (15530, (0.002641130918213356-0.0003444627192228121j)),  # N22+ -> group 3, mode 5
    (15600, (-0.0007816326030382706-0.001629473461205944j)),  # T12+ -> group 3, mode 5
    (18150, (0.0006315317561668847+0.008953707314833864j)),  # N03+ -> group 4, mode 0
    (18245, (-0.0007653743881271943-0.005422518981969153j)),  # T11- -> group 4, mode 0
    (18147, (0.0005437730314252239+0.0013876618272083837j)),  # N01- -> group 4, mode 0
    (18161, (-0.0025706448616627238-0.002590704897391126j)),  # N11- -> group 4, mode 0
    (18318, (0.0006812028039182558-0.016162077462245007j)),  # G03+ -> group 4, mode 0
    (18623, (0.00044094704070404074+0.0034722809868300932j)),  # T11- -> group 4, mode 1
    (18525, (-5.9256033571084175e-05-0.0010205223594294043j)),  # N01- -> group 4, mode 1
    (18595, (0.0020447830374894123+0.003887128857197673j)),  # O21- -> group 4, mode 1
    (18906, (-0.0016842882574045176-0.0003828993052081623j)),  # N03+ -> group 4, mode 2
    (19177, (-0.007066450374714848-0.004038897444045955j)),  # U15- -> group 4, mode 2
    (19284, (-0.0013974606712269537+0.0010802689937335107j)),  # N03+ -> group 4, mode 3
    (19379, (-0.001592886328434543-0.0013154470283161179j)),  # T11- -> group 4, mode 3
    (19620, (0.0001828143312045289+0.00022275875514937387j)),  # A03+ -> group 4, mode 3
    (19662, (0.00042733067415716273-0.0004270825229064122j)),  # N03+ -> group 4, mode 4
    (22772, (-0.004793694467418109-0.002245950298316163j)),  # T04+ -> group 5, mode 0
    (23024, (0.00029696124936432177-0.0022017381748505745j)),  # A04+ -> group 5, mode 0
    (22680, (-0.0002823730011472991-0.0033067891062165526j)),  # N00+ -> group 5, mode 0
    (22857, (0.004235698405007476-0.0010963716720483636j)),  # G04- -> group 5, mode 0
    (22988, (0.002648879003556422+0.007051563605512233j)),  # R10+ -> group 5, mode 0
    (22912, (-0.02543830419907032-0.017194449164988076j)),  # F14+ -> group 5, mode 0
    (22890, (0.0048973124616185455+0.007067984957790504j)),  # F00+ -> group 5, mode 0
    (22904, (-0.017541644495043647-0.00895294471702056j)),  # F10+ -> group 5, mode 0
    (22736, (0.0006379469835612486-0.0009865368172581412j)),  # O10+ -> group 5, mode 0
    (22946, (-0.0012239118441217452+0.011944014705569165j)),  # U10+ -> group 5, mode 0
    (22843, (-0.0027268826488261516-0.002045003766791279j)),  # S24- -> group 5, mode 0
    (23402, (0.0002437892848075998+0.0025463565476606807j)),  # A04+ -> group 5, mode 1
    (23226, (0.0005351671998945443-0.004676592839956583j)),  # G00+ -> group 5, mode 1
    (23416, (-0.0025174403170539128-0.0006417031858759776j)),  # A14+ -> group 5, mode 1
    (23109, (0.0010622521798500655+0.0003812411383070299j)),  # O04- -> group 5, mode 1
    (23122, (-0.0007969033998657716+0.0019642710048947093j)),  # O14+ -> group 5, mode 1
    (23058, (-0.00011875032904116901+0.0023679241777474986j)),  # N00+ -> group 5, mode 1
    (23366, (-0.0005927172270932882-0.0037684200769428516j)),  # R10+ -> group 5, mode 1
    (23100, (-3.718435103975862e-05+0.0002002784783456258j)),  # O00+ -> group 5, mode 1
    (23268, (0.0005346233169965362-0.0022050412962251634j)),  # F00+ -> group 5, mode 1
    (23444, (0.0005577331728485059-0.0007529718496011522j)),  # N04+ -> group 5, mode 2
    (23822, (-0.0002620982937599887-0.0009606879837749996j)),  # N04+ -> group 5, mode 3
    (23814, (2.8272419211814557e-05-0.0004253290554283841j)),  # N00+ -> group 5, mode 3
    (27492, (-0.007955877330610615+0.017901055176560567j)),  # U15+ -> group 6, mode 0
    (27265, (-0.0007221456643606086-0.0005346639936771861j)),  # O03- -> group 6, mode 0
    (27694, (0.0005742903030557368-0.0015683703058710322j)),  # T11+ -> group 6, mode 1
    (27601, (0.00044093082902071966+0.0006516607904574123j)),  # N03- -> group 6, mode 1
    (27688, (-0.0004837359420927633-0.0009899144021415075j)),  # T05+ -> group 6, mode 1
]
C = np.array(list(BOUNDARY.values()))
W = np.array([weight for _, weight in LINKS])
FAMILY, POWER, ORDER, LINK, PSI = link_map()


if __name__ == "__main__":
    # Historical test case 03, dimensions in mm.
    mask = np.zeros((64, 64), dtype=np.uint8)
    mask[17:55, 19:45] = 1
    mask[39:55, 24:40] = 0
    Et, Ep, P = predict(mask)
    print("E_theta, E_phi, power", Et.shape, Ep.shape, P.shape)
    print("P(theta=30 deg, phi=90 deg)", P[3, 6])
