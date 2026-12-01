"""Re-shoot O for removed / shortened parts at a camera where the missing part is truly hidden.

  python scripts/render_true_o.py --tag table_3leg

Reads results/region2/removal_visibility_<tag>_all.json (check_removal_visibility.py --all). Per object, picks the
candidate with vis_canon <= 0.05 (the typical object's part would be <= 5 % visible) and silhouette coverage above
the set's floor, preferring pitch near 20 deg. Renders cf (O) and canon (C, the control) from it to
data/renders/<tag>_o2/_flat/<oid>_{O,C}.png and writes data/renders/<tag>_o2_table.json.
Generate with m6_generate.py --tag <tag>_o2; score with score_region.py --tag <tag>_o2 --built data/built/<tag>.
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
ap.add_argument("--max_vis", type=float, default=0.05)
args = ap.parse_args()
cfg = load_cfg()
built = f"data/built/{args.tag}"
rows = json.load(open(f"results/region2/removal_visibility_{args.tag}_all.json"))
tag = f"{args.tag}_o2"
flat = os.path.join("data/renders", tag, "_flat")
os.makedirs(flat, exist_ok=True)
table = []
for oid in sorted({r["id"] for r in rows}):
    cams = json.load(open(os.path.join(built, oid, "cameras.json")))
    floor = cams["counts"]["coverage_floor"]
    ref = cams["picked"]["V"]["view"] if cams["picked"].get("V") else next(v["view"] for v in cams["picked"].values() if v)
    ok = [(r, cams["all"][int(r["cam"][1:])]) for r in rows
          if r["id"] == oid and r["cam"].startswith("c") and r["vis_canon"] <= args.max_vis]
    ok = [(r, a) for r, a in ok if a["cov"] >= floor]
    if not ok:
        print(oid, "no hidden camera", flush=True)
        continue
    r, a = min(ok, key=lambda x: abs(x[1]["pitch"] - np.deg2rad(20)))
    view = {**ref, "yaw": a["yaw"], "pitch": a["pitch"]}
    for cond, mesh in (("O", "cf.obj"), ("C", "canon.obj")):
        out = os.path.join("data/renders", tag, oid, cond)
        if not os.path.exists(os.path.join(out, "000.png")):
            render_object(os.path.join(built, oid, mesh), [view], out, res=cfg["res"], face_ids=False)
        link = os.path.join(flat, f"{oid}_{cond}.png")
        if not os.path.exists(link):
            os.symlink(os.path.abspath(os.path.join(out, "000.png")), link)
    table.append({"id": oid, "cam": r["cam"], "yaw": a["yaw"], "pitch": a["pitch"], "vis_canon": r["vis_canon"],
                  "vis_space": r["vis_space"], "vf_search": r["vf_search"]})
    print(oid, r["cam"], round(np.rad2deg(a["pitch"]), 1), round(r["vis_canon"], 3), flush=True)
json.dump(table, open(f"data/renders/{tag}_table.json", "w"), indent=1)
print(f"{args.tag}: {len(table)} objects with a hidden camera")
