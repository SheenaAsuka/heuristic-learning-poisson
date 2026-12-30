"""Paired CPU benchmark. All case-dependent work is included in each timed call."""
import os,sys
for key in ('MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import argparse,hashlib,secrets,json,csv,platform
from pathlib import Path
from datetime import datetime
from time import perf_counter as clock,perf_counter_ns as tick
import numpy as np,scipy
from registry import env,HERE,DEVELOPMENT,summary,score,registry

def cpu_pick():
    import ctypes as ct, struct, psutil, os
    proc=psutil.Process()
    allowed=proc.cpu_affinity()
    # Windows CPU set metadata. Optimize only the current scorer process.
    options,info=[],{}
    if os.name=='nt':
        n=ct.c_uint32(0)
        f=ct.WinDLL('kernel32').GetSystemCpuSetInformation
        f(None,0,ct.byref(n),None,0)
        buf=ct.create_string_buffer(n.value)
        ok=f(buf,n,ct.byref(n),None,0)
        offset=0
        while ok and offset<n.value:
            length,t=struct.unpack_from('<II',buf,offset)
            if length<20:break
            if t==0:
                group,logical,core,cache,node,eff=struct.unpack_from('<HBBBBB',buf,offset+12)
                if group==0 and logical in allowed:
                    options.append((eff,core,-logical))
            offset+=length
    if options:
        mx=max(options)[0]
        choices=[(core,-idx) for eff,core,idx in options if eff==mx]
        core,target=sorted(choices,key=lambda t:(-t[0],t[1]))[0]
        info=dict(efficiency_class=mx,physical_core=core)
    else:
        target=allowed[0]
    proc.cpu_affinity([target])
    return {'logical_index':target,**info, 'initially_allowed':allowed,'effective':proc.cpu_affinity()},options

def cpu_info():
    try:
        pin,options=cpu_pick()
    except Exception as exc:
        pin={'failure':str(exc)}
    try:
        import mkl
        blas=[mkl.get_version_string(),mkl.get_max_threads()]
    except ImportError:
        blas=['see thread environment',1]
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'HARDWARE\DESCRIPTION\System\CentralProcessor\0') as key:
            name=winreg.QueryValueEx(key,'ProcessorNameString')[0]
    except Exception:
        name=platform.processor()
    return dict(cpu=name,affinity=pin,blas=blas,python=sys.version,numpy=np.__version__,scipy=scipy.__version__)

def dump(f,x):
    with f.open('x',encoding='utf8') as h:json.dump(x,h,indent=2,allow_nan=False)

def sig(e,b):
    z=hashlib.sha256(e[16:48,16:48].tobytes())
    z.update(b.tobytes())
    return z.digest()

def exclusion():
    data=(HERE.parent/'00_inputs/earlier_hashes.bin').read_bytes()
    exclude={data[i:i+32] for i in range(0,len(data),32)}
    for seed,n in DEVELOPMENT:
        d=np.random.default_rng(seed)
        for i in range(n):
            exclude.add(sig(*env.case(i%5+1,d)))
    return exclude

def cases(seed,n,extra,exclude,skipped):
    rng=np.random.default_rng(seed)
    seen=set(exclude)
    for i in range(n+2*extra):
        grp=i%5+1 if i<n else 6+int(i>=n+extra)
        while True:
            e,b=env.case(grp if grp!=7 else 1+i%5,rng)
            if grp==7:b=np.roll(b,1,axis=1)
            key=sig(e,b)
            if key not in seen: break
            skipped['dev' if key in exclude else 'duplicate']+=1
        seen.add(key)
        e.flags.writeable=b.flags.writeable=False
        yield i,grp,e,b,key.hex()

def fingerprint():
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.iterdir()) if p.suffix in {'.py','.json','.npz','.npy'}}

def timed(fn,e,b):
    t=tick()
    value=fn(e,b)
    dt=(tick()-t)*.001
    return value,dt

def describe(a):
    return dict(n=len(a),**{m:summary(a[:,j]) for j,m in enumerate(METRICS)},
                pass_rate=float(np.mean((a[:,0]<3)&(a[:,1]<5))))

