"""Normalization, point sampling, symmetric Chamfer distance and F-score (SETUP.md M1)."""
import numpy as np
import trimesh
from scipy.spatial import cKDTree


def load_mesh(path):
    """Load any mesh file as a single Trimesh (scene geometry concatenated, world transforms applied)."""
    m = trimesh.load(path, force="mesh", process=False)
    return trimesh.Trimesh(vertices=np.asarray(m.vertices, dtype=np.float64), faces=np.asarray(m.faces), process=False)


def normalize(mesh):
    """Centre the bounding box at the origin and scale its longest side to 1."""
    m = mesh.copy()
    lo, hi = m.bounds
    m.apply_translation(-(lo + hi) / 2)
    m.apply_scale(1.0 / (hi - lo).max())
    return m


def sample(mesh, n=50_000, seed=0):
    pts, _ = trimesh.sample.sample_surface(mesh, n, seed=seed)
    return np.asarray(pts)


def chamfer_fscore(pred_pts, gt_pts, taus=(0.01, 0.05), diag=None):
    """Symmetric Chamfer (mean L2 distance each way, summed) and F-score at tau * bbox diagonal of GT."""
    d_pg, _ = cKDTree(gt_pts).query(pred_pts)
    d_gp, _ = cKDTree(pred_pts).query(gt_pts)
    if diag is None:
        diag = np.linalg.norm(gt_pts.max(0) - gt_pts.min(0))
    out = {"chamfer": float(d_pg.mean() + d_gp.mean())}
    for tau in taus:
        t = tau * diag
        p, r = (d_pg < t).mean(), (d_gp < t).mean()
        out[f"fscore@{tau}"] = float(2 * p * r / (p + r)) if p + r > 0 else 0.0
    return out
