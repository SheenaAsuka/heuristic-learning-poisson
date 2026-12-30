from numpy import*
t=arange(1,63)
V=sin(pi*outer(t[13:49],t)/63)*sqrt(2/63)
d=4*sin(pi*t/126)**2
H=1/(d[:,None]+d)
Y,X=mgrid[14.:50.,14.:50.]
def k(s):
 a=(X-Y)/s;w=exp(-.5*a*a)/s
 return w,w*a,w*a*a
K=[k(s) for s in (.8,2,5,12)]
THETA=(.06312331,.02013944,.01420125,.00763025,.09559515,.0702924,-.04119145,.02730107,.06808353,.01521796,.01117107,.01992731,.07977263,.01375163,-.06877872,.01250613)
def green(r):return V@((V.T@r@V)*H)@V.T
def solve(e,b):
 q=e[14:50,14:50]*.1;z=2*(q-1)/(q+1)
 i,j=divmod(b.argmax(),64);x=X-j;y=Y-i
 r=b[14:50,14:50]*.001
 B=int(count_nonzero(diff(q))+count_nonzero(diff(q,axis=0))>600)
 a,c,h,l,m,n,o,p=THETA[8*B:8*B+8]
 I,J=(j-31.5)/992.25,(i-31.5)/992.25
 f=z/maximum(x*x+y*y,1)
 u=f*x+I*z;v=f*y+J*z
 def avg(x):return (x[:,1:]+x[:,:-1])/2
 for _ in (0,1):
  S=0
  for k,(w,t,g) in enumerate(K):
   D=w@u@g-g@u@w-2*t@v@t
   S=S+(c if k==0 else h)*D
  W=avg(q);W=2*(W-1)/(W+1)
  A=x[:,:-1]+.5;R=A*A+y[:,:-1]**2
  P=A/R+I;F=I*(X[:,:-1]-31)+J*(Y[:,:-1]-31.5)
  G=.001*b[i,j]*(W*(P*(a+l*W+n/R)+avg(S)+I*(o+p*F))+m*avg(z)*P)
  r[:,:-1]-=G;r[:,1:]+=G
  r,q,z,x,y,I,J,u,v=r.T,q.T,z.T,y.T,x.T,J,I,v.T,u.T
 t=green(r)
 return t[2:-2,2:-2],5*(t[2:-2,1:-3]-t[2:-2,3:-1]),5*(t[1:-3,2:-2]-t[3:-1,2:-2])
