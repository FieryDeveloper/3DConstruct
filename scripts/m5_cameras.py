"""M5: camera search per built object, render the V/P/O views (+ canonical control at V), V-vs-O figure."""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.render.camera_search import load_cfg, search_object  # noqa: E402
from src.render.render import render_object  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--ids", default="configs/subsets/pilot_chairs_m4.txt")
ap.add_argument("--built", default="data/built/pilot_chair_5leg")
ap.add_argument("--renders", default="data/renders/pilot_chair_5leg")
ap.add_argument("--fig", default="docs/m5_V_vs_O.png")
args = ap.parse_args()
cfg = load_cfg()

ids = open(args.ids).read().split()
flat = os.path.join(args.renders, "_flat")
os.makedirs(flat, exist_ok=True)
ok_vo, table = 0, []
for oid in ids:
    d = os.path.join(args.built, oid)
    res = search_object(d, cfg)
    pk, c = res["picked"], res["counts"]
    has = {k: pk[k] is not None for k in "VPO"}
    ok_vo += has["V"] and has["O"]
    row = {"id": oid, **{f"n{k}": c[k] for k in "VPO"},
           **{f"{k}_vf": (round(pk[k]["visible_fraction"], 3) if has[k] else None) for k in "VPO"},
           **{f"{k}_pitch": (round(float(np.rad2deg(pk[k]["view"]["pitch"])), 1) if has[k] else None) for k in "VPO"}}
    table.append(row)
    print(row, flush=True)
    # render chosen views: counterfactual in each condition, canonical object at the V camera (control "C")
    jobs = [(k, "cf", pk[k]["view"]) for k in "VPO" if has[k]]
    if has["V"]:
        jobs.append(("C", "canon", pk["V"]["view"]))
    for cond, which, view in jobs:
        out = os.path.join(args.renders, oid, cond)
        if not os.path.exists(os.path.join(out, "000.png")):
            render_object(os.path.join(d, f"{which}.obj"), [view], out, res=cfg["res"], face_ids=(which == "cf"))
        link = os.path.join(flat, f"{oid}_{cond}.png")
        if not os.path.exists(link):
            os.symlink(os.path.abspath(os.path.join(out, "000.png")), link)

json.dump(table, open(os.path.join(args.renders, "_camera_table.json"), "w"), indent=1)
print(f"\nM5: {ok_vo}/{len(ids)} objects have both a V and an O camera; "
      f"P available for {sum(r['P_vf'] is not None for r in table)}/{len(ids)}")

# Figure: V | O for the first 5 objects that have both
rows = [r for r in table if r["V_vf"] is not None and r["O_vf"] is not None][:5]
if not rows:
    print("WARNING: no object has both a V and an O camera; skipping the V-vs-O figure")
    sys.exit(0)
fig = Image.new("RGB", (2 * 320, 340 * len(rows)), "white")
for i, r in enumerate(rows):
    for j, cond in enumerate("VO"):
        im = Image.open(os.path.join(args.renders, r["id"], cond, "000.png")).convert("RGBA").resize((320, 320))
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        fig.paste(Image.alpha_composite(bg, im).convert("RGB"), (j * 320, 340 * i + 20))
        ImageDraw.Draw(fig).text((j * 320 + 4, 340 * i + 4),
                                 f"{r['id']} {cond}: violation visible={r[cond + '_vf']:.2f} pitch={r[cond + '_pitch']}",
                                 fill="black")
os.makedirs("docs", exist_ok=True)
fig.save(args.fig)
print("wrote", args.fig)
