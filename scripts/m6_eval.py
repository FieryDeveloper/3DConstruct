"""M6 evaluation: PDR + violation recall for every pilot output, per-model summaries, Delta_EU, plot."""
import glob
import json
import os
import re
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.metrics.pdr import pdr_from_paths  # noqa: E402

BUILT = "data/built/pilot_chair_5leg"
MODELS = ["triposr", "trellis", "hunyuan"]
CONDS = ["V", "P", "O", "C"]
PAT = re.compile(r"data/outputs/(\w+)_pilot/s(\d+)/(pchair_\d+)_([VPOC])\.glb$")


def job(path):
    model, seed, oid, cond = PAT.search(path).groups()
    try:
        m = pdr_from_paths(path, os.path.join(BUILT, oid))
    except Exception as e:  # keep going; report failures
        return {"model": model, "seed": int(seed), "id": oid, "cond": cond, "error": repr(e)}
    return {"model": model, "seed": int(seed), "id": oid, "cond": cond, **m}


def boot_ci(x, n=2000, seed=0):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return float(x.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


if __name__ == "__main__":
    paths = sorted(p for p in glob.glob("data/outputs/*_pilot/s*/*.glb") if PAT.search(p))
    print(f"evaluating {len(paths)} outputs", flush=True)
    with Pool(16) as pool:
        rows = []
        for i, r in enumerate(pool.imap_unordered(job, paths, chunksize=2)):
            rows.append(r)
            if i % 25 == 0:
                print(f"  {i}/{len(paths)}", flush=True)
    errors = [r for r in rows if "error" in r]
    rows = [r for r in rows if "error" not in r]
    json.dump(rows, open("data/outputs/m6_rows.json", "w"), indent=1)

    summary = {}
    for model in MODELS:
        mr = [r for r in rows if r["model"] == model]
        if not mr:
            continue
        summary[model] = {"n_outputs": len(mr), "seeds": sorted({r["seed"] for r in mr})}
        per_obj = {}  # (id, cond) -> seed-mean
        for key in ("pdr", "viol_recall@0.02", "viol_recall@0.05"):
            for cond in CONDS:
                ids = sorted({r["id"] for r in mr if r["cond"] == cond})
                vals = [np.mean([r[key] for r in mr if r["id"] == i and r["cond"] == cond]) for i in ids]
                per_obj[(key, cond)] = dict(zip(ids, vals))
                if vals:
                    mean, lo, hi = boot_ci(vals)
                    summary[model][f"{key}/{cond}"] = {"mean": mean, "ci95": [lo, hi], "n_obj": len(vals)}
        # Delta_EU = PDR(O) - PDR(V), paired over objects that have both
        v, o = per_obj[("pdr", "V")], per_obj[("pdr", "O")]
        common = sorted(set(v) & set(o))
        if common:
            mean, lo, hi = boot_ci([o[i] - v[i] for i in common])
            summary[model]["delta_EU"] = {"mean": mean, "ci95": [lo, hi], "n_obj": len(common)}
            rv, ro = per_obj[("viol_recall@0.02", "V")], per_obj[("viol_recall@0.02", "O")]
            mean, lo, hi = boot_ci([rv[i] - ro[i] for i in common])
            summary[model]["recall_gap_V_minus_O@0.02"] = {"mean": mean, "ci95": [lo, hi]}
    json.dump({"summary": summary, "n_errors": len(errors), "errors": errors[:20]},
              open("data/outputs/m6_summary.json", "w"), indent=1)

    print("\n=== M6 RESULTS (pilot: procedural 5-leg chairs) ===")
    print(f"{'model':9s} {'cond':4s} {'PDR mean [95% CI]':28s} {'viol recall@0.02':26s} n_obj")
    for model, s in summary.items():
        for cond in CONDS:
            k = f"pdr/{cond}"
            if k in s:
                p, r = s[k], s[f"viol_recall@0.02/{cond}"]
                print(f"{model:9s} {cond:4s} {p['mean']:.3f} [{p['ci95'][0]:.3f}, {p['ci95'][1]:.3f}]       "
                      f"{r['mean']:.3f} [{r['ci95'][0]:.3f}, {r['ci95'][1]:.3f}]   {p['n_obj']}")
        if "delta_EU" in s:
            d = s["delta_EU"]
            g = s["recall_gap_V_minus_O@0.02"]
            print(f"{model:9s} Delta_EU = PDR(O)-PDR(V) = {d['mean']:+.3f} [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}]  "
                  f"recall gap V-O = {g['mean']:+.3f} [{g['ci95'][0]:+.3f}, {g['ci95'][1]:+.3f}]")
    print(f"errors: {len(errors)}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    width = 0.2
    names = {"V": "V (visible)", "P": "P (partial)", "O": "O (occluded)", "C": "C (canon shown)"}
    colors = {"V": "#2a6fdb", "P": "#8fb3ec", "O": "#d9822b", "C": "#9a9a9a"}
    for ax, key, title in [(axes[0], "pdr", "Prior Dominance Ratio (higher = closer to prior)"),
                           (axes[1], "viol_recall@0.02", "5th-leg recall @ 0.02 (higher = evidence used)")]:
        ms = list(summary)
        for j, cond in enumerate(CONDS):
            xs, ys, err = [], [], [[], []]
            for i, model in enumerate(ms):
                k = f"{key}/{cond}"
                if k in summary[model]:
                    s = summary[model][k]
                    xs.append(i + (j - 1.5) * width)
                    ys.append(s["mean"])
                    err[0].append(s["mean"] - s["ci95"][0])
                    err[1].append(s["ci95"][1] - s["mean"])
            ax.bar(xs, ys, width, yerr=err, capsize=3, color=colors[cond], label=names[cond])
        ax.set_xticks(range(len(ms)))
        ax.set_xticklabels(ms)
        ax.set_title(title, fontsize=10)
        if key == "pdr":
            ax.axhline(0.5, color="k", lw=0.8, ls="--")
    axes[0].legend(fontsize=8)
    fig.suptitle("M6 pilot: procedural five-legged chairs (95% bootstrap CI over objects)", fontsize=10)
    fig.tight_layout()
    os.makedirs("docs", exist_ok=True)
    fig.savefig("docs/m6_pdr.png", dpi=150)
    print("wrote docs/m6_pdr.png")
