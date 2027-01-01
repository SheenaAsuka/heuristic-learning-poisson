import numpy as np
import scipy.sparse as sp
from scipy.sparse import coo_matrix
from scipy.linalg import solve_banded
from scipy.linalg.lapack import zsysv
import base64,zlib
_p=np.frombuffer(zlib.decompress(base64.b85decode(
 b'c-qZTc{mha7bZ(268-FJ*@hU|_ZgJ6F=*_Su?!mf(j;WYzVDLA(h!PFV~G(NOQU2hTa!vPWRFI'
 b'cvV2tP_dU<|$M<LNz4zR6?s@OI=bj@!cZ{UekkDwpt;cgrtL4bzDT$8@W^V;3^L`9qHd$N{{VV'
 b'#GI<I-seU4cj=Al`(F9f#>xTl4=BfaFsdjmIy>k!2pSwQIdN#`hbGX<iK!BD@bHh=2uh&S9f-T'
 b'U^OeY!?`(Uu(clLEMmAbx*yIQg!A|4x}|V~mVs<4Jj-<QyYM^@He`ElwrP5*Cc`b|~SNma$#-c'
 b'=@!uE!TVv^|4?f74NC!*mN+E!AN~nF9A_HY5Oj)v^h41L6w9)F67k`!@4k=OXULEVT-)p={LW*'
 b'8j+U5ZL3QwZk{^O@v)@QxU42nFTPAV7*Lzatn(mog#$1|?_F_s!{(cZ;Ufu?{)7`gjr?sOdFn!'
 b't6(4T}7uB0W7ng=|x|TEvRVoL5^t*7?{EALKR3?W*Jrf`p$+lP`O5R!IJAjs6!v%ovjB@+BXLP'
 b'+%=_FUFf;R#dm>O3IG=CYS13}(cXW*f!g|tr;e?FHr#&1z8p)IF@8_?UlQU=NszJP5zwk~Y?qu'
 b'6J;Lh0R;Pi}=(k{}XU>co)cmwn0O5mGNzE{<J$a3vpEQ2IoX!+?(U5$6T6Q&TDlh2ESRuU_Z8i'
 b'Bv4_wtAMwbT9QFPEA3{godT9V@}#MMKz{9-XtL9#L)TH&jPC5$G-C}tUH#6Zf<h(WF%PtX~DPL'
 b'3W9S-Q+Prpp&hYO%O}hW?n|-p_0<i0$Fj7s=u&;hR;BDExs$O*8knWY(1*-pUGwR0-o`MefP{1'
 b'SI{*dQqT0S~abuhg?$SZI=c_3;Do+ndeI9Qw(SN#N|5)1=Lz~>Zs6$Ep6fG<9c~j;HeQ!RG!Po'
 b'aK+XWl5JoRJNamQ~>f9n=0_gpyOr6la*b3N$h=`i}f_hYP0P;^-jv*2R%_X8|)R;$Lv;-cFn@<'
 b'-3v_ey@KE-bot>~HJz-FlKz9eStqA$PJMZDwJaoa<)cgbFmcwn&;oD8})|##F5Ix_?OKP0O47S'
 b'sjDfeg6EtKCPo!S&%I)W%{|Umkk+3n&ViD@Wy*d?zv%Wxh49R1D}j4F+Ola7t{TJWYi@fL8|o^'
 b'rE%w~XPO%pA=kew#VyQ`IGz9<PKn<!_0508fu{l?9Yb|PPY~~gwc?aDN<Ku3O1U=OZwvf3GJk}'
 b'ub(u@?QUUwX(E82R<hr<2Db8d>PfLgQ0E;;4<n!1zKv<uFBz0#EwPHMzMTXP~rm{dmf~6QO9|w'
 b'X)+KZ#O3O`iErbnN+V#HRnroi=6?{!kLPn*45gqP-7md85@jrr!cS23aT<H?kyuq{uCR<RE@qR'
 b'Td)zm9ZL#a4Wht1?9eXaa=A+-*q{HN4V+JGS8|t(-}3^VG*u<v=h>PGQ59c0otF{7bc*8S+6it'
 b'6M2re6xRBr#b%_$Ed!dxSC><4li6ybQ2ZAE_|V-^kIC)3m;TIo1`hD%T&&)O`YzcOo@Q;?amBq'
 b'v9@ELnuG5I+2RGA$=dBAd`4L&BTvUortN#8w4C4Ph}(626rO0(_^3R_=xSYjAmeWGCDc-jA-ew'
 b'|-9@7pL0vXE6uTyQbe)F|o+Gc}A|FI{rpXp~^2?oJ(Xg!wKL*DuG;>p=iQxuCV@ZyPDOj~6`d&'
 b'=K%(c!~4+)plO+K?IDLo<!rP|YNBe9UD=w9jzE#8bcYXiGbog0@qan7GjTyu9U1mq>+!yo&h{G'
 b'>l~cuT~c{5Z0qkdHk}Gl=xoJDCy|uMC3HeI*r_UJ%sm69RvCz$XUszON9f=ueDCKHeTOSl_9<C'
 b'Vu?Pl{9CvT;B(*5Es6N3h5Z0Y8bVO-e5k^(GLsZy`jdiCUh%BIP>68{M+W6&1C1U5LzHp_caP@'
 b'_}|v)f$#MV>)O^Y5Sj+o^i}x>eR+;zq^{>EfeE2L?G=EiMN?(k1j!WST*!`aWkCK4Oh(v`Zv8g'
 b'=c%n`CnPD;HbFvQ!y9!&$GE$jaSH#<}#=qjO>B}>oXLzw*eF(|FE|%;lsK6aUDkLs*$~6xRZ-r'
 b'%ZKReE3CYd`X$&*!g_T}2N%{eCOyIYV<yt3<nw^}i#-Lwyi=MBR@dVAi)<=TkrUEAB&`9Ets67'
 b'dzOCDJqN#hQhCTqWST{VHysG;6>EV+GzIw6&*WL#i&*JSm*75O!eZ`DFOoC7HyC-_9qXnMqFRy'
 b')bJ$02{Qyn8|&*ny9&|ClLq5>Fd|Is*y$dBdRRD=FtXBd^X*0rj(u3rjXz3xg9qSJ8LF+>Zb6@'
 b'Ir)qPM)UEaJ(Vnc=fZ|B^WktRJZ2q1J08+Aj*62U)E>>pW_iwr!xkel<vm<zwHvXI|Nj<X_U7L'
 b'BWzhUKcC}xgy@|p6c4094Tnv~9#t^|o448)a;{g1VOx&e_e_h$rz%-|yM}yn1sx{mU95~7!OFi'
 b'Rmm4oArWB>yG;c?H3k||Qh($-xCK#(d0-7=d+=r_}Yj6wG@Lq$SxOoT}X55ne3?lUT^XM&l6bU'
 b'9I7oE9PWsKj`tEGl3==^2M`{MTX2g4wX%ZGUMTKCbR;-BX;=MPwXrQRDfOQ-rpt%B`3*-b3^Uo'
 b'S3zx*p<tJw%yEXLj8+f4aJs2-NVN@^$(vYV7w$;Jab$P*{ve$&cH=!RH0AG=+UjwQ@R|w=6MK^'
 b'xrXin3EDo?&(iiP)sV(}>=?6wC)eicIaddJhMz8VUwXE@u@js#cu|E%mVVhRl0g1?o~?mZxxNY'
 b'F`Jlh@05<DZ4c_{g@?i53b<5;Q|D%n>(OmB3q{$lIlvM@VEvy@gIfBb>wf4i|{3Fy=t4{z{lr?'
 b'c>JVCOE(S1{ZTNL5-HXIzyZcrr~a_5~X>~73p&7^&;8VwD6x5#izF_GO*WVh&GdHLdrB_53JQe'
 b'$x=yibAb8cQ!hV4Wo%0iYzICM9n)&WSD^7O-2pUxyprLHcLg9?Y3t1`L<tIst^m<;8Q~qdV9Y*'
 b'_#!6w^e$VUMJ?ZCmLD>69yZbKLWX>P))=007dOE3ClpZ{Y51YGjjFYjO^&aG{U65?yF*!l|xI@'
 b'<K0WdS<+PRQVD6I_vv#=0%5e}`Gd}?ii{}h*HuyiUnlRBzPMkO{jP#oSrIL74!`7$sjbR=7;BN'
 b'~9&N8L=4Bq>9PEw)1pCBbVlXB?KJMxwUaE)`2ofdgrymaSS31rv>1_%Y@>dEl1j;J~+DBh@w+s'
 b'Y@TdFEvN;u_UD90V47wO;+3vhQu_)D3>Oziz((8#!R7Os~8R(8>*7xaCt;ARnyYIY8OC<xpQXp'
 b'gXxM#8)h>NXDMXp>Y!uQ()3{r$D`7d(+p;f|4(Sy3qoF?nZU5M8*HZ>XxZ7tBmT%Edz0+1}qe+'
 b'77C4!Pd?N0(CXEh0CfyR1hl0_NOC_QM%R$gh9HN*Aa8LuY-D+pS6X(m87heW}vg8vx29;1tKgj'
 b'BPc8*^0YZD-VF|P)eUq#W1(gO7k1J2p_A5i)-yT<-O|Kl8tUrVX`KO?(;!f19GwDuuS7(|1c#s'
 b'_!Z8`?$?-QbvomsU;A`-;wYBvRAGWo(wY7J&cl<<WM`!1c)%j!>q^|Dn?&saV#V&e&qIYlYqOY'
 b'%Sa1Sqj;^oVc|Ao;}GWj+6H3-xS0{u(0{=lC4b0>oTb@1!#$M|J~ehARM_(Av;Yu{+y4+i=}{T'
 b'&~)AN;?)`)cdI(%Pr(2mJZWzT<K0{w>gc`XJDsc%c1It-t^AU(8>t^-sFLllb#S>+etRdqDeN_'
 b'_^uq*JM}Hfd4N12TuPr;{'
)),'u1').reshape(8,-1).T.copy().view('<f8').ravel()
DELTA,DECAY,ALPHA,TILT,CURVE,STRETCH=_p[:6]
C,W,ids=_p[6:58].view('<c16'),_p[58:346].view('<c16'),_p[346:].astype(int)
power=lambda X,Y:(X,Y,(lambda p:p/p.max())(abs(X)**2+abs(Y)**2))
edge=lambda Z,b,e,R:moments(e,solve(Z+np.einsum('k,kij->ij',C,R),b))[LINK]
predict=lambda m:power(*np.einsum('k,ks,kspij->pij',W,edge(*assemble(m)),PSI))

