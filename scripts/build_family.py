"""Generic counterfactual-family builder on PartNet assemblies (standard built layout).

  python scripts/build_family.py --tag chair_3leg --selector plain4 --role leg --op delete_part --family cardinality --n 20
  python scripts/build_family.py --tag chair_backtilt --selector plain4 --role back --op rotate_part \
         --params '{"axis": [1, 0, 0], "angle_deg": 30, "pivot": "bottom", "sign": "random"}' --family attachment --n 20

Part index defaults to a per-object random pick among parts of --role. Special params handled here:
  "pivot": "bottom"  -> floor centre of the chosen part (hinge at its base)
  "sign": "random"   -> flip the sign of angle_deg / offset per object
For delete_part the evidence region is the cf surface within 4 % of the removed part (the stump), as in the one-arm set.
Writes data/built/<tag>/<id>/ and configs/subsets/<tag>.txt; ids are partnet_<anno>.
"""
import argparse
import glob
import zlib
import json
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.build.build_object import (build_from_assembly, count_role, is_plain_four_leg_chair,  # noqa: E402
                                    load_assembly, save)
from src.build.validate import validate  # noqa: E402
from src.grammar.operations import _floor_center  # noqa: E402
from src.grammar.schema import ViolationSpec  # noqa: E402
from src.metrics.chamfer import sample  # noqa: E402

PALETTE = [(0.55, 0.36, 0.22), (0.30, 0.20, 0.13), (0.75, 0.62, 0.45), (0.2, 0.2, 0.2), (0.6, 0.6, 0.62), (0.45, 0.12, 0.10)]
ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--category", default="Chair")
ap.add_argument("--selector", choices=["plain4", "armchair", "any"], default="plain4")
ap.add_argument("--role", required=True)
ap.add_argument("--op", required=True)
ap.add_argument("--params", default="{}", help="JSON")
ap.add_argument("--family", default="")
ap.add_argument("--n", type=int, default=20)
ap.add_argument("--exclude", default="")
ap.add_argument("--partnet-root", default="data/raw/partnet/data_v0")
ap.add_argument("--max-tries", type=int, default=400)
args = ap.parse_args()
params = json.loads(args.params)
out_root = f"data/built/{args.tag}"
EXCLUDE = set()
for f in filter(os.path.exists, args.exclude.split(",")):
    EXCLUDE.update(l.replace("partnet_", "").split("_m")[0] for l in open(f).read().split())


def is_armchair(d):
    if not is_plain_four_leg_chair(d):
        return False
    root = json.load(open(os.path.join(d, "result.json")))[0]
    return count_role(root, "chair_arm") >= 2


def is_category(d):
    try:
        return json.load(open(os.path.join(d, "meta.json"))).get("model_cat") == args.category
    except (OSError, ValueError):
        return False


SELECT = {"plain4": is_plain_four_leg_chair, "armchair": is_armchair, "any": is_category}[args.selector]


def near_faces(mesh, other_pts, rel):
    tol = rel * float(np.linalg.norm(np.ptp(mesh.bounds, axis=0)))
    return np.where(cKDTree(other_pts).query(mesh.triangles_center)[0] < tol)[0]


dirs = sorted(glob.glob(os.path.join(args.partnet_root, "*")), key=lambda p: int(os.path.basename(p)))
eligible = [d for d in dirs if os.path.basename(d) not in EXCLUDE and SELECT(d)]
print(f"{args.category}/{args.selector}: {len(eligible)} eligible objects (excluded {len(EXCLUDE)})", flush=True)
order = np.random.default_rng(zlib.crc32(args.tag.encode())).permutation(len(eligible))

ids, log = [], []
for k, i in enumerate(order[: args.max_tries]):
    if len(ids) >= args.n:
        break
    d = eligible[i]
    anno = os.path.basename(d)
    oid = f"partnet_{anno}"
    rng = np.random.default_rng(int(anno))
    try:
        parts, _ = load_assembly(d)
        cand = [p for p in parts if p.role == args.role]
        if not cand:
            continue
        p = dict(params)
        idx = int(rng.integers(len(cand)))
        p.setdefault("index", idx)
        if p.get("pivot") == "bottom":
            p["pivot"] = _floor_center(cand[idx].mesh).tolist()
        if p.pop("sign", None) == "random":
            s = float(rng.choice([-1, 1]))
            if "angle_deg" in p:
                p["angle_deg"] = s * p["angle_deg"]
            if "offset" in p:
                p["offset"] = (s * np.asarray(p["offset"], float)).tolist()
        spec = ViolationSpec(args.category, args.role, args.op, p, family=args.family)
        r = build_from_assembly(spec, parts, 0)
        if args.op == "delete_part":
            r["violation_face_ids"] = near_faces(r["cf"], sample(cand[idx].mesh, 5000, 0), 0.04)
        g = validate(r)
    except Exception as e:
        print(f"{oid} BUILD_FAIL {e!r}", flush=True)
        log.append({"id": oid, "error": repr(e)})
        continue
    print(oid, "PASS" if g["passed"] else "FAIL", {kk: g.get(kk) for kk in ("manifold", "connected", "no_new_isect", "solid")}, flush=True)
    log.append({"id": oid, **{kk: (float(v) if isinstance(v, (float, np.floating)) else v) for kk, v in g.items()}})
    if g["passed"]:
        save(r, os.path.join(out_root, oid), spec, oid, color=PALETTE[k % len(PALETTE)], extra={"gates": log[-1]})
        ids.append(oid)

os.makedirs("configs/subsets", exist_ok=True)
open(f"configs/subsets/{args.tag}.txt", "w").write("\n".join(ids) + "\n")
os.makedirs(out_root, exist_ok=True)
json.dump(log, open(os.path.join(out_root, "_gate_log.json"), "w"), indent=1)
print(f"\n{args.tag}: built {len(ids)} objects from {len(log)} candidates")
