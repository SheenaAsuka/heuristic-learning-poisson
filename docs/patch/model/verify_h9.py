"""Recompute the published 5 GHz holdout using only NumPy. No fitting."""
import os
for lib in ("OPENBLAS", "MKL", "OMP"):
    os.environ[lib + "_NUM_THREADS"] = "1"

import csv
from pathlib import Path
import numpy as np
import h9_source as h9

ROOT = Path(__file__).resolve().parent


def rows(filename):
    with (ROOT / filename).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def pattern(field):
    power = (abs(field)**2).sum(axis=1)
    return power / power.max(axis=(1, 2), keepdims=True)


def main():
    table = rows("parameter_index.csv")
    np.testing.assert_array_equal([int(r["index_zero_based"]) for r in table], np.arange(1000))
    params = np.array([float(r["value"]) for r in table])
    np.testing.assert_array_equal(params[:993], h9.V)
    np.testing.assert_array_equal(params[993:], [1.8, .14, .014, .85, .75, .75, .77])
    with np.load(ROOT / "audit_labels.npz", allow_pickle=False) as data:
        masks, ref = data["m"], data["reference"]
    np.testing.assert_equal(masks.shape, (64, 64, 64))
    np.testing.assert_equal(ref.shape, (64, 2, 19, 24))
    pred = [h9.predict(mask) for mask in masks]
    field = np.stack([np.stack(p[:2]) for p in pred])
    power = np.stack([p[2] for p in pred])
    np.testing.assert_allclose(power, pattern(field), atol=1e-12)
    weights = np.sin(np.deg2rad(np.arange(0, 181, 10)))[:, None]
    weights /= weights.sum() * 24
    rmse = np.sqrt((((power - pattern(ref))**2)*weights).sum(axis=(1, 2)))
    energy = abs(ref)**2 * weights
    total = energy.sum(axis=(1, 2, 3))
    rel = np.sqrt((abs(field-ref)**2 * weights).sum(axis=(1, 2, 3))/total)
    phase = np.rad2deg((abs(np.angle(field*ref.conj())) * energy).sum(axis=(1, 2, 3))/total)
    saved = [r for r in rows("test.csv") if r["model"] == "H9"]
    np.testing.assert_array_equal([int(r["index"]) for r in saved], np.arange(128, 192))
    for metric, actual in (("rmse", rmse), ("complex_rel_l2", rel), ("phase_deg", phase)):
        expected = [float(r[metric]) for r in saved]
        np.testing.assert_allclose(actual, expected, rtol=1e-6, atol=1e-8)
        print(f"{metric:>16s}  {actual.mean():.8f}")
    print(f"RMSE below 0.1    {(rmse < .1).sum()}/64")
    print("PASS")


if __name__ == "__main__":
    main()
