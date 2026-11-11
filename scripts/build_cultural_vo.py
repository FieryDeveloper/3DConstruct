"""Build the cultural set in the standard built-object layout so m5_cameras / m6_generate / m6_eval run on it.

data/built/cultural/<name>/{cf.obj, cf.mtl, canon.obj, canon.mtl, violation_face_ids.npy, record.json}
configs/subsets/cultural.txt
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.build.cultural_objects import OBJECTS, feature_face_ids, merged, write_obj_multi  # noqa: E402
from src.metrics.chamfer import load_mesh  # noqa: E402

OUT = "data/built/cultural"
ids = []
for name, (fn, desc, readout) in OBJECTS.items():
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    cf, canon = fn()
    write_obj_multi(cf, os.path.join(d, "cf.obj"))
    write_obj_multi(canon, os.path.join(d, "canon.obj"))
    loaded = load_mesh(os.path.join(d, "cf.obj"))
    viol = feature_face_ids(name, cf, loaded)
    np.save(os.path.join(d, "violation_face_ids.npy"), viol)
    rec = {"id": name, "description": desc, "readout": readout, "n_faces_cf": len(loaded.faces),
           "n_faces_canon": len(merged(canon).faces), "n_feature_faces": int(len(viol)),
           "feature_area_frac": float(loaded.area_faces[viol].sum() / loaded.area)}
    json.dump(rec, open(os.path.join(d, "record.json"), "w"), indent=1)
    print(f"{name:14s} faces={len(loaded.faces):6d} feature faces={len(viol):5d} ({rec['feature_area_frac']:.1%} of area)")
    ids.append(name)
os.makedirs("configs/subsets", exist_ok=True)
open("configs/subsets/cultural.txt", "w").write("\n".join(ids) + "\n")
print(f"built {len(ids)} cultural objects")