def assemble(mask):
 Z,b,e,_,_=schur(mask)
 kernels=dict(terms(e,len(b)))
 return (Z,b,e,np.stack(list(kernels.values())))
def solve(A,b):
 _,_,v,info=zsysv(A,b,lwork=64*len(b))
 if info:
  raise np.linalg.LinAlgError(info)
 return v
H=1.524
K=2*np.pi*5/299.792458
DCT=0.965/np.sqrt(2+H**(-2))
WAVE=2*np.sin(K*DCT/2)/DCT
FAVG=np.cos(K*DCT/2)
MASS=3.55*WAVE**2*(1-0.0027j*K/WAVE*FAVG)
FEED=1j*WAVE*H*376.730313668/50
TH,PH=np.deg2rad(np.mgrid[0:181:10,0:360:15])
WEIGHT=np.sin(TH)
WEIGHT /= WEIGHT.sum()
def orbit(m,fold=True):
 m=np.asarray(m)
 if m.shape != (64,64) or not ((m == 0) | (m == 1)).all() or (not m[30:34,30:34].all()):
  raise ValueError('Expected 64x64 binary top metal with centered pad')
 q=np.arange(65*65).reshape(65,65)
 inv=q.copy()
 mult=1
 for a,b in [(m[::-1],q[::-1]),(m[:,::-1],q[:,::-1]),(m.T,q.T),(m[::-1,::-1],q[::-1,::-1]),(m[::-1,::-1].T,q[::-1,::-1].T),(m.T[::-1],q.T[::-1]),(m.T[:,::-1],q.T[:,::-1])]:
  if (a == m).all():
   mult += 1
   if fold:
    np.minimum(inv,b,out=inv)
 if mult == 1:
  raise ValueError('An exact feed-preserving grid symmetry is required')
 return inv
