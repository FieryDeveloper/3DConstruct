"""Metric A: anomaly-region score with one shared alignment, reported relative to the model's own C output.

  python scripts/score_region.py --tag mug_2handle          # built dir defaults to data/built/<tag>

Per output mesh:
  1. Normalize M_cf and M_canon with the SAME transform (M_canon's unit bounding box).
  2. Align the output (24 poses x 4 scales, bbox centres matched, rigid ICP; then scaled ICP if it fits better)
     to M_cf and, separately, to M_canon, keeping the fit with the lower Chamfer (v1 used shared geometry only:
     symmetric bodies let an added part land anywhere, so a perfect copy of M_cf scored 0.2 on bottle_2neck;
     a single M_cf target left removals unanchored, a single union target let a rotated 3-leg table fill its gap).
  3. evidence_kept@t = share of cf-only points (the added part) with an output point within t.
     prior_fill@t   = share of canon-only points (the removed part) with an output point within t.
     t in TAUS, as a fraction of the longest side of M_canon.
Calibration: M_cf and M_canon themselves are scored as model "copy_cf" / "copy_canon" (cond "-").
  norm = (score - copy_canon) / (copy_cf - copy_canon) per object, only where that gap >= MIN_GAP.
Summary: per model x condition mean, and delta = score(cond) - score(C) paired on (model, seed, object).
Outputs: data/outputs/region2_rows_<tag>.json, region2_summary_<tag>.json
"""
import argparse
import glob
import json
import os
import re
import sys
from multiprocessing import Pool

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.metrics.align import cube_rotations  # noqa: E402
from src.metrics.chamfer import load_mesh, sample  # noqa: E402
from src.metrics.pdr import _normalizer, diff_regions, load_pair  # noqa: E402

TAUS = (0.005, 0.01, 0.02, 0.03)
MODELS = ["triposr", "trellis", "hunyuan"]
CONDS = ["V", "P", "O", "C"]
MIN_GAP = 0.5

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--built", default=None)
ap.add_argument("--workers", type=int, default=16)
ap.add_argument("--limit", type=int, default=None, help="score only the first N meshes (testing)")
ap.add_argument("--sil", action="store_true", help="also Metric B (silhouette@2d); outputs region2sil_*")
ARGS = ap.parse_args()
BUILT = ARGS.built or f"data/built/{ARGS.tag}"
PAT = re.compile(rf"data/outputs/([a-z]+)_{ARGS.tag}/s(\d+)/(\w+?)_([A-Z])\.glb$")
_REF = {}


def reference(oid):
    """Shared-geometry points, cf-only and canon-only points, all in M_canon's normalized frame."""
    if oid not in _REF:
        cf, canon, _ = load_pair(os.path.join(BUILT, oid))
        T = _normalizer(canon)
        cf_only, canon_only = diff_regions(cf, canon)
        K = sample(canon, 30_000, 2)
        far = cKDTree(sample(cf, 30_000, 1)).query(K)[0] > 0.015 * float(np.ptp(canon.bounds, axis=0).max())
        _REF[oid] = {k: trimesh.transform_points(v, T) if len(v) else v
                     for k, v in (("shared", K[~far]), ("cf_only", cf_only), ("canon_only", canon_only))}
        if ARGS.sil:
            _REF[oid]["sil_cf"] = silhouettes(trimesh.transform_points(sample(cf, 30_000, 3), T))
            _REF[oid]["sil_canon"] = silhouettes(trimesh.transform_points(sample(canon, 30_000, 4), T))
    return _REF[oid]


# Metric B: orthographic silhouettes from 8 directions on a hemisphere (opposite directions give mirror images)
_g = np.pi * (3 - np.sqrt(5))
DIRS = [np.array([np.cos(_g * i) * np.sqrt(1 - z * z), np.sin(_g * i) * np.sqrt(1 - z * z), z])
        for i, z in enumerate(np.linspace(0.9, 0.05, 8))]


