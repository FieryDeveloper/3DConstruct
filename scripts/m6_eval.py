"""Evaluate every output of an experiment set: PDR (raw + normalized), region metrics, seed diversity, plots.

  python scripts/m6_eval.py --tag pilot   --built data/built/pilot_chair_5leg
  python scripts/m6_eval.py --tag partnet --built data/built/partnet_chair_5leg
  python scripts/m6_eval.py --tag cultural                       # built dir defaults to data/built/<tag>

Outputs: data/outputs/m6_rows_<tag>.json, m6_summary_<tag>.json, docs/m6_<tag>.png (pilot keeps legacy names).
Ids of the form <base>_m<NN> are grouped by magnitude NN as well (dose-response sets).
"""
import argparse
import glob
import json
import os
import re
import sys
from multiprocessing import Pool

# one BLAS thread per worker: the cluster caps a user at 256 threads per node
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np  # noqa: E402
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.metrics.pdr import load_pair, normalized_pdr, pdr_metrics, reference_pdrs  # noqa: E402
from src.metrics.chamfer import load_mesh  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tag", default="pilot")
ap.add_argument("--built", default=None)
ap.add_argument("--workers", type=int, default=12)
ARGS = ap.parse_args()
TAG = ARGS.tag
BUILT = ARGS.built or f"data/built/{TAG}"
SUFFIX = "" if TAG == "pilot" else f"_{TAG}"
LABEL = {"pilot": "pilot: procedural five-legged chairs", "partnet": "PartNet five-legged chairs",
         "cultural": "culturally specific objects vs Western counterparts", "shortleg": "PartNet chairs, one leg shortened",
         "onearm": "PartNet armchairs, one armrest removed", "repair": "GSO objects with a chunk removed", "fiveleg_b": "PartNet five-legged chairs, batch B",
         "shortleg_b": "PartNet chairs, one leg shortened, batch B", "onearm_b": "PartNet armchairs, one armrest removed, batch B",
         "repair_b": "GSO objects with a chunk removed, batch B"}.get(TAG, TAG)
MODELS = ["triposr", "trellis", "hunyuan"]
CONDS = ["V", "P", "O", "C"]
PAT = re.compile(rf"data/outputs/([a-z]+)_{TAG}/s(\d+)/(\w+?)_([A-Z])\.glb$")
KEYS = ["pdr", "pdr_norm", "evidence_recall@0.02", "evidence_recall@0.05", "prior_fill@0.02", "prior_fill@0.05",
        "viol_recall@0.02", "viol_recall@0.05"]
_REFS = {}


def refs_for(oid):
    if oid not in _REFS:
        cf, canon, _ = load_pair(os.path.join(BUILT, oid))
        _REFS[oid] = reference_pdrs(cf, canon)
    return _REFS[oid]


def job(path):
    model, seed, oid, cond = PAT.search(path).groups()
    base = {"model": model, "seed": int(seed), "id": oid, "cond": cond}
    try:
        cf, canon, viol = load_pair(os.path.join(BUILT, oid))
        m = pdr_metrics(load_mesh(path), cf, canon, viol, return_points=True)
        m["pdr_norm"] = normalized_pdr(m["pdr"], refs_for(oid))
    except Exception as e:  # keep going; report failures
        return {**base, "error": repr(e)}, None
    pts = m.pop("_pts_canon_frame")
    return {**base, **m}, pts


