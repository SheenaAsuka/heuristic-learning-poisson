from numpy import*
from scipy.linalg import*
a=1+arange(1,8)**3*[*b'Xfuxslr']/5672.4;z=r_[a[::-1],[1]*71,a]
def f(e,b):
 e=e[10:54,10:54]/20-.5;A=zeros((42,43,42))
 for i in 41,0:x=z[1::2,None]/z[::2]+e[1:-1,1:]+e[1:-1,:-1];A[:,42]+=x[:,:-1]+x[:,1:];A[:,i,1:]=-x[:,1:-1];A=A.T;e=e.T
 u=solveh_banded(hstack(A),b[11:53,11:53].flat);u.shape=42,42
 return array([u,*gradient(-u,.1)[::-1]])[:,5:37,5:37]/1e3