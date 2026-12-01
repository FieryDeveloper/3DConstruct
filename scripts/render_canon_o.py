"""Removal control: render the TYPICAL object (canon.obj) from each object's hiding (O) camera.

  python scripts/render_canon_o.py --tag chair_3leg

Reads the O camera saved by m5_cameras.py (data/built/<tag>/<oid>/cameras.json), checks the O pitch matches
data/renders/<tag>/_camera_table.json, and writes data/renders/<tag>_co/_flat/<oid>_C.png.
Generating on that folder with --tag <tag>_co and scoring with score_region.py --tag <tag>_co --built data/built/<tag>
gives "C" = typical object seen from the O camera.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.render.camera_search import load_cfg  # noqa: E402
from src.render.render import render_object  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
args = ap.parse_args()
cfg = load_cfg()
built, out_root = f"data/built/{args.tag}", f"data/renders/{args.tag}_co"
flat = os.path.join(out_root, "_flat")
os.makedirs(flat, exist_ok=True)
table = {r["id"]: r for r in json.load(open(f"data/renders/{args.tag}/_camera_table.json"))}
n = 0
for oid in open(f"configs/subsets/{args.tag}.txt").read().split():
    if table.get(oid, {}).get("O_pitch") is None:
        continue
    o = json.load(open(os.path.join(built, oid, "cameras.json")))["picked"]["O"]  # saved by m5's search_object
    pitch = round(float(np.rad2deg(o["view"]["pitch"])), 1)
    assert abs(pitch - table[oid]["O_pitch"]) < 0.11, (oid, pitch, table[oid]["O_pitch"])
    out = os.path.join(out_root, oid, "C")
    if not os.path.exists(os.path.join(out, "000.png")):
        render_object(os.path.join(built, oid, "canon.obj"), [o["view"]], out, res=cfg["res"], face_ids=False)
    link = os.path.join(flat, f"{oid}_C.png")
    if not os.path.exists(link):
        os.symlink(os.path.abspath(os.path.join(out, "000.png")), link)
    n += 1
    print(oid, "O pitch", pitch, flush=True)
print(f"{args.tag}: rendered typical object at O camera for {n} objects")
