"""Build a procedural eyeglasses set in the standard built layout (like build_cultural_vo.py).

  python scripts/build_eyeglasses.py --tag eyeglasses_3lens --n 20
  python scripts/build_eyeglasses.py --tag eyeglasses_1lens --n 20

data/built/<tag>/<tag>_<k>/{cf.obj, cf.mtl, canon.obj, canon.mtl, violation_face_ids.npy, record.json}
configs/subsets/<tag>.txt
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.build.cultural_objects import merged, write_obj_multi  # noqa: E402
from src.build.eyeglasses import EDITS, violation_face_ids  # noqa: E402
from src.metrics.chamfer import load_mesh  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True, choices=sorted(EDITS))
ap.add_argument("--n", type=int, default=20)
ap.add_argument("--out", default="data/built")
args = ap.parse_args()
fn, desc, readout = EDITS[args.tag]
ids = []
for k in range(args.n):
    oid = f"{args.tag}_{k:02d}"
    d = os.path.join(args.out, args.tag, oid)
    os.makedirs(d, exist_ok=True)
    cf, canon = fn(k)
    write_obj_multi(cf, os.path.join(d, "cf.obj"))
    write_obj_multi(canon, os.path.join(d, "canon.obj"))
    loaded = load_mesh(os.path.join(d, "cf.obj"))
    viol = violation_face_ids(cf, canon, loaded)
    np.save(os.path.join(d, "violation_face_ids.npy"), viol)
    rec = {"id": oid, "description": desc, "readout": readout, "seed": k, "n_faces_cf": len(loaded.faces),
           "n_faces_canon": len(merged(canon).faces), "n_feature_faces": int(len(viol)),
           "feature_area_frac": float(loaded.area_faces[viol].sum() / loaded.area)}
    json.dump(rec, open(os.path.join(d, "record.json"), "w"), indent=1)
    print(f"{oid} faces={len(loaded.faces):6d} feature faces={len(viol):5d} ({rec['feature_area_frac']:.1%} of area)", flush=True)
    ids.append(oid)
os.makedirs("configs/subsets", exist_ok=True)
open(f"configs/subsets/{args.tag}.txt", "w").write("\n".join(ids) + "\n")
print(f"\n{args.tag}: built {len(ids)} objects")
