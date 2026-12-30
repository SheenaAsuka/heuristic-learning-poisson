"""Independent inference audit, including model import with decomposition routines blocked."""
from pathlib import Path
import os,sys,json,hashlib,importlib
for k in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from contextlib import ExitStack
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import environment as env
import scipy.linalg as la
import scipy.sparse.linalg as sla
def run():
    inputs=[env.case(i,np.random.default_rng(869+i)) for i in [0,1,2,3,4,5,6,7]]
    def reject(*a,**kw):raise AssertionError('Unexpected linear solve, decomposition or inverse')
    audit={}
    with ExitStack() as context:
        for mod in (np.linalg,la,sla):
            for name in ('inv','pinv','solve','lstsq','cholesky','qr','eigh','eig','svd','lu','lu_factor','solve_banded','solveh_banded','solve_triangular','spsolve','splu','cg','gmres','factorized','cho_solve','cho_factor'):
                if hasattr(mod,name):
                    context.enter_context(patch.object(mod,name,new=reject))
        for label,entry in [('explicit49','green'),('compact49','green'),('mini16','green'),('joint49','green'),('flux_policy','greens')]:
            m=importlib.import_module(label)
            assert len(getattr(m,'THETA',getattr(m,'c',[])))<50
            norms=[]
            def logged(r):
                norms.append((list(r.shape),float(r.sum())))
                assert r.shape==(36,36)
                return original(r)
            original=getattr(m,entry)
            samples=[]
            for k,(e,b) in enumerate(inputs):
                e.flags.writeable=b.flags.writeable=False
                with patch.object(m,entry,logged):
                    f=np.array(m.solve(e,b))
                assert np.isfinite(f).all() and f.shape==(3,32,32)
                assert abs(norms[-1][1]-.1)<1e-12
                g=np.array(m.solve(e[:,::-1],b[:,::-1]))[:,:,::-1]
                g[1]*=-1
                h=np.array(m.solve(e.T,b.T))[[0,2,1]].transpose(0,2,1)
                sc=np.array(m.solve(e,2*b))
                u,x,y=f
                res=[np.max(abs(f-g)),np.max(abs(f-h)),np.max(abs(sc-2*f)),
                     np.max(abs(x[:,1:-1]-5*(u[:,:-2]-u[:,2:]))),np.max(abs(y[1:-1]-5*(u[:-2]-u[2:])))]
                assert max(res)<1e-11,(label,res)
                samples.append(res)
            assert len(norms)==len(samples)
            audit[label]=dict(calls=len(norms),cases=len(samples),shape=norms[0][0],max_charge_delta=max(abs(v-.1) for _,v in norms),
                 max_abs=dict(zip(['reflection','transpose','scale','Ex','Ey'],np.max(samples,axis=0).tolist())),bytes=Path(m.__file__).stat().st_size)
    # Confirm exported expressions agree with the regression design on the same geometry.
    import explicit49,compact49,polar_design,alt_pool,mini16,moment_design
    fit=json.loads((ROOT/'src/blend_results.json').read_text())['winner']
    assert len(fit['weights'])==38 and [len(c[1]) for c in fit['filters']]==[4,7]
    assert np.array_equal(explicit49.THETA,fit['weights']+fit['filters'][0][1]+fit['filters'][1][1])
    assert np.array_equal(compact49.c,np.asarray(explicit49.THETA,dtype='f2'))
    delta=0.
    for e,b in inputs:
        A=polar_design.basis(e,b)
        q=.1*e[14:50,14:50]
        rough=(np.count_nonzero(np.diff(q))+np.count_nonzero(np.diff(q,axis=0))>=630)
        z=A[0]+np.einsum('k,kij->ij',fit['weights'],A[fit['indices']])
        out=alt_pool.readout(z,q,*fit['filters'][int(rough)])
        delta=max(delta,np.max(abs(np.array(moment_design.fields(out))-np.array(explicit49.solve(e,b)))),
                  np.max(abs(np.array(compact49.solve(e,b))-np.array(explicit49.solve(e,b,compact49.c)))))
    assert delta<1.e-11
    audit['max_design_delta']=float(delta)
    audit['note']='Run-time blocks on common NumPy/SciPy solve, decomposition and inverse APIs during import and inference. Offline regression and independent verification outside that block.'
    return audit
if __name__=='__main__':
    report=run()
    print(report)
    with Path(sys.argv[1]).open('x') as file:json.dump(report,file,indent=2)