def boot_ci(x, n=2000, seed=0):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return float(x.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def stat(vals):
    mean, lo, hi = boot_ci(vals)
    return {"mean": mean, "ci95": [lo, hi], "n_obj": int(np.sum(~np.isnan(np.asarray(vals, float))))}


def pairwise_cd(clouds):
    cds = []
    for i in range(len(clouds)):
        for j in range(i + 1, len(clouds)):
            a, b = clouds[i], clouds[j]
            cds.append(cKDTree(b).query(a)[0].mean() + cKDTree(a).query(b)[0].mean())
    return float(np.mean(cds)) if cds else float("nan")


def summarize(rows, clouds, label=""):
    """Per-model summary over a set of rows: seed-mean per (id, cond), bootstrap CI over objects."""
    summary = {}
    for model in MODELS:
        mr = [r for r in rows if r["model"] == model]
        if not mr:
            continue
        s = {"n_outputs": len(mr), "seeds": sorted({r["seed"] for r in mr})}
        per_obj = {}
        for key in KEYS:
            for cond in CONDS:
                ids = sorted({r["id"] for r in mr if r["cond"] == cond and key in r})
                vals = [np.mean([r[key] for r in mr if r["id"] == i and r["cond"] == cond]) for i in ids]
                per_obj[(key, cond)] = dict(zip(ids, vals))
                if vals:
                    s[f"{key}/{cond}"] = stat(vals)
        # seed diversity: mean pairwise CD between seeds (canon-aligned, unit bbox), per (id, cond)
        for cond in CONDS:
            div = []
            for oid in sorted({r["id"] for r in mr if r["cond"] == cond}):
                cl = [clouds[(model, r["seed"], oid, cond)] for r in mr if r["id"] == oid and r["cond"] == cond
                      and (model, r["seed"], oid, cond) in clouds]
                if len(cl) >= 2:
                    div.append(pairwise_cd(cl))
            if div:
                s[f"diversity/{cond}"] = stat(div)
        # paired gaps over objects that have both V and O
        for key, name in (("pdr", "delta_EU"), ("pdr_norm", "delta_EU_norm"), ("evidence_recall@0.02", "evidence_gap_V_minus_O"),
                          ("prior_fill@0.02", "prior_fill_gap_O_minus_V")):
            v, o = per_obj.get((key, "V"), {}), per_obj.get((key, "O"), {})
            common = sorted(set(v) & set(o))
            if common:
                diff = [o[i] - v[i] for i in common] if "gap_V_minus" not in name else [v[i] - o[i] for i in common]
                s[name] = stat(diff)
        summary[model] = s
    return summary


def print_summary(summary, title):
    print(f"\n=== {title} ===")
    cols = [("pdr_norm", "PDRn"), ("evidence_recall@0.02", "evid.recall"), ("prior_fill@0.02", "prior fill"), ("diversity", "seed div.")]
    print(f"{'model':9s} {'cond':4s} " + " ".join(f"{c[1]:>26s}" for c in cols) + "  n")
    for model, s in summary.items():
        for cond in CONDS:
            if f"pdr/{cond}" not in s:
                continue
            cells = []
            for key, _ in cols:
                k = f"{key}/{cond}"
                cells.append(f"{s[k]['mean']:.3f} [{s[k]['ci95'][0]:.3f},{s[k]['ci95'][1]:.3f}]" if k in s and not np.isnan(s[k]["mean"]) else "-")
            print(f"{model:9s} {cond:4s} " + " ".join(f"{c:>26s}" for c in cells) + f"  {s[f'pdr/{cond}']['n_obj']}")
        line = []
        for name, lab in (("delta_EU", "dEU"), ("delta_EU_norm", "dEUn"), ("evidence_gap_V_minus_O", "evid V-O"),
                          ("prior_fill_gap_O_minus_V", "fill O-V")):
            if name in s:
                d = s[name]
                line.append(f"{lab}={d['mean']:+.3f} [{d['ci95'][0]:+.3f},{d['ci95'][1]:+.3f}]")
        if line:
            print(f"{model:9s} " + "  ".join(line))


def plot(summary, path, title, by_mag=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    panels = [("pdr_norm", "Normalized PDR (0 = copies image, 1 = copies prior)"),
              ("evidence_recall@0.02", "Evidence kept: recall of cf-only region @0.02"),
              ("prior_fill@0.02", "Prior imposed: fill of canon-only region @0.02"),
              ("diversity", "Seed diversity (mean pairwise CD)")]
    panels = [p for p in panels if any(f"{p[0]}/{c}" in s for s in summary.values() for c in CONDS)]
    if not panels:
        print("nothing to plot (no scored outputs)")
        return
    fig, axes = plt.subplots(1, len(panels), figsize=(5.2 * len(panels), 4))
    axes = np.atleast_1d(axes)
    width = 0.8 / len(CONDS)
    names = {"V": "V (visible)", "P": "P (partial)", "O": "O (hidden)", "C": "C (prior object shown)",
             "M": "M (V+P, two views)", "N": "N (V+O, two views)"}
    colors = {"V": "#2a6fdb", "P": "#8fb3ec", "O": "#d9822b", "C": "#9a9a9a", "M": "#1b3f7a", "N": "#7a4a1b"}
    for c in CONDS:
        names.setdefault(c, c), colors.setdefault(c, "#444444")
    ms = list(summary)
    for ax, (key, ttl) in zip(axes, panels):
        for j, cond in enumerate(CONDS):
            xs, ys, err = [], [], [[], []]
            for i, model in enumerate(ms):
                k = f"{key}/{cond}"
                if k in summary[model] and not np.isnan(summary[model][k]["mean"]):
                    s = summary[model][k]
                    xs.append(i + (j - (len(CONDS) - 1) / 2) * width)
                    ys.append(s["mean"])
                    err[0].append(max(0, s["mean"] - s["ci95"][0]))
                    err[1].append(max(0, s["ci95"][1] - s["mean"]))
            if xs:
                ax.bar(xs, ys, width, yerr=err, capsize=3, color=colors[cond], label=names[cond])
        ax.set_xticks(range(len(ms)))
        ax.set_xticklabels(ms)
        ax.set_title(ttl, fontsize=9)
        if key == "pdr_norm":
            ax.axhline(0.5, color="k", lw=0.8, ls="--")
            ax.set_ylim(-0.1, 1.1)
    axes[0].legend(fontsize=8)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    if by_mag:
        fig, axes = plt.subplots(1, 3, figsize=(15, 4))
        mags = sorted(by_mag)
        for ax, (key, ttl) in zip(axes, [("pdr_norm", "Normalized PDR"), ("evidence_recall@0.02", "Evidence kept"),
                                         ("prior_fill@0.02", "Prior imposed")]):
            for model in ms:
                for cond, ls in (("V", "-"), ("O", "--")):
                    ys = [by_mag[m].get(model, {}).get(f"{key}/{cond}", {}).get("mean", np.nan) for m in mags]
                    lo = [by_mag[m].get(model, {}).get(f"{key}/{cond}", {}).get("ci95", [np.nan] * 2)[0] for m in mags]
                    hi = [by_mag[m].get(model, {}).get(f"{key}/{cond}", {}).get("ci95", [np.nan] * 2)[1] for m in mags]
                    ax.errorbar(mags, ys, yerr=[np.subtract(ys, lo), np.subtract(hi, ys)], ls=ls, marker="o", capsize=2, label=f"{model} {cond}")
            ax.set_xlabel("violation magnitude (%)")
            ax.set_title(ttl, fontsize=9)
        axes[0].legend(fontsize=7)
        fig.suptitle(title + " — dose-response", fontsize=10)
        fig.tight_layout()
        fig.savefig(path.replace(".png", "_dose.png"), dpi=150)
        plt.close(fig)


if __name__ == "__main__":
    paths = sorted(p for p in glob.glob(f"data/outputs/*_{TAG}/s*/*.glb") if PAT.search(p))
    CONDS += sorted({PAT.search(p).group(4) for p in paths} - set(CONDS))  # extra conditions, e.g. multi-view M/N
    print(f"evaluating {len(paths)} outputs from {BUILT}", flush=True)
    rows, clouds = [], {}
    with Pool(ARGS.workers) as pool:
        for i, (r, pts) in enumerate(pool.imap_unordered(job, paths, chunksize=2)):
            rows.append(r)
            if pts is not None:
                clouds[(r["model"], r["seed"], r["id"], r["cond"])] = pts
            if i % 50 == 0:
                print(f"  {i}/{len(paths)}", flush=True)
    errors = [r for r in rows if "error" in r]
    rows = [r for r in rows if "error" not in r]
    json.dump(rows, open(f"data/outputs/m6_rows{SUFFIX}.json", "w"), indent=1)

    summary = summarize(rows, clouds)
    out = {"label": LABEL, "summary": summary, "n_errors": len(errors), "errors": errors[:20],
           "reference_pdrs": {oid: refs_for(oid) for oid in sorted({r["id"] for r in rows})}}
    by_mag = None
    if any(re.search(r"_m(\d+)$", r["id"]) for r in rows):
        by_mag = {}
        for r in rows:
            mag = int(re.search(r"_m(\d+)$", r["id"]).group(1))
            by_mag.setdefault(mag, []).append(r)
        by_mag = {m: summarize(rs, clouds) for m, rs in by_mag.items()}
        out["by_magnitude"] = by_mag
    json.dump(out, open(f"data/outputs/m6_summary{SUFFIX}.json", "w"), indent=1)

    print_summary(summary, f"RESULTS ({LABEL})")
    if by_mag:
        for m in sorted(by_mag):
            print_summary(by_mag[m], f"magnitude {m}%")
    print(f"errors: {len(errors)}")
    for e in errors[:5]:
        print("  ", e)
    os.makedirs("docs", exist_ok=True)
    fig_path = "docs/m6_pdr.png" if TAG == "pilot" else f"docs/m6_{TAG}.png"
    plot(summary, fig_path, f"{LABEL} (95% bootstrap CI over objects)", by_mag)
    print("wrote", fig_path)