def silhouettes(X, res=96):
    """Binary silhouette per direction, in a fixed [-0.75, 0.75] window (objects are unit-size, centred)."""
    from scipy.ndimage import binary_closing
    out = []
    for d in DIRS:
        u = np.cross(d, [0, 0, 1] if abs(d[2]) < 0.9 else [1, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        ij = np.clip(((np.stack([X @ u, X @ v], 1) + 0.75) / 1.5 * res).astype(int), 0, res - 1)
        m = np.zeros((res, res), bool)
        m[ij[:, 0], ij[:, 1]] = True
        out.append(binary_closing(m, iterations=2))
    return np.array(out)


def sil_score(ref, Pa):
    """Share of pixels where the edited and typical silhouettes differ that the output matches the edited one."""
    R = ref["sil_cf"] ^ ref["sil_canon"]
    if R.sum() < 30:
        return None
    return float((silhouettes(Pa)[R] == ref["sil_cf"][R]).mean())


def align_to(P, G, seed=0):
    """24-pose search (rigid ICP each), then one ICP with scale from the best pose. Returns aligned P, residual."""
    rng = np.random.default_rng(seed)
    ps = P[rng.choice(len(P), min(8000, len(P)), replace=False)]
    gs = G[rng.choice(len(G), min(8000, len(G)), replace=False)]
    tree = cKDTree(gs)
    best = (None, np.inf)
    def cd(T):
        q = trimesh.transform_points(ps, T)
        return tree.query(q)[0].mean() + cKDTree(q).query(gs)[0].mean()
    # rigid ICP from every cube pose at a few fixed scales (scaled ICP in the search drifted: faucet/lamp copies)
    cg, cp = (gs.max(0) + gs.min(0)) / 2, (ps.max(0) + ps.min(0)) / 2
    for R in cube_rotations():
        # start with the bbox centres matched and a few scales (the anomaly moves the bbox centre)
        for sc in (0.75, 0.875, 1.0, np.ptp(gs, 0).max() / np.ptp(ps @ R.T, 0).max()):
            T0 = np.eye(4)
            T0[:3, :3] = sc * R
            T0[:3, 3] = cg - sc * R @ cp
            T, _, _ = trimesh.registration.icp(ps, gs, initial=T0, threshold=1e-6, max_iterations=30, scale=False)
            c = cd(T)
            if c < best[1]:
                best = (T, c)
    T, _, _ = trimesh.registration.icp(ps, gs, initial=best[0], threshold=1e-6, max_iterations=30, scale=True)
    if cd(T) > best[1]:  # keep the scaled refinement only if it fits better
        T = best[0]
    Pa = trimesh.transform_points(P, T)
    resid = float(np.median(cKDTree(Pa).query(G)[0]))  # how well the shared geometry is matched
    return Pa, resid


def job(item):
    path, model, seed, oid, cond = item
    row = {"model": model, "seed": int(seed), "id": oid, "cond": cond}
    try:
        ref = reference(oid)
        pred = load_pair(os.path.join(BUILT, oid))[path] if isinstance(path, int) else load_mesh(path)
        pred.apply_transform(_normalizer(pred))
        # align to M_cf (shared + cf-only) and to M_canon (shared + canon-only); keep the better fit
        P, best = sample(pred, 30_000, 0), None
        for ref_name, parts in (("cf", ("shared", "cf_only")), ("canon", ("shared", "canon_only"))):
            U = np.vstack([ref[k] for k in parts if len(ref[k])])
            Pa_, resid = align_to(P, U)
            cd = cKDTree(U).query(Pa_[::5])[0].mean() + cKDTree(Pa_).query(U[::5])[0].mean()
            if best is None or cd < best[0]:
                best = (cd, Pa_, resid, ref_name)
        _, Pa, row["align_resid"], row["align_ref"] = best
        tree = cKDTree(Pa)
        for name, region in (("evidence_kept", ref["cf_only"]), ("prior_fill", ref["canon_only"])):
            if len(region):
                d = tree.query(region)[0]
                for t in TAUS:
                    row[f"{name}@{t}"] = float((d < t).mean())
        if ARGS.sil and (s := sil_score(ref, Pa)) is not None:
            row["silhouette@2d"] = s
    except Exception as e:
        row["error"] = repr(e)
    return row


def boot(x, n=2000):
    x = np.asarray([v for v in x if not np.isnan(v)], float)
    if len(x) == 0:
        return None
    m = x[np.random.default_rng(0).integers(0, len(x), (n, len(x)))].mean(1)
    return {"mean": float(x.mean()), "ci95": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))], "n_obj": len(x)}


