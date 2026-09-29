"""Camera search for visibility conditions V / P / O (SETUP.md M5, README 4.1.4).

For a built object, scores ~200 stratified cameras by the visible fraction of its violation faces (relative:
the share of the part's self-visible surface that is not occluded by the rest of the object; see
visibility.visible_fraction) and by whole-object silhouette coverage, then picks one camera per condition:
  V  visible fraction >= 0.80
  P  0.30 <= fraction <= 0.60
  O  fraction <= 0.05 and silhouette coverage >= coverage_floor * median coverage (not a degenerate view)
Within a condition we prefer views closest to a typical product-shot elevation (pitch 20 deg), so V and O
differ in what is visible rather than in how unusual the viewpoint is.
"""
import json
import os

import numpy as np
import yaml

from src.metrics.chamfer import load_mesh
from src.render.cameras import sphere_views
from src.render.visibility import rasterize, silhouette_coverage, visible_fraction

CFG = {"n_candidates": 200, "visible_min": 0.80, "partial": [0.30, 0.60], "occluded_max": 0.05,
       "coverage_floor": 0.6, "pitch_range": [-30.0, 70.0], "fov_deg": 40.0, "res": 512, "pref_pitch_deg": 20.0}


def load_cfg(path="configs/cameras.yaml"):
    cfg = dict(CFG)
    if os.path.exists(path):
        cfg.update(yaml.safe_load(open(path)) or {})
    return cfg


def normalize_like_blender(mesh):
    """Blender normalize_scene: scale so the longest bbox side is 1, then centre the bbox at the origin."""
    m = mesh.copy()
    lo, hi = m.bounds
    m.apply_scale(1.0 / (hi - lo).max())
    lo, hi = m.bounds
    m.apply_translation(-(lo + hi) / 2)
    return m


def score_views(mesh, violation_face_ids, cfg, seed=0):
    views = sphere_views(cfg["n_candidates"], cfg["fov_deg"], tuple(cfg["pitch_range"]), seed=seed)
    rows = []
    for v in views:
        raster = rasterize(mesh, v, cfg["res"])
        rows.append({"view": v,
                     "visible_fraction": visible_fraction(mesh, violation_face_ids, v, cfg["res"], raster=raster),
                     "visible_fraction_abs": visible_fraction(mesh, violation_face_ids, v, cfg["res"], raster=raster,
                                                              relative=False),
                     "coverage": silhouette_coverage(mesh, v, cfg["res"], raster=raster)})
    return rows


def select(rows, cfg):
    cov_floor = cfg["coverage_floor"] * float(np.median([r["coverage"] for r in rows]))
    pref = np.deg2rad(cfg["pref_pitch_deg"])

    def best(cands, key):
        return min(cands, key=key) if cands else None

    V = [r for r in rows if r["visible_fraction"] >= cfg["visible_min"]]
    P = [r for r in rows if cfg["partial"][0] <= r["visible_fraction"] <= cfg["partial"][1]]
    O = [r for r in rows if r["visible_fraction"] <= cfg["occluded_max"] and r["coverage"] >= cov_floor]
    pick = {
        "V": best(V, lambda r: abs(r["view"]["pitch"] - pref) - r["visible_fraction"]),
        "P": best(P, lambda r: abs(r["view"]["pitch"] - pref) + abs(r["visible_fraction"] - 0.45)),
        "O": best(O, lambda r: abs(r["view"]["pitch"] - pref) + r["visible_fraction"]),
    }
    counts = {"V": len(V), "P": len(P), "O": len(O), "coverage_floor": cov_floor}
    return pick, counts


def search_object(obj_dir, cfg=None, seed=0):
    cfg = cfg or load_cfg()
    mesh = normalize_like_blender(load_mesh(os.path.join(obj_dir, "cf.obj")))
    viol = np.load(os.path.join(obj_dir, "violation_face_ids.npy"))
    rows = score_views(mesh, viol, cfg, seed)
    pick, counts = select(rows, cfg)
    out = {"picked": {k: (None if r is None else r) for k, r in pick.items()}, "counts": counts,
           "all": [{"yaw": r["view"]["yaw"], "pitch": r["view"]["pitch"], "vf": r["visible_fraction"],
                    "vf_abs": r["visible_fraction_abs"], "cov": r["coverage"]} for r in rows]}
    json.dump(out, open(os.path.join(obj_dir, "cameras.json"), "w"), indent=1)
    return out
