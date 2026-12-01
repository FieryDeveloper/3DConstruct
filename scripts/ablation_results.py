"""Ablation tables from the overnight runs -> results/region2/ablations.md + ablations.json

  $CS_ENVS/cs-trellis/bin/python scripts/ablation_results.py

Score = calibrated v2 at 2 % (1 = followed the image, 0 = typical object), mean over objects (seeds averaged within
object), 95 % bootstrap CI over objects. Added parts: evidence_kept; removed / shortened parts: prior_fill, outputs
gated at align_resid <= 0.03. Visibility and input-detail sweeps are seed 0; guidance uses all seeds present (3 after job 5439910).
"""
import json
import os

import numpy as np

ADDED = {"fiveleg_b": "Chair, 5th leg", "table_5leg": "Table, 5th leg", "bottle_2neck": "Bottle, 2nd neck",
         "faucet_2spout": "Faucet, 2nd spout", "chair_fatleg": "Chair, thick leg", "mug_2handle": "Mug, 2nd handle"}
REMOVED = {"chair_3leg": "Chair, leg removed", "table_3leg": "Table, leg removed", "onearm": "Chair, arm removed",
           "onearm_b": "Chair, arm removed (B)", "shortleg": "Chair, leg shortened",
           "shortleg_b": "Chair, leg shortened (B)", "table_shortleg": "Table, leg shortened",
           "mug_nohandle": "Mug, handle removed"}
NAMES = {**ADDED, **REMOVED}
MODELS = ["triposr", "trellis", "hunyuan"]
LEVELS = [0, 15, 30, 45, 60, 75, 90, 100]
rng = np.random.default_rng(0)


def per_object(tag, s, model, cond, seed0=False, restrict=True, gate_all=False):
    p = f"data/outputs/region2sil_rows_{tag}.json"
    if not os.path.exists(p):
        return {}
    rows = json.load(open(p))
    rem = s in REMOVED
    key = "prior_fill@0.02" if rem else "evidence_kept@0.02"
    cal = {(r["id"], r["model"]): r for r in rows if r["model"].startswith("copy") and "error" not in r}
    ids = f"configs/ablation/{s}.txt"  # same objects as the ablation runs (shortleg: only the 10 % / 20 % ones)
    ids = set(open(ids).read().split()) if restrict and os.path.exists(ids) else None
    per = {}
    for r in rows:
        if ids is not None and r["id"] not in ids:
            continue
        if r["model"] != model or r["cond"] != cond or key not in r or "error" in r:
            continue
        if seed0 and r.get("seed", 0) != 0:
            continue
        if (rem or gate_all) and r.get("align_resid", 1) > 0.03:
            continue
        a, b = cal.get((r["id"], "copy_canon"), {}).get(key), cal.get((r["id"], "copy_cf"), {}).get(key)
        if a is None or b is None or abs(b - a) < 0.5:
            continue
        per.setdefault(r["id"], []).append((r[key] - a) / (b - a))
    return {k: float(np.mean(v)) for k, v in per.items()}


def stat(d):
    if len(d) < 3:
        return None
    x = np.array(list(d.values()))
    bs = [rng.choice(x, len(x)).mean() for _ in range(2000)]
    return {"mean": float(x.mean()), "lo": float(np.percentile(bs, 2.5)), "hi": float(np.percentile(bs, 97.5)), "n": len(x)}


def fmt(c):
    return "-" if c is None else f"{c['mean']:.2f} [{c['lo']:.2f}, {c['hi']:.2f}] n={c['n']}"


out = {"visibility": {}, "guidance": {}, "resolution": {}, "removal_control": {}}
md = ["# Ablations (30 Nov 2026)", "", "Made by `scripts/ablation_results.py`. Score = calibrated v2 at 2 %: 1 = followed the "
      "image, 0 = typical object. Mean over objects [95 % bootstrap CI], n = objects. Removed / shortened parts gated at "
      "3 % alignment error. All sweep cells are seed 0.", ""]

# 1. Visibility sweep
md += ["## 1. Score vs share of the edited part visible", "",
       "Same object, V camera pitch, yaw chosen so the edited part is L % visible (within 7 points).", ""]
for s in [*ADDED, *REMOVED]:
    if not os.path.exists(f"data/renders/{s}_vis_table.json"):
        continue
    out["visibility"][s] = {}
    md += [f"### {NAMES[s]} (`{s}`)", "", "| % visible | " + " | ".join(MODELS) + " |", "|---|---|---|---|"]
    for L in LEVELS:
        cells = {m: stat(per_object(f"{s}_vis{L:03d}", s, m, "V", seed0=True)) for m in MODELS}
        out["visibility"][s][L] = cells
        md.append(f"| {L} | " + " | ".join(fmt(cells[m]) for m in MODELS) + " |")
    md.append("")

