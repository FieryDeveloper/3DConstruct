"""24-pose canonical alignment (6 axis choices x 4 up-rotations), optional ICP refinement (SETUP.md M1)."""
import itertools

import numpy as np
import trimesh
from scipy.spatial import cKDTree

from .chamfer import chamfer_fscore


def cube_rotations():
    """The 24 proper rotations mapping the axis-aligned cube to itself (signed permutation matrices, det=+1)."""
    rots = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            R = np.zeros((3, 3))
            for i, (j, s) in enumerate(zip(perm, signs)):
                R[i, j] = s
            if np.isclose(np.linalg.det(R), 1.0):
                rots.append(R)
    assert len(rots) == 24
    return rots


def _chamfer(a, b):
    return cKDTree(b).query(a)[0].mean() + cKDTree(a).query(b)[0].mean()


def align(pred_pts, gt_pts, icp=False, n_search=10_000, seed=0):
    """Return (4x4 transform, search chamfer) that best maps pred_pts onto gt_pts.

    Searches the 24 cube rotations on a subsample; with icp=True each candidate is refined by
    rigid ICP (no scale) before comparison.
    """
    rng = np.random.default_rng(seed)
    ps = pred_pts[rng.choice(len(pred_pts), min(n_search, len(pred_pts)), replace=False)]
    gs = gt_pts[rng.choice(len(gt_pts), min(n_search, len(gt_pts)), replace=False)]
    best = (None, np.inf)
    for R in cube_rotations():
        T = np.eye(4)
        T[:3, :3] = R
        if icp:
            T, _, _ = trimesh.registration.icp(ps, gs, initial=T, threshold=1e-6, max_iterations=30, scale=False)
        cd = _chamfer(trimesh.transform_points(ps, T), gs)
        if cd < best[1]:
            best = (T, cd)
    return best


def aligned_metrics(pred_pts, gt_pts, icp=False, **kw):
    T, _ = align(pred_pts, gt_pts, icp=icp)
    m = chamfer_fscore(trimesh.transform_points(pred_pts, T), gt_pts, **kw)
    m["transform"] = T.tolist()
    return m
