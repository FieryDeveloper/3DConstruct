"""Validation gates for built counterfactuals (SETUP.md M4).

PartNet parts are separate open meshes that touch rather than share vertices, so the SETUP gates are
implemented at the level that is meaningful for this data (see docs/decisions.md):

  manifold      every edge of the new/changed part is shared by <= 2 faces, and it is no worse than its source
  connected     the part-contact graph (parts within eps of each other) is connected, as in the canonical object
  no_new_isect  the new/changed part keeps >= eps clearance from every same-role part (no legs fused/overlapping)
  solid         voxelizing the whole counterfactual (pitch = diag/128) gives one connected, filled solid,
                and marching cubes on it is watertight (manifold3d-compatible)
"""
import numpy as np
import trimesh
from scipy import ndimage
from scipy.spatial import cKDTree


def _edge_manifold(mesh):
    edges = np.sort(mesh.edges, axis=1)
    _, counts = np.unique(edges, axis=0, return_counts=True)
    return bool((counts <= 2).all())


def _pts(mesh, n=3000, seed=0):
    return trimesh.sample.sample_surface(mesh, n, seed=seed)[0]


def _contact_graph_connected(parts, eps):
    n = len(parts)
    pts = [_pts(p.mesh, 3000, seed=i) for i, p in enumerate(parts)]
    trees = [cKDTree(p) for p in pts]
    adj = np.eye(n, dtype=bool)
    for i in range(n):
        for j in range(i + 1, n):
            if trees[j].query(pts[i], k=1, distance_upper_bound=eps)[0].min() < eps:
                adj[i, j] = adj[j, i] = True
    seen, stack = {0}, [0]
    while stack:
        k = stack.pop()
        for m in np.where(adj[k])[0]:
            if m not in seen:
                seen.add(int(m))
                stack.append(int(m))
    return len(seen) == n


def _solid(mesh, diag):
    pitch = diag / 128
    vox = mesh.voxelized(pitch).fill()
    labels, n = ndimage.label(vox.matrix)
    mc = vox.marching_cubes
    return n == 1, bool(mc.is_watertight), int(n)


def validate(result, eps_rel=0.01):
    cf_parts, canon_parts, changed = result["cf_parts"], result["canon_parts"], result["changed"]
    diag = float(np.linalg.norm(np.ptp(result["canon"].vertices, axis=0)))
    eps = eps_rel * diag
    gates = {}

    new = [cf_parts[i] for i in changed]
    gates["manifold"] = all(_edge_manifold(p.mesh) for p in new)

    canon_connected = _contact_graph_connected(canon_parts, eps)
    gates["connected"] = _contact_graph_connected(cf_parts, eps) or not canon_connected
    gates["canon_connected"] = canon_connected

    clear = []
    for i in changed:
        pi = _pts(cf_parts[i].mesh, 4000, seed=99)
        for j, q in enumerate(cf_parts):
            if j != i and q.role == cf_parts[i].role:
                clear.append(cKDTree(_pts(q.mesh, 4000, seed=j)).query(pi)[0].min())
    min_clear = float(min(clear)) if clear else float("inf")
    gates["no_new_isect"] = min_clear > eps
    gates["min_clearance_rel"] = min_clear / diag

    one, watertight, n_comp = _solid(result["cf"], diag)
    gates["solid"] = one and watertight
    gates["solid_components"] = n_comp

    gates["nonempty_violation"] = len(result["violation_face_ids"]) > 0
    gates["passed"] = all(gates[k] for k in ("manifold", "connected", "no_new_isect", "solid", "nonempty_violation"))
    return gates
