"""Calibration-probe table: data/outputs/region2sil_rows_<tag>_probe.json -> results/region2/probe_table.md

Each probe's score is calibrated per object exactly like model outputs (copy of edited = 1, copy of typical = 0,
objects with copy gap < 0.5 dropped). Reports the mean over all objects of all sets and the share of objects
that land in the wrong half (good probe < 0.5, bad probe > 0.5).
"""
import glob
import json
from collections import defaultdict

import numpy as np

KEYS = {"evidence_kept@0.02": "v2, added part", "prior_fill@0.02": "v2, removed part", "silhouette@2d": "Metric B (2D)"}
PROBES = [("goodpose", "edited object, random pose", True), ("goodnoise", "edited object + 1% noise", True),
          ("typical", "typical object", False), ("other", "a different object", False),
          ("sphere", "sphere", False), ("box", "bounding box", False)]
vals = defaultdict(list)  # (probe, key) -> [(tag, normalized score)]
for f in sorted(glob.glob("data/outputs/region2sil_rows_*_probe.json")):
    tag = f.split("rows_")[1][:-len("_probe.json")]
    rows = json.load(open(f))
    cal = {(r["id"], r["model"]): r for r in rows if r["model"].startswith("copy") and "error" not in r}
    for r in rows:
        if r["model"].startswith("copy") or "error" in r:
            continue
        for k in KEYS:
            a, b = cal.get((r["id"], "copy_canon"), {}).get(k), cal.get((r["id"], "copy_cf"), {}).get(k)
            if k in r and a is not None and b is not None and abs(b - a) >= 0.5:
                vals[(r["model"], k)].append((tag, (r[k] - a) / (b - a)))

lines = ["# Calibration probes: how the scores treat known-good and known-bad outputs", "",
         "Scale as for model outputs: 1 = followed the image, 0 = typical version. Every object of all 30 sets. "
         "Cell: mean (share of objects on the wrong side of 0.5; n objects). Made by `scripts/probe_table.py`.", "",
         "| Probe | Should be | " + " | ".join(KEYS.values()) + " |", "|---|---|" + "---|" * len(KEYS)]
for p, desc, good in PROBES:
    cells = []
    for k in KEYS:
        x = np.array([v for _, v in vals[(p, k)]])
        if len(x) == 0:
            cells.append("-")
            continue
        wrong = (x < 0.5).mean() if good else (x > 0.5).mean()
        cells.append(f"{x.mean():.2f} ({wrong:.0%} wrong; n={len(x)})")
    lines.append(f"| {desc} | {'~1' if good else 'low'} | " + " | ".join(cells) + " |")
lines += ["", "## Sets where a bad probe scores above 0.5 on average", ""]
for p, desc, good in PROBES:
    if good:
        continue
    for k in KEYS:
        by = defaultdict(list)
        for t, v in vals[(p, k)]:
            by[t].append(v)
        bad = [f"{t} {np.mean(v):.2f}" for t, v in sorted(by.items()) if np.mean(v) > 0.5]
        if bad:
            lines.append(f"- {desc}, {KEYS[k]}: " + ", ".join(bad))
open("results/region2/probe_table.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