def summarize(rows):
    keys = sorted({k for r in rows for k in r if "@" in k})
    by = {(r["model"], r["seed"], r["id"], r["cond"]): r for r in rows if "error" not in r}
    cal = {(r["id"], r["model"]): r for r in rows if r["model"].startswith("copy") and "error" not in r}
    out = {"calibration": {}}
    for k in keys:
        gaps = [cal[(o, "copy_cf")][k] - cal[(o, "copy_canon")][k] for o in {i for i, _ in cal}
                if k in cal.get((o, "copy_cf"), {}) and k in cal.get((o, "copy_canon"), {})]
        out["calibration"][k] = {"n_obj": len(gaps), "n_gap_ok": int(sum(abs(g) >= MIN_GAP for g in gaps)),
                                 "copy_cf_mean": boot([cal[(o, "copy_cf")][k] for o in {i for i, _ in cal} if k in cal.get((o, "copy_cf"), {})]),
                                 "copy_canon_mean": boot([cal[(o, "copy_canon")][k] for o in {i for i, _ in cal} if k in cal.get((o, "copy_canon"), {})])}

    def norm(oid, k, v):
        a, b = cal.get((oid, "copy_canon"), {}).get(k), cal.get((oid, "copy_cf"), {}).get(k)
        return np.nan if a is None or b is None or abs(b - a) < MIN_GAP else (v - a) / (b - a)
    for model in MODELS:
        s = {}
        for k in keys:
            for c in CONDS:
                # average seeds within object, then CI over objects
                per_obj, per_obj_d, per_obj_n = {}, {}, {}
                for (m, sd, oid, cc), r in by.items():
                    if m != model or cc != c or k not in r:
                        continue
                    per_obj.setdefault(oid, []).append(r[k])
                    per_obj_n.setdefault(oid, []).append(norm(oid, k, r[k]))
                    rc = by.get((m, sd, oid, "C"))
                    if c != "C" and rc is not None and k in rc:
                        per_obj_d.setdefault(oid, []).append(r[k] - rc[k])
                s[f"{k}/{c}"] = boot([np.mean(v) for v in per_obj.values()])
                s[f"{k}/{c}/norm"] = boot([np.mean(v) for v in per_obj_n.values()])
                if c != "C":
                    s[f"{k}/{c}-C"] = boot([np.mean(v) for v in per_obj_d.values()])
        s["align_resid_median"] = float(np.median([r["align_resid"] for r in rows if r["model"] == model and "align_resid" in r] or [np.nan]))
        out[model] = s
    return out


if __name__ == "__main__":
    paths = sorted(p for p in glob.glob(f"data/outputs/*_{ARGS.tag}/s*/*.glb") if PAT.search(p))
    if ARGS.limit:
        paths = paths[:ARGS.limit]
    items = [(p, *PAT.search(p).groups()) for p in paths]
    CONDS += sorted({it[4] for it in items} - set(CONDS))  # extra conditions, e.g. multi-view M/N
    oids = sorted({it[3] for it in items})
    items += [(i, m, 0, o, "-") for o in oids for i, m in ((0, "copy_cf"), (1, "copy_canon"))]
    print(f"{ARGS.tag}: {len(paths)} meshes, {len(oids)} objects", flush=True)
    with Pool(ARGS.workers) as pool:
        rows = pool.map(job, items, chunksize=4)
    errs = [r for r in rows if "error" in r]
    summary = {"tag": ARGS.tag, "n_rows": len(rows), "n_errors": len(errs), "errors": errs[:20], "taus": TAUS,
               "summary": summarize(rows)}
    sfx = "" if not ARGS.limit else "_test"
    pre = "region2sil" if ARGS.sil else "region2"
    json.dump(rows, open(f"data/outputs/{pre}_rows_{ARGS.tag}{sfx}.json", "w"))
    json.dump(summary, open(f"data/outputs/{pre}_summary_{ARGS.tag}{sfx}.json", "w"), indent=1)
    print(f"done: {len(rows)} rows, {len(errs)} errors", flush=True)
