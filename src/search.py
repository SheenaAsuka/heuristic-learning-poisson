"""Offline search and calibration.

python -B search.py OUTPUT_DIRECTORY
This creates two fresh files exclusively. Use a new directory to reproduce.
Set OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=1.
"""
import json
import sys
from pathlib import Path
import numpy as np
import environment as env
import strip,chain,projection,interpolate

TRAIN=(803701,50)
VALIDATION=(803702,150)

def score(theta,data):
    f=chain.solve_chain(theta)
    truth=np.stack(env.fields(data[2]),axis=1)
    pred=np.array([f(e,b) for e,b in zip(*data[:2])])
    diff=pred-truth
    def norm(q):
        return np.sqrt((q*q).sum(axis=(1,2,3)))
    E=100*norm(diff[:,1:])/norm(truth[:,1:])
    P=100*np.mean(abs(diff[:,0]/truth[:,0]),axis=(1,2))
    return dict(field_pct=float(E.mean()),potential_pct=float(P.mean()),
                field_p95_pct=float(np.percentile(E,95)),
                field_by_group_pct=E.reshape(-1,5).mean(axis=0).tolist())

def candidates(k,grams):
    yield 'graded',chain.graded(k),0
    if k<=6:
        a,calls=strip.fit(k)
        yield 'strip',a,calls
    if k:
        # Lanczos terminal vector after the last coefficient is unused.
        with np.errstate(invalid='ignore'):
            a0=interpolate.interpolate(interpolate.grid(k))
        yield 'multipoint',a0,0
    else:
        a0=chain.graded(0)
    for label,diag,rho in [('diagonal',True,.33),('projected',False,.33),
                           ('field',False,.1),('balanced',False,1.)]:
        max_eval=1000 if k<=4 or label!='projected' else 8000
        a,calls=projection.tune(a0,grams,rho=rho,max_eval=max_eval,diag=diag)
        yield label,a,calls

def run():
    train=env.dataset(*TRAIN)
    valid=env.dataset(*VALIDATION)
    grams=projection.gram(train)
    tables={}
    models={}
    for k in range(9):
        rows={}
        for label,a,n in candidates(k,grams):
            positive=np.all(a>0) and np.all(np.isfinite(a))
            if not positive:
                raise ValueError('Nonpositive or nonfinite calibration')
            t=score(a,train)
            v=score(a,valid)
            rows[label]=dict(theta=a.tolist(),evaluations=n,train=t,validation=v)
        def loss(label):
            q=rows[label]['train']
            return q['field_pct']+.2*q['potential_pct']
        best=min(rows,key=loss)
        # Prefer the same projected surrogate if within 10% of minimum.
        name='projected' if loss('projected')<=1.10*loss(best) else best
        models[k]=dict(formula=name,theta=rows[name]['theta'])
        tables[k]=rows
        v=rows[name]['validation']
        print(k,name,v['field_pct'],v['potential_pct'],flush=True)
    def meets_target(k):
        v=tables[k][models[k]['formula']]['validation']
        return v['field_pct']<.002 and v['potential_pct']<.001
    k0=min(k for k in models if meets_target(k))
    params=dict(default=k0,by_k=models)
    results=dict(train=TRAIN,validation=VALIDATION,
                 score='mean field percent + 0.2 * mean potential percent, train',
                 tie='prefer projected if within 10% of minimum',
                 default='smallest k with validation means E < .002%, phi < .001%',
                 candidates=tables)
    return params,results

if __name__=='__main__':
    dest=Path(sys.argv[1])
    dest.mkdir(parents=True,exist_ok=True)
    targets=[dest/'parameters.json',dest/'search_log.json']
    if any(p.exists() for p in targets):
        raise FileExistsError('Select a fresh output directory')
    for p,obj in zip(targets,run()):
        with p.open('x',encoding='utf8') as fp:
            json.dump(obj,fp,indent=2,allow_nan=False)
            fp.write('\n')
