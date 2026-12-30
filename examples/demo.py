"""Run after extracting. python -B example.py"""
from pathlib import Path
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import p403, explicit49

with np.load(Path(__file__).parent/'case0257.npz') as s:
    e,b,ref=s['eps'],s['src'],s['ref']
for name,fn,err in [('Stage 1',p403.f,.0013236707752286),('Stage 2',explicit49.solve,1.36606177046)]:
    phi,ex,ey=fn(e,b)
    field=np.stack((ex,ey))
    actual=100*np.linalg.norm(field-ref[1:])/np.linalg.norm(ref[1:])
    assert np.isclose(actual,err)
    print(name,'E error %.8f%%'%actual)
