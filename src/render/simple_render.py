"""Temporary M0 renderer (pyrender, headless EGL). Replaced by the Blender harness in M3."""
import argparse
import json
import os

os.environ.setdefault("PYOPENGL_PLATFORM", "egl")

import numpy as np
import pyrender
import trimesh
from PIL import Image


def look_at(eye, target=np.zeros(3), up=np.array([0.0, 0.0, 1.0])):
    f = target - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r, u, -f, eye
    return m


def load_normalized(path):
    scene = trimesh.load(path, force="scene")
    lo, hi = scene.bounds
    scene.apply_translation(-(lo + hi) / 2)
    scene.apply_scale(1.0 / (hi - lo).max())
    return scene


def render(mesh_path, out_path, res=512, fov_deg=40.0, azim=45.0, elev=20.0, radius=2.0):
    tm_scene = load_normalized(mesh_path)
    scene = pyrender.Scene(bg_color=[0, 0, 0, 0], ambient_light=[0.35, 0.35, 0.35])
    for geom in tm_scene.dump():
        scene.add(pyrender.Mesh.from_trimesh(geom))
    a, e = np.deg2rad(azim), np.deg2rad(elev)
    eye = radius * np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    pose = look_at(eye)
    scene.add(pyrender.PerspectiveCamera(yfov=np.deg2rad(fov_deg)), pose=pose)
    scene.add(pyrender.DirectionalLight(intensity=3.0), pose=pose)
    r = pyrender.OffscreenRenderer(res, res)
    color, depth = r.render(scene, flags=pyrender.RenderFlags.RGBA)
    r.delete()
    color = color.copy()
    color[..., 3] = np.where(depth > 0, 255, 0).astype(np.uint8)
    Image.fromarray(color).save(out_path)
    with open(out_path.replace(".png", ".json"), "w") as f:
        json.dump({"azim": azim, "elev": elev, "radius": radius, "fov_deg": fov_deg, "res": res}, f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True, help="text file of GSO ids")
    ap.add_argument("--gso-root", default="data/raw/gso")
    ap.add_argument("--out", default="data/renders/m0_gso")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for oid in open(args.ids).read().split():
        render(os.path.join(args.gso_root, oid, "meshes", "model.obj"), os.path.join(args.out, f"{oid}.png"))
        print("rendered", oid, flush=True)
