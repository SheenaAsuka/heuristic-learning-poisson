"""H10. 5 GHz, 64 mm square. Input: binary top PEC (rows y, columns x).
Centered vertical 50-ohm feed, 1.524 mm RO4003C, full finite ground, no vias.
Requires a 4 x 4 central pad and a feed-preserving grid symmetry. See README for domain.
One banded elimination and one boundary solve. All shared coefficients are embedded.
"""
import base64,zlib
import scipy.sparse as sp

import numpy as np
from scipy.sparse import coo_matrix
from scipy.linalg import solve_banded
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

def symmetric(A,b):
    import scipy.linalg as la
    x,p,v,info=la.lapack.zsysv(A,b,lwork=64*len(b))
    if info:raise np.linalg.LinAlgError(info)
    return v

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

orders=[(0, 0, 8), (0, 1, 6), (1, 0, 12), (2, 0, 12), (3, 0, 10), (4, 0, 10), (5, 0, 6), (6, 0, 6)]

DELTA,DECAY,ALPHA,TILT,CURVE,STRETCH=(1.0168, 0.7749, -0.4456, 0.2051, 1.0476, 0.1287)

# Exact little-endian uint16 addresses followed by complex128 weights.
_DATA=zlib.decompress(base64.b85decode(
    'c-jrpha(h<9{_OsQ7;uetE|#3LO5LHYn0hpS$7i2>g<t(?3qz0iHs1E$S5QARf>{CA<xr3N=A8Pyo}%P^EZ4rII1{2I4K-'
    'a9O)bc&Q*?ZPED@eT(w+roaLO$oXT8mPCl+9JS3iL+)~_Kyd^v$ypcSLeBXFmwz~-RZC4Q<6?PL&`in<|AQH4kLT+$R%pP'
    'euYr?dg1)+#=nP5n~PYfYc5cEkOiDD!gsev?0WRkte&g5G1hWsGqGle97M?p|gfjUV2LOrTpO*Nq&r>0V^)q|+-sGq50)J'
    'pXw4FQcL4H-=jO<Bz_nx|$yZI$M8pn&#?c8|70OIa&H>o2WL?P~3x+7pI{jlLMp8D<)xv6FF`@u<n9sf}5qS^1H^BMS~c8'
    'F>ySj9x|zgT)AA^gEO?v=}VMHfEUPVWu@xh-v7k&15q#ISM-QIk|bqvJ`y=yh%Q(N*ioD&F|2%sod>#a~E1p+%t2(Isxl5'
    'qNQ5FFG2r8dYWPXPZ0Ym`KR6XGT6c9oZ;Eoh1!AHXKRu^!UKt-^9A!SVe82Xk3SASgV`lTS%1$LxS!8WO3apxg#T7cx96t'
    'fm-wQYn7US+S@`%bN&GFEN2qgNj(dRbA6T$+d0)V;Lt%YtN_UX0)EJ{nege}g#eS`S)j)s+Wh_Fh3VE*!75RB)p{}^poyR'
    '%xC`d}YRTXcC`wX3*ljZ+`I_j12_~IH2`MAO{OCxpg_)k=rmG090o1DZ=<@|*_>y&KHrg410Sf-|)y@5@FfjLBSIr?;mH)'
    'haZ<8*0uCX00&x-MS*Hl<#Hx9?l`h8JD}p`@$qjh+wi{rS!bY56MD$;*+swc3FKQk}X%#kXMa;y`^tbQON@x%7D9T>=V@_'
    'qp19Q^tRv2J*@eSYqq7olDYuF5nUQGASVB6gu7VbKtJ_g}N>rS<a5ZXY{w;*CQICh>)Y@B2$BTIXMHn!}DO6M*ncW?jF4C'
    'Sd+BpPlC~KZNaEkE1aF9rW_v6#_Bgbl0%N3(BC)ZD(97eSJJyjS*=VQ8hdl_#i{``#Wp`4U64a}QkINgo)46~DVFGZZizz'
    'bTE?aGL6~!VEN9Wi6_iFwO>KI^z~Y?M@WMw=ICdxMS&l#`j-P26GiH;~wV>KmofQW0th8@aC;ebsp(k^BPa>F?=k==A#-P'
    'g6$oTq_MC?#q(zd@4gE~Tau3KVF(a^B$Q;M7)4ssjh{(avMUv078D_Z6WviJKL4JI@=DEzg%Z&C(!IvIb-ukeA)(Oc3c@f'
    'z^`M9jzOAa@*Y^K0Xs&H&#`mjkcU=-|@j{$=?&3;jd8skK6(crluPWRtWk`mWyQW2FS(^@+dScK$NJsWExG<)J8G*3wGkt'
    'm$xZnZT7^7zhW1=~>R-)iC91$W6(}-B`@hNLP8e4c1ieo)TRrf@0<I(C|QCEbXEE?4p?ASKGP=MRmHU^8Bb#N4*s4=GR8g'
    'B?m$U|Kuy-CN*fSZoj8^Bnb9qHgmT(8R6|eW{>wjQ^M6cy75q*G7M>6e!XU_2I(sQhD06@hMQ_XyDzbrXkeObFPfZyuQ+C'
    'MpNpS{jm?wn-Nl|z@u-Wz-(rm#okDHq$AY0{>ZvkO0U(j06rDE_h4N;OO(U(=NX*#pMSP@zEgE}u#Nt&^A@N3i&aG3R{Mb'
    'yWX)P6%QvCCeB<=^IX+iUw3ywGybpQC0xDoPY2uXa~q=-U$>go18qEI_HzwanlEZ#Y$G|7KL9}<w>HZKqdi9b3WJ{)w!wO'
    'xZs*GPdNtkI-E-(~}9J%j&dQ-eTj$I~12m7ZAk+kJ={;)a{WKgqhSyF<*3bY#CrAV@E3ulbsjVBI;nO0&TXBPyu@B@s5*8'
    'gYO(CeReFt(G}IE@6W9>gO|NZh>ebn!wR#WCIK_*(nP-3%ry?ny8<P!?85CF7b$DsI+SP80mQwzA4=vs*kb)PtHfp_s87O'
    'K{r_Sz3^!ix%QvQF#|G8dkhmz|Fp%1!fBzCdl)buwl(%#VFEnN8=V;DGXu%D+BR;doUkb4bnQ)P1DF>RAv%=!Lw$s5^z}('
    'w@Ft$BzP#H7)hr4VcWRoWbLY0^AFNnxOWHnppvM{iAVr+JudWHfb9bM}>|-GBp4B9OPe(AeL@ycM0H7776B<QA@$K!VlO1'
    'e2=#!E&d0Jc`RWNf^K-~k}B}fwbJW5dBCv2XS#>DZa^my|ucXa4?Cq?zz!iV3z`d)ez2rhllakhbl<(oS<x9Zzq`y*d=ot'
    'h6OZSJq_IqeR)dYioiB51%nzt^K`$sRQPLszbQJ3`lp!g+;FmKeSGqR5;a4ZBH6V$Ip6D8+nKT)&iwK16c0QnV315RJ@C>'
    'h^)e^uE`-AQ`um8fw3jWWkIvQQY0Z2EHGd&pLRIhIug?$p;NSJ)Hl!WcMxS9EyyG8YUe)hDs3&jBp<(VB9l_s44fxQh`aG'
    '(+5~sJd$&TgK`3Vx<^kxt&f5a({$k?FJ~~g*i<*Y5r^&XBwedatl{1J%pcN%Ie0d4v#FzQJj4oExCxAB;Drpx6I)7!43OO'
    'TI+X~b(&bi0ck|I9H)hvA!bebVr?&FRMH}So^dqDX&|xpxF{P_l4=f8?qxgngAoJ3JhxN~Fp<nhw!1_;r=sfs3w4f&fzxZ'
    'ztXg#HYWsmA8(a-ImCAsQ{z?=`5j06aEt=M3NaH#Kz4RdI4tRh?tBVe%SYVylm66jOB6l?}gLP|*A7rWzDSdq7PxL#ckD9'
    '2P+$YQP#RvW8Qx{nED_F6#*Parnhx0kNW*+Hhd))7AQ1Q2+(iz7RZfjXNm4~Vu}z#Y<l)}c`qJpbd9Z|yH9To}{Q?>OcFL'
    'XR^Pv;-MQF1wVm*nAQP4Gu->Z=oa4GxHPz)dGEI-cXb8x<M6l7A)FK;O0XYi#oakt{g1qHt==<dx!jA26y)1e=*iwO|R6!'
    'i?g!C?G_!4(o@Pcxzyo)`w6GfQg<NCN=eG(sH3UQh}NrXCisf&-xu4!#MI0Jshavju;=SzU2D5I@Jp!q?X$xKTlVogPE$j'
    '1Cn2;xdO!~z{U|tZ*lq`~ni9;v)g6`PN5v&*?l`}d{mI_i5N3GNs(R8dV#v!#sdwYrU|X<OH4*3o5@O!3sN1)qxFO;Ei55'
    '$&`h_W)9WEg9Nscw~)*t2{e16Evb41^D`}N<VG-Mab4&I%MMDCS2L(#MVO#W`a>^yFV7sP&StTb3b=-pqp{uF28iIL%Rt{'
    'Jv?&hE)xtwkcFCC~3pQ`raOyX6jhb83UdwS_Z!Yg(xG&F?}+X)sp)m+mU=;fhK<HKU55s_;c7Tk(W|D+W}`_W8xCpp*Bm&'
    '%+|#cy@-PG?)<xmRvzn35!;E#z$I2qR}06)a2^LKSx4=v}Z%~pZRFv=P>VGkcIMoU39grA&`6dW2e=8BnX8x4EZl+A?>R8'
    '#FT9uW*?$7M}9p7<jCN+Lu5;o<k_%2y~PIO`WzA@LQ_ESQ`AbGod?d2WC+xCxM0~9<WgTy0@*g<PO&jJ7_~@yWuB@B8`1A'
    '=I*GwJTah0gQtXBjy)^L+zQf2RFmlDq(+Z*`Gc_rznn0OV<el7Qic1Nw<Sgm}b-!(-RAr?xh>Lw~-2EizZqCgR@-e_0ibc'
    '}%@BQ$tZF6>S6gP@4p7}#dmjeDKj|U$n=z(X6WQzGVSIpY${661MAG&3^+g)pn@$dD5t490wqk7q?_MvbKe4^YqYIS2xXL'
    'P%;>+lCHtT~$1EpHZs8cgNzN}FuZeHp^pd(#M4h#X2HiFz3Hd67SQKp$pm*LpM?7|36gaqi0hzqAx<vy+&IVWC=L%fm*%)'
    '*auYI5aKse}#>cas'
))
IDS=np.frombuffer(_DATA,'<u2',144)
C=np.frombuffer(_DATA,'<c16',26,288)
COEF=np.frombuffer(_DATA,'<c16',144,704)


