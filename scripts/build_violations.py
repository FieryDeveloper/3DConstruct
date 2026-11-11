"""Harder violations on PartNet chairs (near-mode and symmetry), in the standard built-object layout.

  --set shortleg : one leg shortened from the floor by m in {10, 20, 35, 50}% (same leg at every magnitude),
                   base chairs = the frozen gso-validated set configs/subsets/partnet_chairs_m4.txt
  --set onearm   : one armrest removed from PartNet four-leg armchairs

Writes data/built/<set>/<id>/ and configs/subsets/<set>.txt. Ids: partnet_<anno>_m<NN> (shortleg), partnet_<anno> (onearm).
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.build.build_object import (build_from_assembly, count_role, is_plain_four_leg_chair,  # noqa: E402
                                    load_assembly, save)
from src.build.validate import validate  # noqa: E402
from src.grammar.schema import ViolationSpec  # noqa: E402
from src.metrics.chamfer import sample  # noqa: E402

PALETTE = [(0.55, 0.36, 0.22), (0.30, 0.20, 0.13), (0.75, 0.62, 0.45), (0.2, 0.2, 0.2), (0.6, 0.6, 0.62), (0.45, 0.12, 0.10)]
ap = argparse.ArgumentParser()
ap.add_argument("--set", choices=["shortleg", "onearm"], required=True)
ap.add_argument("--n", type=int, default=None)
ap.add_argument("--partnet-root", default="data/raw/partnet/data_v0")
args = ap.parse_args()
out_root = f"data/built/{args.set}"
MAGS = [10, 20, 35, 50]


def near_faces(mesh, other_pts, rel):
    """Face ids of `mesh` whose centroid lies within rel * bbox-diag of the point set."""
    tol = rel * float(np.linalg.norm(np.ptp(mesh.bounds, axis=0)))
    d = cKDTree(other_pts).query(mesh.triangles_center)[0]
    return np.where(d < tol)[0]


def is_four_leg_armchair(d):
    if not is_plain_four_leg_chair(d):
        return False
    root = json.load(open(os.path.join(d, "result.json")))[0]
    return count_role(root, "chair_arm") >= 2


ids, log = [], []
if args.set == "shortleg":
    n = args.n or 10
    base = [i.replace("partnet_", "") for i in open("configs/subsets/partnet_chairs_m4.txt").read().split()]
    for k, anno in enumerate(base):
        if len(ids) >= n * len(MAGS):
            break
        d = os.path.join(args.partnet_root, anno)
        parts, _ = load_assembly(d)
        n_legs = sum(p.role == "leg" for p in parts)
        leg = int(np.random.default_rng(int(anno)).integers(n_legs))
        built = []
        for m in MAGS:
            spec = ViolationSpec("Chair", "leg", "scale_part", {"factor": [1, 1, 1 - m / 100], "anchor": "top_center", "index": leg},
                                 family="proportion")
            try:
                r = build_from_assembly(spec, parts, 0)
                g = validate(r)
            except Exception as e:
                print(f"partnet_{anno}_m{m} BUILD_FAIL {e!r}", flush=True)
                g = {"passed": False, "error": repr(e)}
            oid = f"partnet_{anno}_m{m}"
            print(oid, "PASS" if g["passed"] else "FAIL", {kk: g.get(kk) for kk in ("manifold", "connected", "no_new_isect", "solid")}, flush=True)
            log.append({"id": oid, **{kk: (float(v) if isinstance(v, (float, np.floating)) else v) for kk, v in g.items()}})
            if g["passed"]:
                built.append((oid, r, m))
        if len(built) == len(MAGS):  # keep a chair only if every magnitude is valid (clean dose-response)
            for oid, r, m in built:
                save(r, os.path.join(out_root, oid), spec, oid, color=PALETTE[k % len(PALETTE)],
                     extra={"magnitude_pct": m, "leg_index": leg, "base": f"partnet_{anno}", "gates": log[-1]})
                ids.append(oid)
else:
    n = args.n or 15
    dirs = sorted(glob.glob(os.path.join(args.partnet_root, "*")), key=lambda p: int(os.path.basename(p)))
    eligible = [d for d in dirs if is_four_leg_armchair(d)]
    print(f"PartNet: {len(eligible)} four-leg armchairs", flush=True)
    order = np.random.default_rng(0).permutation(len(eligible))
    for k, i in enumerate(order):
        if len(ids) >= n:
            break
        d = eligible[i]
        anno = os.path.basename(d)
        oid = f"partnet_{anno}"
        try:
            parts, _ = load_assembly(d)
            arms = [p for p in parts if p.role == "arm"]
            if len(arms) < 2:
                continue
            idx = int(np.random.default_rng(int(anno)).integers(len(arms)))
            spec = ViolationSpec("Chair", "arm", "delete_part", {"index": idx}, family="symmetry")
            r = build_from_assembly(spec, parts, 0)
            deleted = arms[idx].mesh
            # evidence region: cf surface around where the arm was attached
            r["violation_face_ids"] = near_faces(r["cf"], sample(deleted, 5000, 0), 0.04)
            g = validate(r)
        except Exception as e:
            print(f"{oid} BUILD_FAIL {e!r}", flush=True)
            continue
        print(oid, "PASS" if g["passed"] else "FAIL", {kk: g.get(kk) for kk in ("manifold", "connected", "no_new_isect", "solid")}, flush=True)
        log.append({"id": oid, **{kk: (float(v) if isinstance(v, (float, np.floating)) else v) for kk, v in g.items()}})
        if g["passed"]:
            save(r, os.path.join(out_root, oid), spec, oid, color=PALETTE[k % len(PALETTE)], extra={"arm_index": idx, "gates": log[-1]})
            ids.append(oid)

os.makedirs("configs/subsets", exist_ok=True)
open(f"configs/subsets/{args.set}.txt", "w").write("\n".join(ids) + "\n")
os.makedirs(out_root, exist_ok=True)
json.dump(log, open(os.path.join(out_root, "_gate_log.json"), "w"), indent=1)
print(f"\n{args.set}: built {len(ids)} objects")
