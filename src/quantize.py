"""Fit 7 printable bytes to the frozen 3-layer transfer family. No test data."""
from pathlib import Path
import json,sys,os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='1'
import numpy as np
import projection,strip,search,environment as env,onegreen
def bank():
    for t in [3600,3800,4096,4500,5000,5300,5500,5600,5700,5800,5900]:yield 'cubic envelope',3,t,0
def norm(x):
    return (x*x).sum(1)
def response(x,s):
    q=1./x[:,6:7]
    for i in (4,2,0):
        q=q+s[None,:]*x[:,i+1:i+2]
        q=q/(1+x[:,i:i+1]*q)
    return q
def quantize(radius=2):
    train=env.dataset(*search.TRAIN)
    valid=env.dataset(*search.VALIDATION)
    H,P=projection.gram(train)
    s=projection.s
    y=strip.exact(s)
    vals,U=np.linalg.eigh(H+.33**2*P)
    W=U[:,-14:]*np.sqrt(np.maximum(vals[-14:],0.))
    center=np.array(onegreen.THETA)
    assert len(center)==7
    delta=np.indices((2*radius+1,)*7,dtype=np.int16).reshape(7,-1).T-radius
    rows=[]
    for family,p,t,offset in bank():
        q=np.arange(1,len(center)+1,dtype=float)**p
        z=np.rint((center-1)*t/q).astype(np.int16)
        codes=delta+z
        codes=codes[((codes>=33)&(codes<=126)&(codes!=39)&(codes!=92)).all(axis=1)]
        if len(codes)==0:continue
        # Total resistance from row 14 to the grounded boundary is 14.
        # With 4 base units this leaves exactly 10, so no scale is stored.
        scales=(codes[:,::2]@q[::2])/10
        x=1+codes*q/scales[:,None]
        losses=[]
        for batch in np.array_split(x,1+len(x)//4000):
            v=(response(batch,s)-y)@W
            losses.append(norm(v))
        losses=np.concatenate(losses)
        j=losses.argmin()
        raw=bytes(codes[j].astype('u1')).decode('ascii')
        rows.append(dict(family=family,anchor=t,derived_scale=float(scales[j]),power=p,offset=offset,payload=raw,theta=x[j].tolist(),trials=len(codes),estimated=100*losses[j]**.5))
    return rows,train,valid

def run():
    rows,train,valid=quantize()
    # Select by projected response using only training data after decoder design.
    chosen=min(rows,key=lambda x:x['estimated'])
    raw=np.rint(np.array(onegreen.THETA)*12+22).astype('u1')
    naive=dict(family='direct rounding',payload=bytes(raw).decode('ascii'),theta=((raw-22)/12).tolist())
    for trial in rows+[naive]:
        trial['train']=search.score(trial['theta'],train)
        trial['dev']=search.score(trial['theta'],valid)
    return dict(k=3,train=search.TRAIN,validation=search.VALIDATION,chosen=chosen,naive=naive,
        evaluated_with_repetitions=sum(r['trials'] for r in rows),shortlist=rows,
        decoder='c[i] = i^3 * ASCII[i] for i=1..7. a = 1+10*c/sum(c[::2]). Total storage is seven printable bytes plus formula. No scale stored.',
        selection='Explored linear codes, powers, a cubic envelope with fitted scale and with fixed total resistance on train and development. Final search minimizes a rank-14 projected training loss per anchor within +/-2 units. Test independent of all choices.')
if __name__=='__main__':
    result=run()
    print(result['chosen'],result['evaluated_with_repetitions'])
    with Path(sys.argv[1]).open('x',encoding='utf8') as f: json.dump(result,f,indent=2,allow_nan=False)
