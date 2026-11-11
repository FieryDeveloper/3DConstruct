"""Prior Dominance Ratio and region-level evidence metrics (README 4.2).

  PDR = CD(M_hat, M_cf) / [CD(M_hat, M_cf) + CD(M_hat, M_canon)]      (0 = follows the image, 1 = the prior)

Each reference is normalized to the unit bounding box on its own and the output is aligned to each with its
own 24-pose + ICP search, as the README's mandatory preprocessing prescribes. Because PDR is a whole-object
ratio it is also reported *normalized*: 0 = the output is a perfect copy of M_cf, 1 = a perfect copy of
M_canon (see reference_pdrs).

Region metrics, which answer "what happened to the part that differs":
  cf_only    surface of M_cf that is absent from M_canon   -> evidence_recall@tau  (did the output keep it?)
  canon_only surface of M_canon that is absent from M_cf   -> prior_fill@tau       (did the output add it back?)
Both regions come from the ground-truth pair alone (points farther than `tol` from the other mesh), so they
work for any violation: added parts (cf_only), removed parts (canon_only) or changed parts (both).
The legacy violation recall (points on `violation_face_ids`, output aligned to M_canon) is kept for continuity.
"""
import os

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


def diff_regions(cf_mesh, canon_mesh, rel_tol=0.015, n=40_000, seed=0):
    """World-frame points on cf that are far from canon (cf_only) and on canon that are far from cf (canon_only)."""
    tol = rel_tol * float(np.ptp(canon_mesh.bounds, axis=0).max())
    C = sample(cf_mesh, n, seed + 11)
    K = sample(canon_mesh, n, seed + 12)
    cf_only = C[cKDTree(K).query(C)[0] > tol]
    canon_only = K[cKDTree(C).query(K)[0] > tol]
    return cf_only, canon_only


def pdr_metrics(pred_mesh, cf_mesh, canon_mesh, violation_face_ids=None, n=30_000, taus=(0.02, 0.05), icp=True,
                seed=0, return_points=False):
    Tc, Tk = _normalizer(cf_mesh), _normalizer(canon_mesh)
    cf, canon, pred = cf_mesh.copy(), canon_mesh.copy(), pred_mesh.copy()
    cf.apply_transform(Tc)
    canon.apply_transform(Tk)
    pred.apply_transform(_normalizer(pred))

    P = sample(pred, n, seed)
    C = sample(cf, n, seed + 1)
    K = sample(canon, n, seed + 2)
    T_cf, _ = align(P, C, icp=icp)
    T_k, _ = align(P, K, icp=icp)
    P_cf = trimesh.transform_points(P, T_cf)
    P_k = trimesh.transform_points(P, T_k)
    m_cf = chamfer_fscore(P_cf, C)
    m_k = chamfer_fscore(P_k, K)
    cd_cf, cd_k = m_cf["chamfer"], m_k["chamfer"]
    out = {"cd_cf": cd_cf, "cd_canon": cd_k, "pdr": cd_cf / (cd_cf + cd_k),
           "fscore_cf@0.01": m_cf["fscore@0.01"], "fscore_canon@0.01": m_k["fscore@0.01"]}

    # region metrics
    cf_only, canon_only = diff_regions(cf_mesh, canon_mesh, seed=seed)
    out["n_cf_only"], out["n_canon_only"] = int(len(cf_only)), int(len(canon_only))
    tree_cf, tree_k = cKDTree(P_cf), cKDTree(P_k)
    for t in taus:
        if len(cf_only):
            d = tree_cf.query(trimesh.transform_points(cf_only, Tc))[0]
            out[f"evidence_recall@{t}"] = float((d < t).mean())
        if len(canon_only):
            d = tree_k.query(trimesh.transform_points(canon_only, Tk))[0]
            out[f"prior_fill@{t}"] = float((d < t).mean())

    # legacy: violation faces of M_cf, output aligned to M_canon, both in M_canon's normalization
    if violation_face_ids is not None and len(violation_face_ids):
        cf_in_k = cf_mesh.copy()
        cf_in_k.apply_transform(Tk)
        Vp = sample(cf_in_k.submesh([np.asarray(violation_face_ids)], append=True), 4000, seed + 3)
        d = tree_k.query(Vp)[0]
        for t in taus:
            out[f"viol_recall@{t}"] = float((d < t).mean())
    if return_points:
        rng = np.random.default_rng(seed)
        out["_pts_canon_frame"] = P_k[rng.choice(len(P_k), 5000, replace=False)].astype(np.float32)
    return out


def reference_pdrs(cf_mesh, canon_mesh, **kw):
    """PDR of a perfect copy of M_cf and of M_canon: the floor and ceiling of the scale for this object pair."""
    return {"pdr_perfect_copy": pdr_metrics(cf_mesh, cf_mesh, canon_mesh, **kw)["pdr"],
            "pdr_prior_copy": pdr_metrics(canon_mesh, cf_mesh, canon_mesh, **kw)["pdr"]}


def normalized_pdr(pdr, ref):
    lo, hi = ref["pdr_perfect_copy"], ref["pdr_prior_copy"]
    return float((pdr - lo) / (hi - lo)) if hi > lo else float("nan")


def load_pair(obj_dir):
    cf = load_mesh(os.path.join(obj_dir, "cf.obj"))
    canon = load_mesh(os.path.join(obj_dir, "canon.obj"))
    vp = os.path.join(obj_dir, "violation_face_ids.npy")
    viol = np.load(vp) if os.path.exists(vp) else None
    return cf, canon, viol


def pdr_from_paths(pred_path, obj_dir, **kw):
    cf, canon, viol = load_pair(obj_dir)
    return pdr_metrics(load_mesh(pred_path), cf, canon, viol, **kw)