def schur(m):
 m=np.asarray(m)
 rep=orbit(m)
 y,x=np.nonzero(m)
 n=y*65+x
 cells=np.stack([n,n+1,n+66,n+65])
 count=np.bincount(cells.ravel(),minlength=4225)
 B=np.flatnonzero((count > 0) & (count < 4) & (rep.ravel() == np.arange(4225)))
 I=np.flatnonzero((count == 4) & (rep.ravel() == np.arange(4225)))
 nb=len(B)
 sz=nb+len(I)
 index=np.full(4225,-1)
 idx=np.r_[B,I]
 index[idx]=np.arange(sz)
 index=index[rep.ravel()]
 port=index[32*65+32]
 c=index[cells]
 r=np.roll(c,-1,axis=0)
 a=coo_matrix((np.r_[np.bincount(c.ravel(),minlength=sz)*(1-MASS/4),np.full(c.size*2,-0.5),FEED*FAVG],(np.r_[np.arange(sz),c.ravel(),r.ravel(),port],np.r_[np.arange(sz),r.ravel(),c.ravel(),port])),shape=(sz,sz)).tocsc()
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
 Z -= y[:,:-1]
 b=-y[:,-1]
 j,i=np.nonzero(m)
 k=np.pad(m,1)
 side,cell=np.nonzero(np.stack([k[j,i+1],k[j+1,i+2],k[j+2,i+1],k[j+1,i]]) == 0)
 l=c[side,cell]
 r=r[side,cell]
 nx=np.array([0,1,0,-1])[side]
 ny=np.array([-1,0,1,0])[side]
 x2=2*i[cell]-63+nx
 y2=2*j[cell]-63+ny
 assert (l >= 0).all() and (l < nb).all() and (r < nb).all() and (r >= 0).all()
 return (Z,b,(l,r,x2,y2,nx,ny),B,rep)
