"""Offline geometric inclusion rule. No E-fields, radiation metrics or labels."""
import numpy as np
from scipy.ndimage import label,binary_opening
"""Exact pixel symmetries of a 64-mm top metal sheet. No approximation or rounding."""
def symmetries(mask,through_feed=False):
    """List generators. Half-turn and point symmetry are the same operation."""
    m=np.asarray(mask)
    if m.shape!=(64,64) or not ((m==0)|(m==1)).all() or not m.any():return ()
    if not through_feed:
        y,x=np.nonzero(m)
        m=m[y.min():y.max()+1,x.min():x.max()+1]
    return tuple(name for name,a in (
        ("mirror_x",m[::-1,:]),("mirror_y",m[:,::-1]),("diag",m.T),
        ("anti_diag",m[::-1,::-1].T),("C2",m[::-1,::-1]),("C4",np.rot90(m))
        ) if np.array_equal(m,a))

def describe(mask):
    m=np.asarray(mask)
    if m.shape!=(64,64) or not np.all((m==0)|(m==1)) or not np.all(m[30:34,30:34]):
        raise ValueError('Only a 2D PEC top mask with a 4x4 central metal pad is allowed')
    a=int(m.sum());z=np.pad(m.astype(int),1)
    p=int(abs(np.diff(z,axis=0)).sum()+abs(np.diff(z,axis=1)).sum())
    g,n=label(m)
    areas=np.bincount(g.ravel())[1:]
    tiny=int(((areas<=16)&(np.arange(1,n+1)!=g[31,31])).sum())
    thin=int(a-binary_opening(m,np.ones((3,3))).sum())
    reasons=[]
    if n>6:reasons.append('more_than_6_pieces')
    if tiny>3:reasons.append('more_than_3_small_islands')
    if 10*p>7*a:reasons.append('edge_density')
    if 5*thin>a and 20*p>11*a:reasons.append('narrow_detail')
    sym=symmetries(m);feed=symmetries(m,True)
    if not feed:reasons.append('no_exact_symmetry_fixing_the_feed')
    return dict(symmetries=sym,feed_preserving=feed,area=a,perimeter=p,components=int(n),small_islands=tiny,
                fraction_thin=thin/a,edge_density=p/a,keep=not reasons,reasons=reasons)
def eligible(mask):
    return describe(mask)['keep']