# Lookup tables use twice the squared edge separation in mm².
def radial_tables(c):
    u=np.sqrt(.5*np.arange(16385))
    r=np.sqrt(u*u+.19)
    g=H*np.exp(-1j*K*r)/(2*np.pi*r)
    wave=np.exp(-1j*K*u)
    near=np.exp(-u/2)
    corner=np.arange(len(u))==1
    return (c[2]*g+c[6]*np.exp(-u/1.5)+c[17]*corner+c[23]*wave,
            near, c[4]*near+c[15]*np.exp(-u/4),
            c[5]*np.exp(-u)+c[13]*(u==1)+c[14]*(u==2),
            c[11]*corner+c[21]*wave+c[25]*g,
            (c[2]+c[3])*(K*K/MASS.real)*g+c[22]*wave+c[24]*near,
            c[12]*np.exp(-u/1.4))
TABLES=radial_tables(C)

def boundary(Z,e,rep,c=C):
    '''Assemble the 26-term correction. Only one row per orbit of edges is needed.'''
    l,r,x,y,nx,ny=e
    P,D=incidence(e,len(Z))
    # Midpoints are unique. Derive their orbits from the symmetry of nearby vertices.
    # An asymmetric probe vertex distinguishes all eight group operations.
    code=rep[35,33]
    def pack(a,b):return 130*a+b
    key=pack(x,y)
    for h,k,i,j in [(29,33,x,-y),(35,31,-x,y),(33,35,y,x),(29,31,-x,-y),
                    (31,29,-y,-x),(33,29,-y,x),(31,35,y,-x)]:
        if rep[h,k]==code:np.minimum(key,pack(i,j),out=key)
    _,ix,cnt=np.unique(key,return_index=True,return_counts=True)
    dx=x-x[ix,None]
    dy=y-y[ix,None]
    d=(dx*dx+dy*dy)//2
    dot=nx[ix,None]*nx+ny[ix,None]*ny
    f=nx[ix,None]*dx+ny[ix,None]*dy
    h=nx*dx+ny*dy
    a=(f>0)&(h<0)
    b=(f<0)&(h>0)
    notch=((d==1)&a).sum(1)
    tip=((d==1)&b).sum(1)
    diag=(np.arange(len(ix)),ix)
    t,w,s,u,v,p,q=TABLES
    near=w[d]
    T=t[d]+near*(c[16]*b+c[18]*a)
    T[diag]+=c[1]+c[8]*notch+c[10]*tip
    L=a*(s[d]*(dot==-1)+u[d])
    M=v[d]+p[d]*dot+q[d]*b-L
    M[diag]+=c[0]+c[7]*notch+c[9]*tip+L.sum(1)+c[19]*(near*a).sum(1)+c[20]*(near*b).sum(1)
    def project(B,J):
        return B[ix].multiply(cnt[:,None]).T @ (B.T@J.T).T
    return Z+project(D,T)-MASS.real*project(P,M)