def edgevol(e,z):
 l,r=e[:2]
 return ((z[l]+z[r])/2,z[r]-z[l])
def incidence(e,n):
 l,r=e[:2]
 i=np.arange(len(l))
 d=sp.csr_matrix((np.ones(len(l)),(i,l)),shape=(len(l),n))
 f=sp.csr_matrix((np.ones(len(l)),(i,r)),shape=(len(l),n))
 return (0.5*(d+f),f-d)
def shear(B,x):
 return B.T@(B.T@x).T
def terms(e,n):
 l,r,x,y,nx,ny=e
 P,D=incidence(e,n)
 dx=0.5*(x[None,:]-x[:,None])
 dy=0.5*(y[None,:]-y[:,None])
 r2=dx*dx+dy*dy
 u=np.sqrt(r2)
 inn=nx[:,None]*nx+ny[:,None]*ny
 face=nx[:,None]*dx+ny[:,None]*dy
 a=(face > 0) & (face.T > 0)
 b=(face < 0) & (face.T < 0)
 gain=H/(2*np.pi)
 E=np.sqrt(r2+0.19)
 green=np.exp(-1j*K*E)/E*gain
 def mass(x):
  return -MASS.real*shear(P,x)
 def gap(x):
  return mass(np.diag(x.sum(1))-x)
 def diag(x):
  return -MASS.real*(P.T@P.multiply(np.asarray(x)[:,None])).toarray()
 yield ('local',-MASS.real*(P.T@P).toarray())
 yield ('gradient',(D.T@D).toarray())
 yield ('mutual',shear(D,green)-K*K*shear(P,green*inn))
 yield ('magnetic',-K*K*shear(P,green*inn))
 yield ('gap2',gap(np.exp(-u/2)*a*(inn == -1)))
 yield ('gap1',gap(np.exp(-u)*a))
 yield ('curl',shear(D,np.exp(-u/1.5)))
 for t,name in [(a,'notch'),(b,'tip')]:
  w=((r2 == 0.5) & t).sum(1)
  yield (name,diag(w))
  yield (name+'D',(D.T@D.multiply(w[:,None])).toarray())
 yield ('corner',mass((r2 == 0.5).astype(float)))
 yield ('convex',mass(np.exp(-u/1.4)*b))
 yield ('1mm',gap((u == 1) & a))
 yield ('2mm',gap((u == 2) & a))
 yield ('gap3',gap(np.exp(-u/4)*a*(inn == -1)))
 yield ('thin',shear(D,np.exp(-u/2)*b))
 yield ('step',shear(D,(r2 == 0.5).astype(float)))
 yield ('slot',shear(D,np.exp(-u/2)*a))
 yield ('end',diag((np.exp(-u*0.5)*a).sum(1)))
 yield ('ends',diag((np.exp(-u*0.5)*b).sum(1)))
 yield ('shift',mass(np.exp(-1j*K*u)))
 yield ('radial',mass(np.exp(-1j*K*u)*inn))
 yield ('slope',shear(D,np.exp(-1j*K*u)))
 yield ('neighbors',mass(np.exp(-u/2)*inn))
 yield ('fringing',mass(green))