# 2. Guidance
GS = [("cfg1", 1), (None, 5), ("cfg2p5", 2.5), ("cfg7p5", 7.5), ("cfg10", 10)]
md += ["## 2. Guidance strength (TRELLIS cfg_strength both stages, Hunyuan guidance_scale; default 5). All seeds present.", ""]
GSETS = ["fiveleg_b", "bottle_2neck", "faucet_2spout", "shortleg", "table_shortleg", "chair_fatleg", "table_5leg", "chair_3leg"]
for s in GSETS:
    out["guidance"][s] = {}
    md += [f"### {NAMES[s]} (`{s}`)", "", "| guidance | cond | trellis | hunyuan |", "|---|---|---|---|"]
    for suf, g in sorted(GS, key=lambda x: x[1]):
        tag = s if suf is None else f"{s}_{suf}"
        for c in "VP":
            cells = {m: stat(per_object(tag, s, m, c)) for m in ["trellis", "hunyuan"]}  # all seeds
            out["guidance"][s][f"{g}/{c}"] = cells
            md.append(f"| {g} | {c} | {fmt(cells['trellis'])} | {fmt(cells['hunyuan'])} |")
    md.append("")

# Paired check: guidance 1 vs 10 on the same objects (V)
md += ["Paired difference guidance 1 minus 10 (V, same objects, 95 % bootstrap CI):", ""]
for s in GSETS:
    for m in ["trellis", "hunyuan"]:
        a, b = per_object(f"{s}_cfg1", s, m, "V"), per_object(f"{s}_cfg10", s, m, "V")
        d = np.array([a[k] - b[k] for k in a if k in b])
        if len(d) < 3:
            continue
        bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
        out["guidance"].setdefault("paired_1_minus_10", {})[f"{s}/{m}"] = [float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), len(d)]
        md.append(f"- {NAMES[s]}, {m}: {d.mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}] n={len(d)}")
md.append("")

# 3. Input resolution
md += ["## 3. Input detail (V image downsampled to N px and back up; full = 512 px render)", "",
       "All outputs here (added parts too) gated at 3 % alignment error, because blurred input often gives a broken shape "
       "(TRELLIS: nearly all outputs fail at 128 and 64 px). n = objects left; read only cells with n >= 10.", "",
       "| Set | px | " + " | ".join(MODELS) + " |", "|---|---|---|---|---|"]
for s in ["fiveleg_b", "bottle_2neck", "shortleg", "faucet_2spout", "table_5leg", "chair_3leg"]:
    out["resolution"][s] = {}
    for suf, px in [(None, "full"), ("res128", "128"), ("res64", "64")]:
        tag = s if suf is None else f"{s}_{suf}"
        cells = {m: stat(per_object(tag, s, m, "V", seed0=True, gate_all=True)) for m in MODELS}
        out["resolution"][s][px] = cells
        md.append(f"| {NAMES[s]} | {px} | " + " | ".join(fmt(cells[m]) for m in MODELS) + " |")
md.append("")

# 4. Removal control
md += ["## 4. Removal control: is the hidden removed part filled in because of the prior?", "",
       "O = edited object, removed part hidden. C_O = typical object from the same O camera (expected 0). "
       "If O is about as low as C_O, the model rebuilds the hidden part just as it shows the typical one. All seeds.", "",
       "| Set | model | O | C_O | V |", "|---|---|---|---|---|"]
for s in REMOVED:
    if not os.path.exists(f"data/outputs/region2sil_rows_{s}_co.json"):
        continue
    out["removal_control"][s] = {}
    for m in MODELS:
        cells = {"O": stat(per_object(s, s, m, "O", restrict=False)), "C_O": stat(per_object(f"{s}_co", s, m, "C", restrict=False)),
                 "V": stat(per_object(s, s, m, "V", restrict=False))}
        out["removal_control"][s][m] = cells
        md.append(f"| {NAMES[s]} | {m} | {fmt(cells['O'])} | {fmt(cells['C_O'])} | {fmt(cells['V'])} |")
md.append("")

json.dump(out, open("results/region2/ablations.json", "w"), indent=1)
open("results/region2/ablations.md", "w").write("\n".join(md))
print("\n".join(md))
