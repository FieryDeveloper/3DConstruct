"""Multi-view conditioning results -> results/mv/mv.md (+ mv.png)

For every <set>_mv tag: TRELLIS single-view V, P, O, C beside the two-view conditions M (V+P) and N (V+O).
v2 = calibrated region score (region2_summary_<set>_mv.json; 1 = built the edit as shown, 0 = typical), 2 % threshold,
seeds averaged, mean [95 % CI] over objects; PDRn from m6_summary_<set>_mv.json.
Headline key per set as in region2_headline.py (evidence_kept for added/changed parts, prior_fill for removals).
  python scripts/mv_results.py [--root results]      (root: where the summary files live; data/outputs on the cluster)
"""
import argparse
import glob
import json
import os

import numpy as np

REMOVED = {"chair_3leg", "table_3leg", "onearm", "onearm_b", "eyeglasses_1lens", "mug_nohandle", "shortleg", "shortleg_b", "table_shortleg"}
ap = argparse.ArgumentParser()
ap.add_argument("--root", default="results")
A = ap.parse_args()


def cell(d, k):
    v = d.get(k)
    return (v["mean"], v["ci95"][0], v["ci95"][1], v["n_obj"]) if v and v.get("n_obj", 0) >= 5 else None


def find(pattern):
    hits = glob.glob(pattern, recursive=True)
    return hits[0] if hits else None


def fmt(x):
    return f"{x[0]:.2f} [{x[1]:.2f}, {x[2]:.2f}]" if x else "-"


def short(x):
    return f"{x[0]:.2f}" if x else "-"


sets = sorted({os.path.basename(p).split("_summary_", 1)[1][:-len("_mv.json")]
               for p in glob.glob(f"{A.root}/**/*_summary_*_mv.json", recursive=True)})
lines = ["# Multi-view conditioning (TRELLIS, two input views)", "",
         "M = V + P renders (both show the edit, two angles), N = V + O renders (edit view plus the far side). Single-view "
         "V/P/O/C of the same objects and seeds beside them. v2 region score: 1 = built the edit as shown, 0 = typical part. "
         "PDRn: 0 = copy of the image, 1 = typical object. Mean [95 % CI] over objects, seeds averaged; cells with < 5 objects left out.",
         "", "| Set | n | v2 V | v2 M (V+P) | v2 P | v2 N (V+O) | v2 O | v2 C | PDRn V / M / N / O |",
         "|---|---|---|---|---|---|---|---|---|"]
rows = []
for s in sets:
    r2 = find(f"{A.root}/**/region2_summary_{s}_mv.json")
    m6 = find(f"{A.root}/**/m6_summary_{s}_mv.json")
    s2 = json.load(open(r2))["summary"].get("trellis", {}) if r2 else {}
    s6 = json.load(open(m6))["summary"].get("trellis", {}) if m6 else {}
    key = "prior_fill" if s in REMOVED else "evidence_kept"
    v2 = {c: cell(s2, f"{key}@0.02/{c}/norm") for c in "VMPNOC"}
    pd = {c: cell(s6, f"pdr_norm/{c}") for c in "VMNO"}
    n = (v2["V"] or v2["M"] or (0, 0, 0, 0))[3]
    lines.append(f"| {s} | {n} | {fmt(v2['V'])} | {fmt(v2['M'])} | {fmt(v2['P'])} | {fmt(v2['N'])} | {fmt(v2['O'])} | "
                 f"{fmt(v2['C'])} | {short(pd['V'])} / {short(pd['M'])} / {short(pd['N'])} / {short(pd['O'])} |")
    rows.append((s, v2))
lines += ["", "Paired differences (mean over sets with both cells). M - V: does a second evidence view help beyond one? "
          "N - V: does adding the far side pull the output back toward the prior? N - O: does the evidence view rescue "
          "a hidden-view case?", ""]
for a, b in (("M", "V"), ("N", "V"), ("N", "O"), ("M", "P")):
    d = [v[a][0] - v[b][0] for _, v in rows if v[a] and v[b]]
    if d:
        lines.append(f"- {a} - {b}: {np.mean(d):+.2f} (median {np.median(d):+.2f}, {sum(x > 0 for x in d)}/{len(d)} sets positive)")
os.makedirs(f"{A.root}/mv", exist_ok=True)
open(f"{A.root}/mv/mv.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
if rows:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(max(6, 0.5 * len(rows)), 4))
    x = np.arange(len(rows))
    labels = {"V": "V", "M": "M = V+P", "N": "N = V+O", "O": "O"}
    for j, (c, col) in enumerate((("V", "#2a6fdb"), ("M", "#1b3f7a"), ("N", "#7a4a1b"), ("O", "#d9822b"))):
        ys = [v[c][0] if v[c] else np.nan for _, v in rows]
        ax.bar(x + (j - 1.5) * 0.2, ys, 0.2, color=col, label=labels[c])
    ax.set_xticks(x)
    ax.set_xticklabels([s for s, _ in rows], rotation=60, ha="right", fontsize=7)
    ax.set_ylabel("region score v2 (1 = as shown)")
    ax.set_ylim(-0.1, 1.1)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{A.root}/mv/mv.png", dpi=150)
    print("wrote", f"{A.root}/mv/mv.png")
