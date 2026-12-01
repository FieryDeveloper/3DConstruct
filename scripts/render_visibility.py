"""Visibility sweep: render the edited object (cf.obj) from saved candidate cameras at set visible fractions.

  python scripts/render_visibility.py --tag bottle_2neck --ids configs/ablation/bottle_2neck.txt

For each level L in LEVELS, picks the candidate camera (data/built/<tag>/<oid>/cameras.json "all", 200 per object)
whose visible fraction of the edited part is closest to L (within 0.07), preferring pitches near the V camera.
Writes data/renders/<tag>_vis<L*100>/_flat/<oid>_V.png and data/renders/<tag>_vis_table.json.
Generate with m6_generate.py --tag <tag>_vis<NN>; score with score_region.py --tag <tag>_vis<NN> --built data/built/<tag>.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.render.camera_search import load_cfg  # noqa: E402
from src.render.render import render_object  # noqa: E402

LEVELS = (0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.0)
ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--ids", required=True)
args = ap.parse_args()
cfg = load_cfg()
built = f"data/built/{args.tag}"
table = []
for oid in open(args.ids).read().split():
    cams = json.load(open(os.path.join(built, oid, "cameras.json")))
    if not cams["picked"].get("V"):
        print(oid, "no V camera, skipped", flush=True)
        continue
    ref = cams["picked"]["V"]["view"]
    for L in LEVELS:
        c = min(cams["all"], key=lambda a: abs(a["vf"] - L) + 0.1 * abs(a["pitch"] - ref["pitch"]))
        if abs(c["vf"] - L) > 0.07:
            continue
        view = {**ref, "yaw": c["yaw"], "pitch": c["pitch"]}
        tag = f"{args.tag}_vis{int(round(L * 100)):03d}"
        out = os.path.join("data/renders", tag, oid, "V")
        if not os.path.exists(os.path.join(out, "000.png")):
            render_object(os.path.join(built, oid, "cf.obj"), [view], out, res=cfg["res"], face_ids=False)  # face-id maps need a GPU
        flat = os.path.join("data/renders", tag, "_flat")
        os.makedirs(flat, exist_ok=True)
        link = os.path.join(flat, f"{oid}_V.png")
        if not os.path.exists(link):
            os.symlink(os.path.abspath(os.path.join(out, "000.png")), link)
        table.append({"id": oid, "level": L, "vf": c["vf"], "yaw": c["yaw"], "pitch": c["pitch"]})
        print(oid, L, round(c["vf"], 3), flush=True)
json.dump(table, open(f"data/renders/{args.tag}_vis_table.json", "w"), indent=1)
print(f"{args.tag}: {len(table)} renders")
