"""M1: Chamfer / F-score of a model's outputs vs GSO ground truth on a frozen subset."""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.metrics.align import aligned_metrics  # noqa: E402
from src.metrics.chamfer import chamfer_fscore, load_mesh, normalize, sample  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--ids", default="configs/subsets/gso_val50.txt")
ap.add_argument("--pred-dir", default=None)
ap.add_argument("--out", default=None)
ap.add_argument("--suffix", default=".glb", help="e.g. _raw.ply for un-postprocessed TRELLIS meshes")
args = ap.parse_args()
pred_dir = args.pred_dir or f"data/outputs/{args.model}_val50"
tag = args.model + ("" if args.suffix == ".glb" else args.suffix.split(".")[0])
out = args.out or f"data/outputs/metrics_{tag}_val50.json"

rows = []
for oid in open(args.ids).read().split():
    pred_path = os.path.join(pred_dir, f"{oid}{args.suffix}")
    if not os.path.exists(pred_path):
        print("MISSING", oid, flush=True)
        continue
    gt_pts = sample(normalize(load_mesh(f"data/raw/gso/{oid}/meshes/model.obj")), 50_000, seed=0)
    pred_pts = sample(normalize(load_mesh(pred_path)), 50_000, seed=0)
    row = {"id": oid, "raw": chamfer_fscore(pred_pts, gt_pts)}
    for key, icp in (("align24", False), ("align24_icp", True)):
        m = aligned_metrics(pred_pts, gt_pts, icp=icp)
        m.pop("transform")
        row[key] = m
    rows.append(row)
    print(oid, {k: round(v["chamfer"], 4) for k, v in row.items() if k != "id"}, flush=True)

summary = {"model": tag, "n": len(rows)}
for key in ("raw", "align24", "align24_icp"):
    for metric in ("chamfer", "fscore@0.01", "fscore@0.05"):
        vals = np.array([r[key][metric] for r in rows])
        summary[f"{key}/{metric}"] = {"mean": float(vals.mean()), "std": float(vals.std())}
json.dump({"summary": summary, "rows": rows}, open(out, "w"), indent=1)
print(json.dumps(summary, indent=1))
