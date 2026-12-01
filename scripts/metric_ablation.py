"""Ablation of the scoring choices on existing outputs -> results/region2/metric_ablation.md

For a few sets, Hunyuan3D-2mini and TRELLIS, V / O / C under: the final score and variants that each drop one choice.
All on the "1 = followed the image" direction (removal scores and PDR flipped where needed). Objects = all in the set.
"""
import json
import os

import numpy as np

SETS = [("fiveleg_b", "Chair, 5th leg", "evidence_kept"), ("table_5leg", "Table, 5th leg", "evidence_kept"),
        ("bottle_2neck", "Bottle, 2nd neck", "evidence_kept"), ("faucet_2spout", "Faucet, 2nd spout", "evidence_kept"),
        ("chair_3leg", "Chair, leg removed", "prior_fill"), ("table_3leg", "Table, leg removed", "prior_fill"),
        ("shortleg", "Chair, leg shortened", "prior_fill")]
MODELS = [("hunyuan", "Hunyuan"), ("trellis", "TRELLIS")]


def from_rows(rows, key, cond, model, calibrate=True, gate=None, flip=False):
    cal = {(r["id"], r["model"]): r for r in rows if r["model"].startswith("copy") and "error" not in r}
    per = {}
    for r in rows:
        if r["model"] != model or r["cond"] != cond or key not in r or "error" in r:
            continue
        if gate and r.get("align_resid", 1) > gate:
            continue
        v = r[key]
        if calibrate:
            a, b = cal.get((r["id"], "copy_canon"), {}).get(key), cal.get((r["id"], "copy_cf"), {}).get(key)
            if a is None or b is None or abs(b - a) < 0.5:
                continue
            v = (v - a) / (b - a)
        elif flip:
            v = 1 - v
        per.setdefault(r["id"], []).append(v)
    return np.mean([np.mean(x) for x in per.values()]) if len(per) >= 5 else None


lines = ["# Scoring ablation: what each design choice does (29 Nov 2026)", "",
         "Made by `scripts/metric_ablation.py` on existing outputs. Every cell: V / O / C, mean over objects, "
         "on the \"1 = followed the image\" direction. A good score puts V high, C near 0, and gives perfect copies 1 / 0. "
         "Rows: **final** = v2 calibrated, 2 % threshold, removal outputs gated at 3 % alignment error; each other row drops one choice.", ""]
for tag, name, base in SETS:
    rows = json.load(open(f"data/outputs/region2sil_rows_{tag}.json"))
    v1 = json.load(open(f"data/outputs/region_rows_{tag}.json")) if os.path.exists(f"data/outputs/region_rows_{tag}.json") else []
    old = json.load(open(f"results/{tag}/m6_summary_{tag}.json"))["summary"] if os.path.exists(f"results/{tag}/m6_summary_{tag}.json") else {}
    rem = base == "prior_fill"
    k = f"{base}@0.02"
    lines += [f"## {name} (`{tag}`, {'removed / shortened part' if rem else 'added part'})", "",
              "| Variant | " + " | ".join(n for _, n in MODELS) + " |", "|---|" + "---|" * len(MODELS)]

    def cell(f):
        out = []
        for m, _ in MODELS:
            v = [f(m, c) for c in "VOC"]
            out.append(" / ".join("-" if x is None else f"{x:.2f}" for x in v))
        return " | ".join(out)
    gate = 0.03 if rem else None
    variants = [("**final**", lambda m, c: from_rows(rows, k, c, m, gate=gate))]
    if rem:
        variants.append(("no alignment gate", lambda m, c: from_rows(rows, k, c, m)))
    variants += [("no per-object calibration (raw coverage)", lambda m, c: from_rows(rows, k, c, m, calibrate=False, gate=gate, flip=rem)),
                 ("threshold 1 %", lambda m, c: from_rows(rows, f"{base}@0.01", c, m, gate=gate)),
                 ("threshold 3 %", lambda m, c: from_rows(rows, f"{base}@0.03", c, m, gate=gate)),
                 ("2D silhouettes instead of 3D (Metric B)", lambda m, c: from_rows(rows, "silhouette@2d", c, m))]
    if v1:
        variants.append(("v1 alignment (shared geometry only), raw", lambda m, c: from_rows(v1, k, c, m, calibrate=False, flip=rem)))
    if old:
        okey = "evidence_recall@0.02" if not rem else "prior_fill@0.02"
        variants.append(("old region metric (separate alignment per reference), raw",
                         lambda m, c: (lambda x: None if x is None else (1 - x["mean"] if rem else x["mean"]))(old.get(m, {}).get(f"{okey}/{c}"))))
        variants.append(("old whole-object PDR, normalized (1 - PDRn)",
                         lambda m, c: (lambda x: None if x is None else 1 - x["mean"])(old.get(m, {}).get(f"pdr_norm/{c}"))))
    for label, f in variants:
        lines.append(f"| {label} | {cell(f)} |")
    lines.append("")
open("results/region2/metric_ablation.md", "w").write("\n".join(lines))
print("\n".join(lines))
