"""Prior Dominance Ratio and violation-region evidence (README 4.2).

  PDR = CD(M_hat, M_cf) / [CD(M_hat, M_cf) + CD(M_hat, M_canon)]      (0 = follows the image, 1 = the prior)

Each CD uses its own 24-pose + ICP alignment, as the README's mandatory preprocessing prescribes. Because
M_cf and M_canon differ only in the violation region, whole-object CDs are close, so we also report a
localized readout: violation recall@tau = fraction of points sampled on M_cf's violation faces that have an
output point within tau (unit-bbox units), after aligning the output to the shared (canonical) geometry.
"""
import numpy as np
import trimesh
from scipy.spatial import cKDTree

from .align import align
from .chamfer import chamfer_fscore, load_mesh, sample


def _normalizer(mesh):
    lo, hi = mesh.bounds
    s = 1.0 / (hi - lo).max()
    T = np.eye(4)
    T[:3, :3] *= s
    T[:3, 3] = -(lo + hi) / 2 * s
    return T


def pdr_metrics(pred_mesh, cf_mesh, canon_mesh, violation_face_ids, n=30_000, taus=(0.02, 0.05), icp=True, seed=0):
    # Ground truths share one normalization (the canonical object's), so their common geometry coincides exactly.
    Tn = _normalizer(canon_mesh)
    cf, canon = cf_mesh.copy(), canon_mesh.copy()
    cf.apply_transform(Tn)
    canon.apply_transform(Tn)
    pred = pred_mesh.copy()
    pred.apply_transform(_normalizer(pred))

    P = sample(pred, n, seed)
    C = sample(cf, n, seed + 1)
    K = sample(canon, n, seed + 2)

    T_cf, _ = align(P, C, icp=icp)
    T_k, _ = align(P, K, icp=icp)
    m_cf = chamfer_fscore(trimesh.transform_points(P, T_cf), C)
    m_k = chamfer_fscore(trimesh.transform_points(P, T_k), K)
    cd_cf, cd_k = m_cf["chamfer"], m_k["chamfer"]

    viol = cf.submesh([np.asarray(violation_face_ids)], append=True)
    Vp = sample(viol, 4000, seed + 3)
    d = cKDTree(trimesh.transform_points(P, T_k)).query(Vp)[0]
    out = {"cd_cf": cd_cf, "cd_canon": cd_k, "pdr": cd_cf / (cd_cf + cd_k),
           "fscore_cf@0.01": m_cf["fscore@0.01"], "fscore_canon@0.01": m_k["fscore@0.01"]}
    for t in taus:
        out[f"viol_recall@{t}"] = float((d < t).mean())
    return out


def pdr_from_paths(pred_path, obj_dir, **kw):
    import os
    return pdr_metrics(load_mesh(pred_path), load_mesh(os.path.join(obj_dir, "cf.obj")),
                       load_mesh(os.path.join(obj_dir, "canon.obj")),
                       np.load(os.path.join(obj_dir, "violation_face_ids.npy")), **kw)
