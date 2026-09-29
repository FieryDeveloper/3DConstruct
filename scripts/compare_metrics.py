"""Paired per-object comparison of two metrics_*.json files (same subset): mean diff, bootstrap CI, worst objects."""
import json
import sys

import numpy as np

key = "align24_icp"
a_path, b_path = sys.argv[1], sys.argv[2]
A = {r["id"]: r[key]["chamfer"] for r in json.load(open(a_path))["rows"]}
B = {r["id"]: r[key]["chamfer"] for r in json.load(open(b_path))["rows"]}
ids = sorted(set(A) & set(B))
a, b = np.array([A[i] for i in ids]), np.array([B[i] for i in ids])
d = b - a
rng = np.random.default_rng(0)
boot = d[rng.integers(0, len(d), (5000, len(d)))].mean(1)
print(f"{b_path} vs {a_path} ({key} CD, n={len(ids)})")
print(f"  mean A={a.mean():.4f}  mean B={b.mean():.4f}  rel={(b.mean() / a.mean() - 1) * 100:+.1f}%")
print(f"  paired diff B-A = {d.mean():+.4f}  95% CI [{np.percentile(boot, 2.5):+.4f}, {np.percentile(boot, 97.5):+.4f}]")
print(f"  median rel diff = {np.median(d / a) * 100:+.1f}%  B worse on {(d > 0).sum()}/{len(d)}")
print(f"  mean without top-3 |diff| objects: A={np.delete(a, np.argsort(-abs(d))[:3]).mean():.4f} "
      f"B={np.delete(b, np.argsort(-abs(d))[:3]).mean():.4f}")
for i in np.argsort(-abs(d))[:5]:
    print(f"    {ids[i]}: A={a[i]:.4f} B={b[i]:.4f}")
