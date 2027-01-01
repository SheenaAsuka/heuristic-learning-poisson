"""Recompute the 128-patch study and check both compact programs.

Run with python -B examples/antenna_demo.py from a clean checkout.
No network, training step or generated files are required.
"""
import os
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import csv
from pathlib import Path
import sys

import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / "src/antenna"), str(root / "docs/patch/engine")]
import stage1, stage2, stage2_fast, x1, x2
from eligibility import eligible

data = root / "results/antenna"
omega = np.sin(np.deg2rad(np.arange(0, 181, 10)))[:, None]
omega /= omega.sum() * 24


def metrics(pair, ref):
    def power(e):
        p = (abs(e)**2).sum(axis=0)
        return p / p.max()

    def norm(x):
        return np.sqrt((omega * abs(x)**2).sum())

    return norm(power(pair) - power(ref)), norm(pair - ref) / norm(ref)


def read(name):
    with (data / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    with np.load(data / "testsets.npz", allow_pickle=False) as archive:
        masks, fields = archive["m"], archive["reference"]
    assert masks.shape == (128, 64, 64)
    assert fields.shape == (128, 2, 19, 24)
    rows = read("scores.csv")
    for stage, compact in enumerate((x1, x2), start=1):
        weights = [float(r["value"]) for r in read(f"stage{stage}.csv")]
        np.testing.assert_array_equal(compact._p, weights)
    scores = {"H9": [], "H10": [], "H10_5": []}
    worst = np.zeros(3)
    for mask, ref in zip(masks, fields):
        assert eligible(mask)
        a, b = stage1.predict(mask), stage2.predict(mask)
        fast = stage2_fast.predict(mask)
        for k, (u, v) in enumerate(((a, x1.predict(mask)), (b, x2.predict(mask)), (b, fast))):
            np.testing.assert_allclose(u, v, rtol=1e-8, atol=1e-10)
            worst[k] = max(worst[k], np.abs(np.asarray(u) - v).max())
        for model, result in zip(scores, (a, fast, stage2_fast.predict(mask, steps=5))):
            np.testing.assert_allclose(result[2].max(), 1)
            scores[model].append(metrics(np.asarray(result[:2]), ref))
    for model, table in scores.items():
        expected = [[float(r["rmse"]), float(r["complex_rel_l2"])]
                    for r in rows if r["model"] == model]
        np.testing.assert_allclose(table, expected, atol=1e-8, rtol=1e-7)
        rmse, rel = np.mean(table, axis=0)
        print(f"{model:6}  mean power RMSE {rmse:.5f}  complex relative L2 {rel:.2%}")
    print("Max absolute differences (x1, x2, optimized H10)", worst)


if __name__ == "__main__":
    main()