def moments(e,v):
 _,_,x,y,nx,ny=e
 n=nx+1j*ny
 z=(x+1j*y)/64+DELTA*n/32
 a=(z*z.conj()).real
 R=np.array([z**i for i in range(8)])
 def monomial(i):
  return np.where(i[:,None] < 0,R[-i].conj(),R[i])
 N=n*monomial(np.arange(7)-1)
 S=n*n*monomial(np.arange(7)-2)
 T=n.conj()*R[1:]
 A=n**3*monomial(np.arange(7)-3)
 forms=np.array([N,R[:7],T,S,-1j*N,1j*T,-1j*S,N*abs(z),A])
 V,dV=edgevol(e,v)
 shape=np.exp(-DECAY*a)*np.array([np.ones_like(a),a,a*a])
 f=forms[FAMILY,ORDER]*shape[POWER]
 x,y=(f.real,f.imag)
 grad=(FAMILY >= 4) & (FAMILY <= 6)
 mix=ALPHA*((FAMILY == 0).astype(int)-(FAMILY == 2))*(POWER < 2)
 u=np.where(grad,x@dV,x@V)+mix*(y@dV)
 w=np.where(grad,y@dV,y@V)-mix*(x@dV)
 return np.stack((u,w),axis=1)
def angular(m,t=TH,p=PH,n=6,mode=0):
 u,v=(np.cos(t),np.sin(t))
 w=np.arange(n)[:,None,None]
 a=np.cos(w*t)
 if m == 0:
  return v*a
 if mode == 1:
  return v**(m-1)*(1+(-1.0)**w*u)*np.cos(w // 2*t)
 return v**(m-1)*a
def angular_basis(m,n):
 p=PH
 t=TH
 if m == 0:
  f=angular(0,n=n)
  return (np.stack([f,f*0],1)[None],np.stack([f*0,f],1)[None])
 u,v=(np.cos(m*p),np.sin(m*p))
 f=angular(m,n=n,mode=1)
 b=f*(-1.0)**np.arange(n)[:,None,None]
 return (np.stack([np.stack([f*u,-b*v],1),np.stack([f*v,b*u],1)]),)
def lift(m,b,n,tilt=0,curve=0,stretch=0):
 a=angular_basis(m,n)[b]
 w=np.tile(WEIGHT.ravel(),2)
 z=np.cos(TH)
 scale=np.exp(tilt*z+curve*z*z)
 a=a*scale[None,None,None]
 if m and stretch:
  a[:,:,1] *= 1+stretch*(1-z*z)
 a=a.reshape(len(a),n,-1)
 U=np.linalg.cholesky(a[0]*w@a[0].T)
 return np.linalg.solve(U,a)
orders=[(0,0,8),(0,1,6),(1,0,12),(2,0,12),(3,0,10),(4,0,10),(5,0,6),(6,0,6)]
def unpack(code):
 k,negative=divmod(int(code),2)
 k,h=divmod(k,7)
 k,i=divmod(k,3)
 k,f=divmod(k,9)
 j,r=divmod(k,12)
 return (j,r,('NOTSGFURA'[f],i,h),1-2*negative)
def link_map():
 decoded=[unpack(code) for code in ids]
 keys=sorted({key for _,_,key,_ in decoded})
 link=np.array([keys.index(key) for _,_,key,_ in decoded])
 psi=np.zeros((len(decoded),2,2,19,24))
 modes=[lift(*spec,TILT,CURVE,STRETCH) for spec in orders]
 for k,(j,i,key,sign) in enumerate(decoded):
  U=modes[j][:,i].reshape(-1,2,19,24)
  if j < 2:
   psi[k,j]=U[0]
  else:
   psi[k,0]=U[0]
   psi[k,1]=sign*U[1]
 family,power,order=zip(*keys)
 fam=np.array(['NOTSGFURA'.index(f) for f in family])
 return (fam,np.array(power),np.array(order),link,psi)
FAMILY,POWER,ORDER,LINK,PSI=link_map()
