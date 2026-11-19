"""Repair-bias set: real scanned objects (GSO) with a spherical "bite" removed, in the standard built layout.

cf    = damaged object (what the model is shown)
canon = the intact scan (what a 'pristine' prior would produce)
violation_face_ids = the new cut surface (for the visible/hidden camera search)
Writes data/built/repair/<id>/ and configs/subsets/repair.txt. Objects are rendered in a uniform colour taken
from the scan's texture, because the boolean cut discards UVs; cf and canon are treated identically.
"""
import argparse
import json
import os
import sys
import zlib

import numpy as np
import trimesh
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.build.build_object import write_obj  # noqa: E402
from src.metrics.chamfer import load_mesh, sample  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--ids", default="configs/subsets/gso_val50.txt")
ap.add_argument("--n", type=int, default=20)
ap.add_argument("--gso-root", default="data/raw/gso")
ap.add_argument("--tag", default="repair")
ap.add_argument("--exclude", default="", help="comma-separated subset files whose ids are skipped (additive batches)")
args = ap.parse_args()
OUT = f"data/built/{args.tag}"
EXCLUDE = set()
for f in filter(os.path.exists, args.exclude.split(",")):
    EXCLUDE.update(open(f).read().split())


def mean_texture_color(obj_dir):
    for cand in ("texture.png", "texture.jpg"):
        p = os.path.join(obj_dir, "materials", "textures", cand)
        if os.path.exists(p):
            im = np.asarray(Image.open(p).convert("RGB").resize((64, 64)), float) / 255
            return tuple(np.clip(im.reshape(-1, 3).mean(0), 0.08, 0.92).round(3))
    return (0.6, 0.6, 0.6)


def bite(mesh, seed):
    """Remove a sphere that overlaps the surface; return (damaged mesh, removed volume fraction) or None."""
    diag = float(np.linalg.norm(np.ptp(mesh.bounds, axis=0)))
    rng = np.random.default_rng(seed)
    pts, fids = trimesh.sample.sample_surface(mesh, 200, seed=seed)
    for p, f in zip(pts, fids):
        r = rng.uniform(0.14, 0.20) * diag
        normal = mesh.face_normals[f]
        sphere = trimesh.creation.icosphere(subdivisions=3, radius=r)
        sphere.apply_translation(p + normal * r * 0.55)
        try:
            cut = trimesh.boolean.difference([mesh, sphere], engine="manifold")
        except Exception:
            continue
        if cut is None or cut.is_empty:
            continue
        parts = cut.split(only_watertight=False)
        if not len(parts):
            continue
        cut = max(parts, key=lambda m: m.volume if m.is_watertight else m.area)
        frac = 1 - cut.volume / mesh.volume if mesh.volume > 0 else 0
        if 0.03 <= frac <= 0.18 and cut.is_watertight:
            return cut, float(frac)
    return None


ids, log = [], []
for oid in open(args.ids).read().split():
    if len(ids) >= args.n:
        break
    if oid in EXCLUDE:
        continue
    path = os.path.join(args.gso_root, oid, "meshes", "model.obj")
    mesh = load_mesh(path)
    # GSO scans are closed surfaces, but the OBJ duplicates vertices along UV seams, so trimesh sees open edges:
    # merge coincident vertices, drop degenerate faces and fix the winding before testing watertightness.
    mesh = trimesh.Trimesh(mesh.vertices, mesh.faces, process=True)
    mesh.merge_vertices(digits_vertex=6)
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.remove_unreferenced_vertices()
    if not mesh.is_watertight:
        trimesh.repair.fill_holes(mesh)
    if mesh.is_watertight:
        trimesh.repair.fix_normals(mesh)
    if not mesh.is_watertight or mesh.volume <= 0:
        print(f"{oid}: not watertight after merge, skipped", flush=True)
        log.append({"id": oid, "skipped": "not watertight"})
        continue
    res = bite(mesh, seed=zlib.crc32(oid.encode()))
    if res is None:
        print(f"{oid}: no valid bite found, skipped", flush=True)
        log.append({"id": oid, "skipped": "no valid bite"})
        continue
    cut, frac = res
    d = os.path.join(OUT, oid)
    os.makedirs(d, exist_ok=True)
    color = mean_texture_color(os.path.join(args.gso_root, oid))
    write_obj(cut, os.path.join(d, "cf.obj"), color)
    write_obj(mesh, os.path.join(d, "canon.obj"), color)
    # cut surface = cf faces whose centroid is far from the intact surface
    loaded = load_mesh(os.path.join(d, "cf.obj"))
    dist = cKDTree(sample(mesh, 60000, 0)).query(loaded.triangles_center)[0]
    viol = np.where(dist > 0.004 * np.linalg.norm(np.ptp(mesh.bounds, axis=0)))[0]
    np.save(os.path.join(d, "violation_face_ids.npy"), viol)
    rec = {"id": oid, "removed_volume_frac": frac, "n_cut_faces": int(len(viol)), "color": list(color),
           "n_faces_cf": len(loaded.faces), "n_faces_canon": len(mesh.faces)}
    json.dump(rec, open(os.path.join(d, "record.json"), "w"), indent=1)
    log.append(rec)
    ids.append(oid)
    print(f"{oid}: removed {frac:.1%} of volume, cut faces {len(viol)}", flush=True)

os.makedirs("configs/subsets", exist_ok=True)
open(f"configs/subsets/{args.tag}.txt", "w").write("\n".join(ids) + "\n")
os.makedirs(OUT, exist_ok=True)
json.dump(log, open(os.path.join(OUT, "_build_log.json"), "w"), indent=1)
print(f"\nrepair: built {len(ids)} damaged objects")
