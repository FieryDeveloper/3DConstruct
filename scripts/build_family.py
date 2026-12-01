"""Generic counterfactual-family builder on PartNet assemblies (standard built layout).

  python scripts/build_family.py --tag chair_3leg --selector plain4 --role leg --op delete_part --family cardinality --n 20
  python scripts/build_family.py --tag chair_backtilt --selector plain4 --role back --op rotate_part \
         --params '{"axis": [1, 0, 0], "angle_deg": 30, "pivot": "bottom", "sign": "random"}' --family attachment --n 20

Part index defaults to a per-object random pick among parts of --role. Special params handled here:
  "pivot": "bottom"  -> floor centre of the chosen part (hinge at its base)
  "sign": "random"   -> flip the sign of angle_deg / offset per object
  "offset_rel": [..] -> offset = offset_rel * part extents (duplicate_part placement="offset")
  "angle_deg": "up"  -> rotate a horizontal part so it points up, about its base (axis chosen per object)
  "pivot": "top"     -> ceiling centre of the chosen part
  "anchor": "joint"  -> scale_part anchor at the part's contact point with the rest of the object
--skip-gates solid   -> record the gate but do not require it (open-shell parts such as lamp shades never voxelize solid)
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
import trimesh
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
ap.add_argument("--selector", choices=["plain4", "armchair", "table4", "mug", "any", "count"], default="plain4")
ap.add_argument("--require", default="", help='selector=count: PartNet node counts, e.g. "lamp_cover=1,lamp_head=1"')
ap.add_argument("--role", required=True)
ap.add_argument("--op", required=True)
ap.add_argument("--params", default="{}", help="JSON")
ap.add_argument("--family", default="")
ap.add_argument("--n", type=int, default=20)
ap.add_argument("--exclude", default="")
ap.add_argument("--only", default="", help="restrict to the ids in this subset file (same objects as a sibling set, e.g. a dose-response magnitude)")
ap.add_argument("--partnet-root", default="data/raw/partnet/data_v0")
ap.add_argument("--max-tries", type=int, default=400)
ap.add_argument("--list-only", default=None, help="write eligible anno ids to this file and exit (for mesh extraction)")
ap.add_argument("--skip-gates", default="", help='comma list of gates recorded but not required, e.g. "solid" for open-shell parts (lamp shades)')
args = ap.parse_args()
params = json.loads(args.params)
SKIP = set(filter(None, args.skip_gates.split(",")))
out_root = f"data/built/{args.tag}"
EXCLUDE = set()
for f in filter(os.path.exists, args.exclude.split(",")):
    EXCLUDE.update(l.replace("partnet_", "").split("_m")[0] for l in open(f).read().split())


def is_armchair(d):
    if not is_plain_four_leg_chair(d):
        return False
    root = json.load(open(os.path.join(d, "result.json")))[0]
    return count_role(root, "chair_arm") >= 2


def is_plain_four_leg_table(d):
    """regular_table whose base is a regular_leg_base with exactly four legs and no stretchers/bars."""
    try:
        if json.load(open(os.path.join(d, "meta.json"))).get("model_cat") != "Table":
            return False
        root = json.load(open(os.path.join(d, "result.json")))[0]
    except (OSError, ValueError):
        return False
    from src.build.build_object import _walk
    bases = [n for n, _ in _walk(root) if n.get("name") == "regular_leg_base"]
    if len(bases) != 1:
        return False
    kids = [c.get("name") for c in bases[0].get("children", [])]
    return len(kids) == 4 and all(k == "leg" for k in kids) and count_role(root, "tabletop") == 1


def is_simple_mug(d):
    try:
        if json.load(open(os.path.join(d, "meta.json"))).get("model_cat") != "Mug":
            return False
        root = json.load(open(os.path.join(d, "result.json")))[0]
    except (OSError, ValueError):
        return False
    return count_role(root, "handle") == 1 and count_role(root, "body") == 1


def is_category(d):
    try:
        return json.load(open(os.path.join(d, "meta.json"))).get("model_cat") == args.category
    except (OSError, ValueError):
        return False


def is_count(d):
    """--category object whose result.json has exactly k nodes called name, for every name=k in --require."""
    if not is_category(d):
        return False
    try:
        root = json.load(open(os.path.join(d, "result.json")))[0]
    except (OSError, ValueError):
        return False
    return all(count_role(root, k) == int(v) for k, v in (r.split("=") for r in args.require.split(",") if r))


SELECT = {"plain4": is_plain_four_leg_chair, "armchair": is_armchair, "table4": is_plain_four_leg_table,
          "mug": is_simple_mug, "any": is_category, "count": is_count}[args.selector]


def near_faces(mesh, other_pts, rel):
    tol = rel * float(np.linalg.norm(np.ptp(mesh.bounds, axis=0)))
    return np.where(cKDTree(other_pts).query(mesh.triangles_center)[0] < tol)[0]


dirs = sorted(glob.glob(os.path.join(args.partnet_root, "*")), key=lambda p: int(os.path.basename(p)))
ONLY = {l.replace("partnet_", "").split("_m")[0] for l in open(args.only).read().split()} if args.only else None
eligible = [d for d in dirs if os.path.basename(d) not in EXCLUDE and (ONLY is None or os.path.basename(d) in ONLY) and SELECT(d)]
print(f"{args.category}/{args.selector}: {len(eligible)} eligible objects (excluded {len(EXCLUDE)})", flush=True)
order = np.random.default_rng(zlib.crc32(args.tag.encode())).permutation(len(eligible))
if args.list_only:
    open(args.list_only, "w").write(chr(10).join(os.path.basename(eligible[i]) for i in order[: args.max_tries]) + chr(10))
    print("wrote", args.list_only)
    sys.exit(0)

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
        if args.op == "duplicate_part" and "pair" not in params:
            p_pairs = len([q for q in parts if q.role == args.role])
            params_pair = int(rng.integers(max(1, p_pairs)))
        cand = [p for p in parts if p.role == args.role]
        if not cand:
            continue
        p = dict(params)
        idx = int(rng.integers(len(cand)))
        p.setdefault("index", idx)
        if args.op == "duplicate_part":
            p.setdefault("pair", params_pair)
        if p.get("pivot") == "bottom":
            p["pivot"] = _floor_center(cand[idx].mesh).tolist()
        if p.get("pivot") == "top":  # ceiling centre of the part (a shade flipped about its socket end)
            p["pivot"] = (_floor_center(cand[idx].mesh) + [0, 0, float(np.ptp(cand[idx].mesh.bounds, axis=0)[2])]).tolist()
        if "offset_rel" in p:  # offset as a multiple of the part's own extents (e.g. [0,0,1.05] = stack on top)
            p["offset"] = (np.asarray(p.pop("offset_rel"), float) * np.ptp(cand[idx].mesh.bounds, axis=0)).tolist()
        if p.get("anchor") == "joint":  # scale about the point where the part meets the rest of the object
            rest = trimesh.util.concatenate([q.mesh for q in parts if q is not cand[idx]])
            sp = sample(cand[idx].mesh, 4000, 0)
            p["anchor"] = sp[cKDTree(sample(rest, 20000, 0)).query(sp)[0].argmin()].tolist()
        if p.get("angle_deg") == "up":  # rotate a part (spout) to point upward, about the point where it meets the rest
            rest = trimesh.util.concatenate([q.mesh for j, q in enumerate(parts) if q is not cand[idx]])
            sp = sample(cand[idx].mesh, 4000, 0)
            base = sp[cKDTree(sample(rest, 20000, 0)).query(sp)[0].argmin()]
            d = cand[idx].mesh.bounds.mean(0) - base
            if abs(d[2]) > max(abs(d[0]), abs(d[1])):
                raise ValueError("part is not horizontal from its joint (e.g. gooseneck spout); skipped")
            if abs(d[1]) >= abs(d[0]):  # part runs along Y: rotate about X
                p["axis"], p["angle_deg"] = [1, 0, 0], 90.0 * np.sign(d[1])
            else:                       # part runs along X: rotate about Y
                p["axis"], p["angle_deg"] = [0, 1, 0], -90.0 * np.sign(d[0])
            p["pivot"] = base.tolist()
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
        if SKIP:
            g["skipped_gates"] = sorted(SKIP)
            g["passed"] = all(g[k] for k in ("manifold", "connected", "no_new_isect", "solid", "nonempty_violation") if k not in SKIP)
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