METRICS=('phi_pct','field_pct','inner_balance_pct','us')
GROUPS=('main','center','same','mixed','offset','blocks','pixel_stress','shift_stress')

def main(args):
    out=args.out
    out.mkdir(parents=True,exist_ok=False)
    n,extra=args.n,args.stress
    assert n>=5 and n%5==0 and extra>=1
    hw=cpu_info()
    hashes=fingerprint()
    models=registry()
    exclude=exclusion()
    print('Host',hw,'development exclusions',len(exclude),flush=True)
    seed=args.seed if args.seed is not None else secrets.randbits(63)
    manifest=dict(sha256=hashes,seed=seed,n=n,stress=extra,development=DEVELOPMENT,order_seed=571029,
        started=datetime.now().astimezone().isoformat(),hardware=hw,models=list(models),preselected='blend49',
        protocol='Warm single-case calls on new inputs, random order per case, including setup, operator and derivatives. No scoring or import. No repeats of known train/development examples or within holdout.')
    dump(out/'freeze.json',manifest)
    t0=clock()
    rng=np.random.default_rng(8771)
    for j in range(10):
        e,b=env.case(1+j%5,rng)
        for fn in models.values():fn(e,b)
    total=n+2*extra
    table={name:np.empty((total,4)) for name in models}
    g=np.empty(total,dtype=int)
    order=list(models)
    shuffle=np.random.default_rng(manifest['order_seed'])
    skipped=dict(dev=0,duplicate=0)
    worst=-1.
    pack=None
    with (out/'paired.csv').open('x',newline='',encoding='utf8') as f:
        writer=csv.writer(f)
        writer.writerow(['index','kind','source_col','input_sha256']+[k+'_'+m for k in models for m in METRICS])
        for i,group,e,b,key in cases(seed,n,extra,exclude,skipped):
            g[i]=group
            shuffle.shuffle(order)
            res={}
            for tag in order:
                res[tag],table[tag][i,3]=timed(models[tag],e,b)
            truth=res['full']
            assert np.min(truth[0])>0
            for tag in models:table[tag][i,:3]=score(res[tag],truth,e,b)
            if i<n and table['blend49'][i,1]>worst:
                worst=table['blend49'][i,1]
                pack=dict(index=i,kind=group,epsilon=e,source=b,
                    **{k:np.array(res[k]) for k in ('full','blend49','p403','previous32','mini16','polar49')})
            writer.writerow([i,group,b[14].argmax(),key]+[x for k in models for x in table[k][i]])
            if (i+1)%1000==0:print('completed',i+1,'elapsed',round(clock()-t0,1),flush=True)
    assert hashes==fingerprint()
    with (out/'worst_blend49.npz').open('xb') as f:np.savez_compressed(f,**pack)
    report={group:{k:describe(a[(g==j) if j else (g<=5)]) for k,a in table.items()} for j,group in enumerate(GROUPS)}
    old=table['p403'][:n]
    comparisons={}
    for k,a in table.items():
        a=a[:n]
        comparisons[k]=dict(mean_E_ratio=float(a[:,1].mean()/old[:,1].mean()),
            fraction_E_better=float(np.mean(a[:,1]<old[:,1])),
            mean_t_speedup=float(old[:,3].mean()/a[:,3].mean()),
            median_t_speedup=float(np.median(old[:,3])/np.median(a[:,3])),
            fraction_faster=float(np.mean(a[:,3]<old[:,3])))
        print(k,*['%.7g'%x for x in [a[:,0].mean(),a[:,1].mean(),np.percentile(a[:,1],95),a[:,1].max(),a[:,3].mean(),np.median(a[:,3])]])
    final=dict(results=report,relative_to_p403=comparisons,n_excluded=len(exclude),resampled=skipped,
              worst_blend49=pack['index'],elapsed_s=clock()-t0)
    dump(out/'summary.json',final)
    print('ok',seed,'resampled',skipped,'seconds',final['elapsed_s'])
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--n',type=int,default=10000)
    ap.add_argument('--stress',type=int,default=200)
    ap.add_argument('--seed',type=int)
    main(ap.parse_args())
