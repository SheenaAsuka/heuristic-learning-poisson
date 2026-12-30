from numpy import*
from base64 import b85decode
c=frombuffer(b85decode(b'FFUh2wmF%#6*jlEFffC$%`zb>XgantZnS-<e6gK0AG9~JR;i~ap}NkraXC^g#H_Y6-nbMj3#?n3U@aXoaxTrRgPcM%d#V+$TtFK(>p}V{s6e*AdbLS0AgyaIK`8'),'<f2').astype(float)
t=arange(1,63)
V=sqrt(2/63)*sin(pi*outer(t[13:49],t)/63)
d=4*sin(pi*t/126)**2;H=1/(d[:,None]+d)
Y,X=mgrid[14.:50.,14.:50.]
U=stack((X,Y))+.5;W=stack((Y,X));J=U-31.5;K=W-31.5
def f(a):
 b=a+a
 x=b.copy();x[:,:-1]=a[:,:-1]+a[:,1:]
 b[:-1]=a[:-1]+a[1:]
 return stack((x,b))*.5
def k(s):
 a=(Y-X)/s;b=a+.5/s
 return exp(-a*a/2)/(sqrt(2*pi)*s),a,b*exp(-b*b/2)/(sqrt(2*pi)*s)
N=[k(s) for s in (1,3,9)]
D=[k(s) for s in (2/3,5/3,4,10)]
L=[w/w.sum(1,keepdims=True) for w,a,b in (k(s) for s in (.5,1,2,8))]
def green(r):return V@((V.T@r@V)*H)@V.T
def solve(e,b):
 i,j=divmod(b.argmax(),64)
 o=array([j,i])[:,None,None];du=U-o;dw=W-o[::-1]
 q=e[14:50,14:50]*.1;h=f(q);v=2*(h-1)/(h+1);z=2*(q-1)/(q+1)
 R=du**2+dw**2;a=du/R;x=(o-31.5)/992.25;p=a+x;t=dw/R+x[::-1]
 n=count_nonzero(diff(q))+count_nonzero(diff(q,axis=0));B=minimum(1,n/630)**4
 ca=f(2*(q-1)/(q+1+B));s=((o-31.5)**2).sum()/992.25;F=x*J+x[::-1]*K
 def moment(k,r,_):
  d=k*r;l=d*r
  return k@z@k.T,k@z@l.T-l@z@k.T,2*d@z@d.T
 M,A,E=zip(*(moment(*y) for y in N))
 m1=f(M[0]);m3=f(M[2]);I=array([1,-1])[:,None,None]
 X=f(A[0]+A[1]+A[2])*I;Y=f(E[0]+E[1]+E[2])
 C1=f(A[0])**2+f(E[0])**2;C=X**2+Y**2;u=X*p+Y*t;w=X*x+Y*x[::-1]
 l,y=(2+B)*(h-1)/(h+1+B)*p
 def tensor(k,r,d):
  t=k*r*r
  return stack((k@l@t.T-t@l@k.T-2*d.T@y@d.T,t@y@k.T-k@y@t.T-2*d@l@d))
 Q1,Q2,Q3,Q4=[tensor(*y0) for y0 in D]
 Q=(Q1+Q2+Q3+Q4)*.75
 g=v*(a*(c[0]+c[6]*s+c[4]/R+c[5]*a*a)+x*(c[1]+B*c[16]+c[2]*F)+J*(c[3]*s/31.5**2+B*(c[19]*K*t)/256)+p*((c[7]+B*c[15])*v+(c[8]+B*c[21])*m1+c[9]*m3+(c[10]+B*c[20])*C1+(c[11]+B*c[17])*C+B*c[18]/256*J*J+B*(c[35]*v*m1+c[36]*v*v+c[37]*m1*m1))+c[12]*w+Q*((c[23]+B*c[27])*v+B*c[25]+c[30]*Q*a*R+c[31]*F+B*c[34]*v*v)+Q1*(B*c[28]+c[32]*m3)+Q2*c[24]*v+Q3*c[33]*v)
 g += ca*(c[13]*u+B*c[14]*p+(c[22]+B*c[26])*Q+B*c[29]*Q1)
 g *= b[i,j]*.001/(2*pi)
 r=b[14:50,14:50]*.001
 r[:,:-1] -= g[0,:,:-1]
 r[:,1:] += g[0,:,:-1]
 r[:-1] -= g[1,:-1]
 r[1:] += g[1,:-1]
 z=green(r)
 def pool(k):
  m=k@q@k.T;p=k@z@k.T;w=(k@(q*z)@k.T-p*m)/(m+q)
  return m,w,p-z+w
 m,w,h=pool(L[0]);P=q!=1
 if n>=630:
  a,d,i=pool(L[1]);b,j,k=pool(L[2])
  u=z+h*(c[42]+c[43]*(m-q)/(m+q))+i*(c[44]+c[45]*P)+c[46]*j+c[47]*k*(b-1)/(b+1)+c[48]*pool(L[3])[2]
 else:u=z+h*(c[38]*(m-1)/(m+1)+c[40]*(L[0]@P@L[0].T))+c[39]*w*P+c[41]*pool(L[2])[2]*P
 return u[2:-2,2:-2],5*(u[2:-2,1:-3]-u[2:-2,3:-1]),5*(u[1:-3,2:-2]-u[3:-1,2:-2])
