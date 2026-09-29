"""M1 acceptance: a GSO mesh under a random known 24-pose rotation is recovered with Chamfer ~ 0."""
import glob
import os

import numpy as np
import pytest
import trimesh

from src.metrics.align import aligned_metrics, cube_rotations
from src.metrics.chamfer import chamfer_fscore, load_mesh, normalize, sample

GSO = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "..", "data", "raw", "gso", "*", "meshes", "model.obj")))


def test_24_unique_rotations():
    rots = cube_rotations()
    assert len({tuple(np.round(R).astype(int).ravel()) for R in rots}) == 24


@pytest.mark.skipif(not GSO, reason="GSO not downloaded")
@pytest.mark.parametrize("seed", range(5))
def test_alignment_recovers_known_rotation(seed):
    rng = np.random.default_rng(seed)
    gt = normalize(load_mesh(GSO[seed % len(GSO)]))
    gt_pts = sample(gt, 20_000, seed=1)
    R = cube_rotations()[rng.integers(24)]
    rotated = gt.copy()
    T = np.eye(4)
    T[:3, :3] = R
    rotated.apply_transform(T)
    pred_pts = sample(normalize(rotated), 20_000, seed=2)

    unaligned = chamfer_fscore(pred_pts, gt_pts)["chamfer"]
    m = aligned_metrics(pred_pts, gt_pts)
    print(f"{os.path.basename(os.path.dirname(os.path.dirname(GSO[seed % len(GSO)])))}: "
          f"unaligned CD={unaligned:.4f} aligned CD={m['chamfer']:.4f} F@0.01={m['fscore@0.01']:.3f}")
    # Residual is only surface-sampling noise between two independent 20k-point samples.
    assert m["chamfer"] < 0.02
    assert m["fscore@0.05"] > 0.99
