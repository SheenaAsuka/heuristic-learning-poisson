"""Audit the published table. Pass a replay directory for a paired numerical comparison."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'
STAGES = ('p403', 'blend49')


def main(replay):
    frozen = json.loads((RESULTS / 'freeze.json').read_text(encoding='utf-8'))
    for file in (ROOT / 'src').iterdir():
        if file.name in frozen['sha256']:
            assert hashlib.sha256(file.read_bytes()).hexdigest() == frozen['sha256'][file.name], file
    assert (ROOT / 'src/p403.py').stat().st_size == 403
    with gzip.open(RESULTS / 'paired.csv.gz', 'rt', encoding='utf-8', newline='') as f:
        cases = list(csv.DictReader(f))
    assert len(cases) == 10400
    assert len({row['input_sha256'] for row in cases}) == len(cases)
    kinds = np.array([int(r['kind']) for r in cases])
    assert np.array_equal(np.bincount(kinds), [0] + [2000]*5 + [200]*2)
    names = ['main','center','same','mixed','offset','blocks','pixel_stress','shift_stress']
    with (RESULTS / 'results.csv').open(encoding='utf-8-sig', newline='') as f:
        summary = list(csv.DictReader(f))
    for row in summary:
        group = names.index(row['group'])
        idx = kinds == group if group else kinds <= 5
        assert int(row['n']) == int(idx.sum())
        def series(field):
            return np.array([float(r[row['method']+'_'+field]) for r in cases])[idx]
        e, p, ms = series('field_pct'), series('phi_pct'), series('us') / 1000.
        measured = dict(E_mean_pct=e.mean(), E_p95_pct=np.percentile(e,95), E_max_pct=e.max(),
                        phi_mean_pct=p.mean(), median_ms=np.median(ms), mean_ms=ms.mean(),
                        p95_ms=np.percentile(ms,95), inner_balance_pct=series('inner_balance_pct').mean())
        for key,val in measured.items():
            np.testing.assert_allclose(val,float(row[key]),rtol=1e-10,atol=1e-11)
    print('Verified', len(cases), 'distinct inputs and', len(summary), 'summary rows.')
    if replay:
        with (replay / 'paired.csv').open(encoding='utf-8', newline='') as f:
            new = list(csv.DictReader(f))
        assert len(new)==len(cases)
        assert [r['input_sha256'] for r in new]==[r['input_sha256'] for r in cases]
        for stage in STAGES:
            for field in ('phi_pct','field_pct'):
                key = stage + '_' + field
                x, y = [np.array([float(r[key]) for r in table]) for table in (cases,new)]
                np.testing.assert_allclose(x, y, rtol=1e-7, atol=1e-8)
                print(key,'max absolute change (percentage points)',np.max(abs(x-y)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('replay', nargs='?', type=Path)
    main(parser.parse_args().replay)
