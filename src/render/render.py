"""Production render harness (SETUP.md M3).

For each object and view list, runs TRELLIS's Blender script headless (RGBA + depth + camera JSON), then
rasterizes the same mesh with the same cameras to write a per-view face-index buffer.

Output per object: <out>/<name>/{000.png, 000_depth.png, 000_faceid.npz, ..., transforms.json}
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from src.metrics.chamfer import load_mesh  # noqa: E402
from src.render.cameras import make_view  # noqa: E402

BLENDER = os.environ.get("CS_BLENDER", "/playpen/guam/tools/blender-3.0.1-linux-x64/blender")
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender_script.py")


def render_mesh_to_frame(mesh, transforms):
    """Apply Blender's normalize_scene (scale then offset, both recorded in transforms.json) to a trimesh."""
    m = mesh.copy()
    m.apply_scale(transforms["scale"])
    m.apply_translation(transforms["offset"])
    return m


def render_object(mesh_path, views, out_dir, res=512, face_ids=True):
    os.makedirs(out_dir, exist_ok=True)
    cmd = [BLENDER, "-b", "-t", os.environ.get("CS_BLENDER_THREADS", "8"), "-P", SCRIPT, "--",
           "--views", json.dumps(views), "--object", os.path.abspath(mesh_path),
           "--output_folder", os.path.abspath(out_dir), "--resolution", str(res)]
    log_path = os.path.join(out_dir, "blender.log")
    with open(log_path, "w") as log:
        rc = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode
    if rc != 0 or not os.path.exists(os.path.join(out_dir, "transforms.json")):
        tail = open(log_path).read()[-3000:]
        raise RuntimeError(f"Blender failed (rc={rc}) for {mesh_path}; log tail:\n{tail}")
    with open(os.path.join(out_dir, "transforms.json")) as f:
        tf = json.load(f)
    if face_ids:
        from PIL import Image

        from src.render.visibility import rasterize
        mesh = render_mesh_to_frame(load_mesh(mesh_path), tf)
        ious = []
        for i, view in enumerate(views):
            fid, depth = rasterize(mesh, view, res)
            np.savez_compressed(os.path.join(out_dir, f"{i:03d}_faceid.npz"), face_id=fid.astype(np.int32),
                                depth=depth.astype(np.float32))
            # Camera-convention check: Blender's alpha must coincide with our rasterized silhouette.
            alpha = np.asarray(Image.open(os.path.join(out_dir, f"{i:03d}.png")))[..., 3] > 127
            ious.append(float((alpha & (fid >= 0)).sum() / max(1, (alpha | (fid >= 0)).sum())))
        tf["silhouette_iou"] = ious
        with open(os.path.join(out_dir, "transforms.json"), "w") as f:
            json.dump(tf, f, indent=1)
    return tf


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True, help="text file of GSO ids")
    ap.add_argument("--gso-root", default="data/raw/gso")
    ap.add_argument("--out", required=True)
    ap.add_argument("--yaw", type=float, default=45.0)
    ap.add_argument("--pitch", type=float, default=20.0)
    ap.add_argument("--fov", type=float, default=40.0)
    ap.add_argument("--res", type=int, default=512)
    args = ap.parse_args()
    views = [make_view(args.yaw, args.pitch, args.fov)]
    flat = os.path.join(args.out, "_flat")  # <id>.png copies for model runners
    os.makedirs(flat, exist_ok=True)
    for oid in open(args.ids).read().split():
        d = os.path.join(args.out, oid)
        if not os.path.exists(os.path.join(d, "000_faceid.npz")):
            render_object(os.path.join(args.gso_root, oid, "meshes", "model.obj"), views, d, args.res)
        link = os.path.join(flat, f"{oid}.png")
        if not os.path.exists(link):
            os.symlink(os.path.abspath(os.path.join(d, "000.png")), link)
        iou = json.load(open(os.path.join(d, "transforms.json"))).get("silhouette_iou", [float("nan")])
        print(f"rendered {oid} silhouette_iou={np.mean(iou):.4f}", flush=True)
