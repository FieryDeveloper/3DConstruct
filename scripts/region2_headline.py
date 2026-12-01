"""Headline table for the calibrated region score (v2) with Metric B beside it -> results/region2/headline.md

Reads data/outputs/region2sil_rows_<tag>.json (job 5416299). One region per set: the added part (evidence_kept)
or the removed / shortened part (prior_fill). Per object: calibrated with its perfect copies (copy gap >= 0.5),
seeds averaged; mean and 95% bootstrap CI over objects. Removal rows keep only outputs whose alignment error
is <= 3% of object size (results/region2/probe_table.md: the removal score alone accepts junk).
Cells with < 5 objects are left out.
"""
import json

import numpy as np

T = 0.02
GATE = 0.03
MODELS = [("triposr", "TripoSR"), ("trellis", "TRELLIS"), ("hunyuan", "Hunyuan3D-2mini")]
ADDED = [("pilot", "Chair, 5th leg (procedural)"), ("partnet", "Chair, 5th leg (PartNet)"),
         ("fiveleg_b", "Chair, 5th leg (PartNet, batch B)"), ("table_5leg", "Table, 5th leg"),
         ("bottle_2neck", "Bottle, 2nd neck"), ("bottle_neckoff", "Bottle, neck off-centre"),
         ("lamp_2shade", "Lamp, 2nd shade"), ("lamp_flipshade", "Lamp, shade flipped"),
         ("faucet_2spout", "Faucet, 2nd spout"), ("faucet_spoutup", "Faucet, spout turned up"),
         ("eyeglasses_3lens", "Glasses, 3rd lens"), ("chair_fatleg", "Chair, one leg thick"),
         ("chair_backtilt", "Chair, back tilted"), ("chair_tallback", "Chair, tall back"),
         ("scissors_3blade", "Scissors, 3rd blade*"), ("scissors_longblade", "Scissors, long blade*"),
         ("mug_2handle", "Mug, 2nd handle (V view broken: read P)")]
REMOVED = [("chair_3leg", "Chair, leg removed"), ("table_3leg", "Table, leg removed"),
           ("onearm", "Armchair, arm removed"), ("onearm_b", "Armchair, arm removed (batch B)"),
           ("eyeglasses_1lens", "Glasses, lens removed"), ("mug_nohandle", "Mug, handle removed"),
           ("shortleg", "Chair, leg shortened"), ("shortleg_b", "Chair, leg shortened (batch B)"),
           ("table_shortleg", "Table, leg shortened")]


def boot(x):
    x = np.asarray(x, float)
    if len(x) < 5:
        return None
    m = x[np.random.default_rng(0).integers(0, len(x), (2000, len(x)))].mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5), len(x)


def cells(tag, key, gate):
    rows = json.load(open(f"data/outputs/region2sil_rows_{tag}.json"))
    cal = {(r["id"], r["model"]): r for r in rows if r["model"].startswith("copy") and "error" not in r}
    out = {}
    for k in (key, "silhouette@2d"):
        for m, _ in MODELS:
            for c in "VPOC":
                per = {}
                for r in rows:
                    if r["model"] != m or r["cond"] != c or k not in r or "error" in r:
                        continue
                    if gate and r.get("align_resid", 1) > GATE:
                        continue
                    a, b = cal.get((r["id"], "copy_canon"), {}).get(k), cal.get((r["id"], "copy_cf"), {}).get(k)
                    if a is None or b is None or abs(b - a) < 0.5:
                        continue
                    per.setdefault(r["id"], []).append((r[k] - a) / (b - a))
                out[(k, m, c)] = boot([np.mean(v) for v in per.values()])
    return out


def fmt(x, ci=True):
    if x is None:
        return "-"
    return f"{x[0]:.2f} [{x[1]:.2f}, {x[2]:.2f}]" if ci else f"{x[0]:.2f}"


lines = ["# Headline: calibrated region score (v2), 29 Nov 2026", "",
         "Made by `scripts/region2_headline.py` from `data/outputs/region2sil_rows_<tag>.json` (job 5416299). "
         "Scale: **1 = the output built what the image shows, 0 = it built the typical version**, calibrated per object "
         "with perfect copies of both versions (objects whose copies differ by < 0.5 are dropped). 2% distance threshold. "
         "Mean over objects (seeds averaged) with 95% bootstrap CI. n = objects in the V cell. "
         "B = Metric B (2D silhouettes from 8 directions) at V, a cross-check (r = 0.95 with v2 over 204 cells). "
         "Removed-part rows keep only outputs aligned to within 3% of object size (the removal score alone accepts junk; "
         "`results/region2/probe_table.md`). * = thin parts near the threshold, rough.", ""]
for title, sets, key, gate in (("Part added or changed: how much of it the model built", ADDED, "evidence_kept@0.02", False),
                               ("Part removed or shortened: how far the model left it out (1 = left out, as in the image)",
                                REMOVED, "prior_fill@0.02", True)):
    lines += [f"## {title}", "", "| Set | Model | n | V | P | O | C | B at V |", "|---|---|---|---|---|---|---|---|"]
    for tag, name in sets:
        c = cells(tag, key, gate)
        for m, mn in MODELS:
            v = c[(key, m, "V")]
            lines.append(f"| {name} | {mn} | {v[3] if v else '-'} | {fmt(v)} | {fmt(c[(key, m, 'P')], False)} | "
                         f"{fmt(c[(key, m, 'O')], False)} | {fmt(c[(key, m, 'C')], False)} | {fmt(c[('silhouette@2d', m, 'V')], False)} |")
    lines.append("")
open("results/region2/headline.md", "w").write("\n".join(lines))
print("\n".join(lines))
