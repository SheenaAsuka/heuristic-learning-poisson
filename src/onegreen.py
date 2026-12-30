"""Frozen compact exterior-chain Green. Inference needs only chain.py,
parameters.json, NumPy and SciPy. The solve interface is single-sample.
"""
import json
from pathlib import Path
from chain import solve_chain,graded

with Path(__file__).with_name("parameters.json").open(encoding="utf8") as _fp:
    _data=json.load(_fp)
K=_data["default"]
PARAMS={int(i):tuple(item["theta"]) for i,item in _data["by_k"].items()}
THETA=PARAMS[K]

def make_solver(k=K,learned=True):
    """Compile an e,b-independent stencil template. Factorization is
    computed anew each time the returned solve(e,b) function is called.
    """
    if k not in PARAMS:
        raise ValueError("Expected integer k from 0 through 8")
    return solve_chain(PARAMS[k] if learned else graded(k))

solve=make_solver()
solve_manual=make_solver(learned=False)
