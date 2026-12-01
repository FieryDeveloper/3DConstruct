"""Prior strength vs prior dominance: is the prior imposed more often for categories the models have seen more?

Category frequency proxy: Objaverse-LVIS object counts (allenai/objaverse lvis-annotations.json.gz, 46k labelled objects),
summing the LVIS classes that name the category. Prior dominance per set and model: 1 - headline v2 score
(results/region2/region2_summary_<tag>.json, 2 % threshold, calibrated; evidence_kept for added/changed parts,
prior_fill for removed/shortened parts, as in region2_headline.py; ungated).
  python scripts/prior_strength.py <lvis-annotations.json.gz>   ->  results/region2/prior_strength.md + .png
"""
import gzip
import json
import sys

import numpy as np
from scipy.stats import spearmanr

LVIS = {"chair": ["chair", "armchair", "deck_chair", "folding_chair", "highchair", "rocking_chair"],
        "table": ["table", "coffee_table", "dining_table", "kitchen_table"],
        "mug": ["mug"], "lamp": ["lamp", "table_lamp"], "faucet": ["faucet", "water_faucet"],
        "bottle": ["bottle", "beer_bottle", "water_bottle", "wine_bottle", "thermos_bottle"],
        "scissors": ["scissors"], "eyeglasses": ["spectacles", "sunglasses"]}
SETS = {  # tag: (category, headline key)
    "fiveleg_b": ("chair", "evidence_kept"), "chair_fatleg": ("chair", "evidence_kept"), "chair_backtilt": ("chair", "evidence_kept"),
    "chair_tallback": ("chair", "evidence_kept"), "chair_3leg": ("chair", "prior_fill"), "shortleg_b": ("chair", "prior_fill"),
    "onearm_b": ("chair", "prior_fill"),
    "table_5leg": ("table", "evidence_kept"), "table_3leg": ("table", "prior_fill"), "table_shortleg": ("table", "prior_fill"),
    "mug_2handle": ("mug", "evidence_kept"), "mug_nohandle": ("mug", "prior_fill"),
    "lamp_2shade": ("lamp", "evidence_kept"), "lamp_flipshade": ("lamp", "evidence_kept"),
    "faucet_2spout": ("faucet", "evidence_kept"), "faucet_spoutup": ("faucet", "evidence_kept"),
    "bottle_2neck": ("bottle", "evidence_kept"), "bottle_neckoff": ("bottle", "evidence_kept"),
    "scissors_3blade": ("scissors", "evidence_kept"), "scissors_longblade": ("scissors", "evidence_kept"),
    "eyeglasses_3lens": ("eyeglasses", "evidence_kept"), "eyeglasses_1lens": ("eyeglasses", "prior_fill")}
MODELS = ["triposr", "trellis", "hunyuan"]

ann = json.load(gzip.open(sys.argv[1]))
freq = {c: sum(len(ann.get(k, [])) for k in ks) for c, ks in LVIS.items()}
rows = []
for tag, (cat, key) in SETS.items():
    s = json.load(open(f"results/region2/region2_summary_{tag}.json"))["summary"]
    r = {"tag": tag, "cat": cat, "freq": freq[cat]}
    for m in MODELS:
        for c in "VO":
            v = s[m].get(f"{key}@0.02/{c}/norm")
            r[f"{m}/{c}"] = 1 - v["mean"] if v and v["n_obj"] >= 5 else np.nan
    rows.append(r)

lines = ["# Prior strength vs prior dominance", "",
         "Category frequency = Objaverse-LVIS objects whose LVIS class names the category (proxy for how often the "
         "models saw the category in training; Objaverse is the main training source of TRELLIS and, with other data, "
         "Hunyuan3D). Prior dominance = 1 - calibrated region score v2 (0 = followed the image, 1 = built the typical object), "
         "at the visible camera V (does the prior override visible evidence?) and the hidden camera O. "
         "Mean over sets of the same category. Eight categories only: read as a trend, not a test.", "",
         "| Category | LVIS objects | sets | " + " | ".join(f"{m} V / O" for m in MODELS) + " |", "|---|---|---|" + "---|" * len(MODELS)]
cats = sorted(freq, key=freq.get)
agg = {}
for c in cats:
    rs = [r for r in rows if r["cat"] == c]
    agg[c] = {k: np.nanmean([r[k] for r in rs]) for k in rows[0] if "/" in k}
    lines.append(f"| {c} | {freq[c]} | {len(rs)} | " + " | ".join(f"{agg[c][m + '/V']:.2f} / {agg[c][m + '/O']:.2f}" for m in MODELS) + " |")
lines += ["", "Spearman rank correlation between log frequency and prior dominance across the 8 categories:", ""]
x = np.log([freq[c] for c in cats])
for m in MODELS:
    for cond in "VO":
        y = np.array([agg[c][f"{m}/{cond}"] for c in cats])
        ok = ~np.isnan(y)
        rho, p = spearmanr(x[ok], y[ok])
        lines.append(f"- {m} at {cond}: rho = {rho:+.2f} (p = {p:.2f}, n = {ok.sum()})")
lines += ["", "**Reading (1 Dec 2026).** The trend at V runs *against* the naive hypothesis: the rarer the category "
         "(scissors, faucets, mugs), the more often the typical object is built even when the edit is in plain view, and the "
         "most common categories (chairs, tables, bottles) follow the image best. The likely reason is reconstruction quality, "
         "not prior strength: rare categories are reconstructed worse overall (thin blades, spouts and handles are missed for "
         "any reason), and a missing part scores as 'typical object built'. At O, where the question is whether the prior fills "
         "in the hidden part, there is no trend (5 categories with O cells). Conclusion: prior dominance is not explained by "
         "training-set frequency at this granularity; it is a property of the edit (hidden vs visible, subtle vs blatant) "
         "and of the model, not of the category. A fair test needs a per-set fidelity control (score on the unedited region)."]
lines += ["", "Per set (prior dominance V / O):", "", "| Set | Category | " + " | ".join(MODELS) + " |", "|---|---|" + "---|" * 3]
for r in sorted(rows, key=lambda r: r["freq"]):
    lines.append(f"| {r['tag']} | {r['cat']} ({r['freq']}) | " + " | ".join(
        f"{r[m + '/V']:.2f} / " + ("-" if np.isnan(r[m + '/O']) else f"{r[m + '/O']:.2f}") for m in MODELS) + " |")
open("results/region2/prior_strength.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, cond in zip(axes, "VO"):
    for m, col in zip(MODELS, ["#9a9a9a", "#2a6fdb", "#d9822b"]):
        ys = [agg[c][f"{m}/{cond}"] for c in cats]
        ax.plot([freq[c] for c in cats], ys, "o-", color=col, label=m)
    for c in cats:
        ax.annotate(c, (freq[c], agg[c][f"hunyuan/{cond}"]), fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.set_xscale("log"); ax.set_xlabel("Objaverse-LVIS objects in category (log)")
    ax.set_title(f"prior dominance at {cond} (1 = typical object built)", fontsize=9)
axes[0].set_ylabel("1 - region score v2"); axes[0].legend(fontsize=8)
fig.tight_layout(); fig.savefig("results/region2/prior_strength.png", dpi=150)
