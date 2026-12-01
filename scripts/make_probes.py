"""Calibration probes for the region scores: known-good and known-bad fake "outputs" for every object of a set.

  python scripts/make_probes.py --tag bottle_2neck [--built data/built/bottle_2neck]

Writes data/outputs/<probe>_<tag>_probe/s0/<oid>_V.glb; score with
  score_region.py --tag <tag>_probe --built <built> --sil
Probes (all except sphere/box get a random pose: any of 24 cube rotations, a further tilt up to 15 deg,
scale 0.5-2x, random shift, i.e. harder than a real output):
  goodpose  edited object                 -> should score ~1
  goodnoise edited object + vertex noise (sd 1% of size) -> ~1
  typical   typical object                -> ~0
  other     edited version of a DIFFERENT object in the set -> low (unrelated shape)
  sphere    unit sphere                    -> low (nothing like the object)
  box       bounding box of the typical object -> low
"""
import argparse
import os
import sys

import numpy as np
import trimesh
from scipy.spatial.transform import Rotation

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.metrics.align import cube_rotations  # noqa: E402
from src.metrics.pdr import load_pair  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--built", default=None)
args = ap.parse_args()
built = args.built or f"data/built/{args.tag}"
oids = sorted(d for d in os.listdir(built) if os.path.exists(os.path.join(built, d, "cf.obj")))
R24 = cube_rotations()


def posed(m, rng):
    m = m.copy()
    T = np.eye(4)
    T[:3, :3] = Rotation.from_rotvec(rng.normal(size=3) * np.deg2rad(15) / np.sqrt(3)).as_matrix() @ R24[rng.integers(24)]
    T[:3, :3] *= rng.uniform(0.5, 2.0)
    T[:3, 3] = rng.normal(size=3)
    return m.apply_transform(T)


for i, oid in enumerate(oids):
    rng = np.random.default_rng(i)
    cf, canon, _ = load_pair(os.path.join(built, oid))
    noisy = cf.copy()
    noisy.vertices = noisy.vertices + rng.normal(size=noisy.vertices.shape) * 0.01 * np.ptp(cf.bounds, 0).max()
    probes = {"goodpose": posed(cf, rng), "goodnoise": posed(noisy, rng), "typical": posed(canon, rng),
              "other": posed(load_pair(os.path.join(built, oids[(i + 1) % len(oids)]))[0], rng),
              "sphere": trimesh.creation.icosphere(4), "box": trimesh.creation.box(bounds=canon.bounds)}
    for name, m in probes.items():
        d = f"data/outputs/{name}_{args.tag}_probe/s0"
        os.makedirs(d, exist_ok=True)
        m.export(os.path.join(d, f"{oid}_V.glb"))
print(f"{args.tag}: probes for {len(oids)} objects")
