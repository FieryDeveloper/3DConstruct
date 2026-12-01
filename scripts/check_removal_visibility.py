"""Check: for removed / shortened parts, is the camera's visible fraction (measured on cf faces near the part) the
same as seeing where the part is missing? CPU ray casting.

  python scripts/check_removal_visibility.py --tag table_3leg [--ids configs/ablation/table_3leg.txt]

Missing part = canon surface points farther than 0.02 from cf (both in cf's normalized frame). Per camera:
  vis_canon = share of those points visible on the typical object (camera sees the part when it is there)
  vis_space = share whose line of sight is not blocked by cf (camera sees the empty spot)
Both relative to the points that face the camera when the part stands alone. Cameras: picked V / P / O, plus the
visibility-sweep levels if data/renders/<tag>_vis_table.json exists. Writes results/region2/removal_visibility_<tag>.json.
"""
import argparse
import json
import os
import sys

import numpy as np
import trimesh

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.render.cameras import cam_position  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--ids")
ap.add_argument("--n", type=int, default=1500)
ap.add_argument("--all", action="store_true", help="also every candidate camera in cameras.json (names c000..)")
args = ap.parse_args()
built = f"data/built/{args.tag}"
ids = open(args.ids).read().split() if args.ids else sorted(os.listdir(built))
vt = f"data/renders/{args.tag}_vis_table.json"
vis = json.load(open(vt)) if os.path.exists(vt) else []


def load(p):
    m = trimesh.load(p, force="mesh", process=False)
    return trimesh.Trimesh(m.vertices, m.faces, process=False)


def first_hit(mesh, origin, pts):
    d = pts - origin
    dist = np.linalg.norm(d, axis=1)
    loc, idx, _ = mesh.ray.intersects_location(np.repeat(origin[None], len(pts), 0), d / dist[:, None], multiple_hits=False)
    hit = np.full(len(pts), np.inf)
    if len(idx):
        hit[idx] = np.linalg.norm(loc - origin, axis=1)
    return hit, dist


out = []
for oid in ids:
    d = os.path.join(built, oid)
    if not os.path.exists(os.path.join(d, "cameras.json")):
        continue
    cf, canon = load(os.path.join(d, "cf.obj")), load(os.path.join(d, "canon.obj"))
    lo, hi = cf.bounds
    s, c = 1.0 / (hi - lo).max(), (lo + hi) / 2
    for m in (cf, canon):
        m.apply_translation(-c)
        m.apply_scale(s)
    pts, fi = trimesh.sample.sample_surface(canon, 20000, seed=0)
    far = np.abs(trimesh.proximity.signed_distance(cf, pts)) > 0.02
    if far.sum() < 50:
        continue
    part = canon.submesh([np.unique(fi[far])], append=True)
    P = pts[far][np.random.default_rng(0).permutation(far.sum())[:args.n]]
    cams = json.load(open(os.path.join(d, "cameras.json")))
    views = [(k, v["view"], v["visible_fraction"]) for k, v in cams["picked"].items() if v]
    views += [(f"vis{int(round(r['level'] * 100)):03d}", {**cams["picked"]["V"]["view"], "yaw": r["yaw"], "pitch": r["pitch"]}, r["vf"])
              for r in vis if r["id"] == oid]
    if args.all:
        ref = cams["picked"]["V"]["view"] if cams["picked"].get("V") else next(v["view"] for v in cams["picked"].values() if v)
        views += [(f"c{i:03d}", {**ref, "yaw": a["yaw"], "pitch": a["pitch"]}, a["vf"]) for i, a in enumerate(cams["all"])]
    for name, view, vf in views:
        o = cam_position(view)
        eps = 0.01
        hs, dist = first_hit(part, o, P)
        alone = hs > dist - eps                      # faces the camera when the part stands alone
        hc, _ = first_hit(canon, o, P)
        hf, _ = first_hit(cf, o, P)
        n = max(alone.sum(), 1)
        out.append({"id": oid, "cam": name, "vf_search": vf,
                    "vis_canon": float((alone & (hc > dist - eps)).sum() / n),
                    "vis_space": float((alone & (hf > dist - eps)).sum() / n)})
    print(oid, len(views), flush=True)
os.makedirs("results/region2", exist_ok=True)
json.dump(out, open(f"results/region2/removal_visibility_{args.tag}{'_all' if args.all else ''}.json", "w"), indent=1)
for name in sorted({r["cam"] for r in out if not r["cam"].startswith("c")}):
    rs = [r for r in out if r["cam"] == name]
    print(f"{args.tag} {name}: n={len(rs)} vf_search {np.mean([r['vf_search'] for r in rs]):.2f} "
          f"vis_canon {np.mean([r['vis_canon'] for r in rs]):.2f} vis_space {np.mean([r['vis_space'] for r in rs]):.2f}")