def unpack(code):
    k,negative=divmod(int(code),2)
    k,h=divmod(k,7)
    k,i=divmod(k,3)
    k,f=divmod(k,9)
    j,r=divmod(k,12)
    return j,r,('NOTSGFURA'[f],i,h),1-2*negative

def patterns():
    # Expand the analytic angular modes once. No stored examples or fitted pattern maps.
    terms=[unpack(k) for k in IDS]
    keys=sorted({key for j,i,key,sign in terms})
    W=np.zeros((len(keys),2,912),complex)
    for j,params in enumerate(orders):
        U=lift(*params,TILT,CURVE,STRETCH)
        for (group,i,key,sign),v in zip(terms,COEF):
            if j!=group:continue
            r=keys.index(key)
            if j<2:W[r,j]+=v*U[0,i]
            else:
                W[r,0]+=v*U[0,i]
                W[r,1]+=sign*v*U[1,i]
    family,t,h=zip(*keys)
    return (np.array(['NOTSGFURA'.index(f) for f in family]),np.array(t),np.array(h),
            W.reshape(-1,912))
FAMILY,POWER,ORDER,OUTPUT=patterns()

def radiation(e,v):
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
    return (np.stack((u,w),axis=1).ravel()@OUTPUT).reshape(2,19,24)

def system(mask):
    Z,b,e,B,rep=schur(mask)
    return boundary(Z,e,rep),b,e,B

def voltage(A,b,e,steps=0):
    '''Direct by default. The optional damped split starts at zero and uses 1 to 5 updates total.'''
    if not isinstance(steps,(int,np.integer)) or not 0<=steps<=5:
        raise ValueError("steps must be an integer between 0 and 5")
    if steps==0:return symmetric(A,b)
    from scipy.linalg import lu_factor,lu_solve
    d=np.bincount(np.r_[e[0],e[1]],minlength=len(b))*.5
    lu=lu_factor(A+.003j*np.diag(d),check_finite=False)
    v=np.zeros_like(b)
    for _ in range(steps):
        v+=lu_solve(lu,b-A@v,check_finite=False)
    return v

def predict(mask,steps=0):
    '''Return complex E_theta, E_phi and peak-normalized total power, all (19,24).'''
    A,b,e,_=system(mask)
    v=voltage(A,b,e,steps)
    et,ep=radiation(e,v)
    p=abs(et)**2+abs(ep)**2
    if not np.isfinite(p).all() or p.max()==0:raise ArithmeticError('Degenerate pattern')
    return et,ep,p/p.max()
