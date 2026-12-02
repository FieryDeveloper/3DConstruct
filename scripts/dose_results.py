"""Dose-response curves across sibling sets (same objects, increasing edit magnitude) -> results/dose/dose.md + dose.png

  python scripts/dose_results.py
Reads results/region2/region2_summary_<tag>.json (v2 region score, calibrated, 2 %; built by score_region.py) and
results/<tag>/m6_summary_<tag>.json (normalized PDR) for every tag of each family that exists.
"""
import json
import os

import numpy as np

FAMILIES = {  # family: (x label, headline v2 key, [(tag, magnitude)])
    "chair_fatleg": ("leg thickness (x)", "evidence_kept", [("chair_fatleg_m13", 1.3), ("chair_fatleg_m16", 1.6), ("chair_fatleg_m20", 2.0), ("chair_fatleg", 2.6)]),
    "chair_tallback": ("back height (x)", "evidence_kept", [("chair_tallback_m115", 1.15), ("chair_tallback_m130", 1.3), ("chair_tallback", 1.6)]),
    "chair_backtilt": ("back tilt (deg)", "evidence_kept", [("chair_backtilt_m10", 10), ("chair_backtilt_m20", 20), ("chair_backtilt", 30)]),
    "bottle_neckoff": ("neck offset (x neck width)", "evidence_kept", [("bottle_neckoff_m02", 0.2), ("bottle_neckoff_m05", 0.5), ("bottle_neckoff", 0.8)]),
}
MODELS = ["triposr", "trellis", "hunyuan"]
COLORS = {"triposr": "#9a9a9a", "trellis": "#2a6fdb", "hunyuan": "#d9822b"}


def cell(d, k):
    v = d.get(k)
    return (v["mean"], v["ci95"][0], v["ci95"][1], v["n_obj"]) if v and v.get("n_obj", 0) >= 5 else None


rows, curves = [], {}
for fam, (xl, key, tags) in FAMILIES.items():
    for tag, mag in tags:
        r2 = f"results/region2/region2_summary_{tag}.json"
        m6 = f"results/{tag}/m6_summary_{tag}.json"
        if not os.path.exists(r2) and not os.path.exists(m6):
            continue
        s2 = json.load(open(r2))["summary"] if os.path.exists(r2) else {}
        s6 = json.load(open(m6))["summary"] if os.path.exists(m6) else {}
        for m in MODELS:
            for c in "VPOC":
                v2 = cell(s2.get(m, {}), f"{key}@0.02/{c}/norm")
                pd = cell(s6.get(m, {}), f"pdr_norm/{c}")
                rows.append({"family": fam, "tag": tag, "mag": mag, "model": m, "cond": c, "v2": v2, "pdrn": pd})
                if v2:
                    curves.setdefault((fam, m, c), []).append((mag, *v2))

lines = ["# Dose-response across edit magnitude", "",
         "Same objects at increasing magnitudes (new `_m<NN>` sets built with `build_family --only`). v2 = calibrated region "
         "score (1 = built the edited part as shown, 0 = typical part), 2 % threshold, seeds averaged, mean [95 % CI] over objects. "
         "PDRn = normalized whole-object PDR (0 = copy of the image, 1 = typical). Cells with < 5 objects left out.", ""]
for fam, (xl, key, tags) in FAMILIES.items():
    fr = [r for r in rows if r["family"] == fam]
    if not fr:
        continue
    lines += [f"## {fam} ({xl})", "", "| magnitude | n | model | v2 V | v2 P | v2 O | v2 C | PDRn V | PDRn O |", "|---|---|---|---|---|---|---|---|---|"]
    for tag, mag in tags:
        for m in MODELS:
            cells = {r["cond"]: r for r in fr if r["tag"] == tag and r["model"] == m}
            if not cells:
                continue
            f2 = lambda c: f"{cells[c]['v2'][0]:.2f} [{cells[c]['v2'][1]:.2f}, {cells[c]['v2'][2]:.2f}]" if cells[c]["v2"] else "-"
            fp = lambda c: f"{cells[c]['pdrn'][0]:.2f}" if cells[c]["pdrn"] else "-"
            n = cells["V"]["v2"][3] if cells["V"]["v2"] else (cells["V"]["pdrn"][3] if cells["V"]["pdrn"] else 0)
            lines.append(f"| {mag} | {n} | {m} | {f2('V')} | {f2('P')} | {f2('O')} | {f2('C')} | {fp('V')} | {fp('O')} |")
    lines.append("")
os.makedirs("results/dose", exist_ok=True)
open("results/dose/dose.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

if curves:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fams = [f for f in FAMILIES if any(k[0] == f for k in curves)]
    fig, axes = plt.subplots(1, len(fams), figsize=(4.5 * len(fams), 3.8), squeeze=False)
    for ax, fam in zip(axes[0], fams):
        for m in MODELS:
            for c, ls in (("V", "-"), ("O", "--")):
                pts = sorted(curves.get((fam, m, c), []))
                if not pts:  # a single magnitude is still shown as a point
                    continue
                x, y, lo, hi, _ = zip(*pts)
                ax.errorbar(x, y, yerr=[np.subtract(y, lo), np.subtract(hi, y)], ls=ls, marker="o", capsize=2, color=COLORS[m], label=f"{m} {c}")
        ax.set_xlabel(FAMILIES[fam][0]); ax.set_ylim(-0.1, 1.1); ax.axhline(0.5, color="k", lw=0.6, ls=":")
        ax.set_title(fam, fontsize=9)
    axes[0][0].set_ylabel("region score v2 (1 = as shown)"); axes[0][0].legend(fontsize=7)
    fig.tight_layout(); fig.savefig("results/dose/dose.png", dpi=150)
    print("wrote results/dose/dose.png")
