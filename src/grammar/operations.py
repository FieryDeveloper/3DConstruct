"""Whitelisted part operations. Every counterfactual mesh is produced by these deterministic functions only.

An assembly is a list of Part; each op returns (new_assembly, new_or_changed_part_indices).
Coordinates are Z-up (see build_object.py).
"""
from dataclasses import dataclass, replace

import numpy as np
import trimesh


@dataclass
class Part:
    role: str          # normalized part role, e.g. "leg", "seat"
    node_id: int       # PartNet node id (-1 for synthesized parts)
    mesh: trimesh.Trimesh
    source: str = "original"   # "original" | "duplicate" | "primitive" | "modified"


def _pick(assembly, role, index):
    idx = [i for i, p in enumerate(assembly) if p.role == role]
    if not idx:
        raise ValueError(f"no part with role {role!r}")
    return idx[index % len(idx)], idx


def _floor_center(mesh):
    lo, hi = mesh.bounds
    return np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])


def adjacent_pairs(assembly, role):
    """Pairs of same-role parts that are neighbours around their common centroid (angular order in the XY plane)."""
    _, idx = _pick(assembly, role, 0)
    c = np.array([_floor_center(assembly[i].mesh)[:2] for i in idx])
    ang = np.arctan2(*(c - c.mean(0)).T[::-1])
    order = [idx[k] for k in np.argsort(ang)]
    return [(order[k], order[(k + 1) % len(order)]) for k in range(len(order))]


def duplicate_part(assembly, role, placement="midpoint_of_adjacent_pair", pair=0, index=0, offset=None):
    """Copy a part. placement='midpoint_of_adjacent_pair' puts the copy halfway between two neighbouring parts."""
    if placement == "midpoint_of_adjacent_pair":
        pairs = adjacent_pairs(assembly, role)
        a, b = pairs[pair % len(pairs)]
        src = assembly[a]
        target = (_floor_center(assembly[a].mesh) + _floor_center(assembly[b].mesh)) / 2
        shift = target - _floor_center(src.mesh)
    else:
        a, _ = _pick(assembly, role, index)
        src = assembly[a]
        shift = np.asarray(offset, float)
    m = src.mesh.copy()
    m.apply_translation(shift)
    return assembly + [Part(role, -1, m, "duplicate")], [len(assembly)]


def duplicate_part_rotated(assembly, role, angle_deg=180, about_role=None, index=0):
    """Copy a part and rotate the copy about the vertical (Z) axis through the centroid of `about_role`
    (or of the whole assembly). 180 deg on a mug handle gives a two-handled mug."""
    i, _ = _pick(assembly, role, index)
    ref = [p.mesh for p in assembly if about_role is None or p.role == about_role]
    c = trimesh.util.concatenate(ref).bounds.mean(0)
    m = assembly[i].mesh.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(angle_deg), [0, 0, 1], c))
    out = list(assembly) + [replace(assembly[i], mesh=m, node_id=-1, source="duplicate")]
    return out, [len(out) - 1]


def delete_part(assembly, role, index=0):
    i, _ = _pick(assembly, role, index)
    return [p for k, p in enumerate(assembly) if k != i], []


def translate_part(assembly, role, offset, index=0):
    i, _ = _pick(assembly, role, index)
    m = assembly[i].mesh.copy()
    m.apply_translation(offset)
    out = list(assembly)
    out[i] = replace(assembly[i], mesh=m, source="modified")
    return out, [i]


def rotate_part(assembly, role, axis, angle_deg, index=0, pivot="center"):
    i, _ = _pick(assembly, role, index)
    m = assembly[i].mesh.copy()
    p = m.bounds.mean(0) if pivot == "center" else np.asarray(pivot, float)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(angle_deg), axis, p))
    out = list(assembly)
    out[i] = replace(assembly[i], mesh=m, source="modified")
    return out, [i]


def scale_part(assembly, role, factor, index=0, anchor="floor_center"):
    """anchor: 'floor_center' (grows/shrinks upward), 'top_center' (a shortened leg loses its bottom), 'center'."""
    i, _ = _pick(assembly, role, index)
    m = assembly[i].mesh.copy()
    if anchor == "floor_center":
        p = _floor_center(m)
    elif anchor == "top_center":
        p = _floor_center(m) + np.array([0, 0, np.ptp(m.bounds, axis=0)[2]])
    elif isinstance(anchor, (list, tuple, np.ndarray)):  # explicit anchor point (e.g. a blade's pivot end)
        p = np.asarray(anchor, float)
    else:
        p = m.bounds.mean(0)
    T = np.eye(4)
    T[:3, :3] *= np.broadcast_to(np.asarray(factor, float), 3)
    T[:3, 3] = p - T[:3, :3] @ p
    m.apply_transform(T)
    out = list(assembly)
    out[i] = replace(assembly[i], mesh=m, source="modified")
    return out, [i]


def substitute_part_with_primitive(assembly, role, primitive="box", index=0):
    i, _ = _pick(assembly, role, index)
    lo, hi = assembly[i].mesh.bounds
    ext, c = hi - lo, (lo + hi) / 2
    if primitive == "box":
        m = trimesh.creation.box(extents=ext)
    elif primitive == "cylinder":
        m = trimesh.creation.cylinder(radius=ext[:2].max() / 2, height=ext[2], sections=32)
    else:
        raise ValueError(f"unknown primitive {primitive!r}")
    m.apply_translation(c)
    out = list(assembly)
    out[i] = replace(assembly[i], mesh=m, source="primitive")
    return out, [i]


OPERATIONS = {
    "duplicate_part": duplicate_part,
    "duplicate_part_rotated": duplicate_part_rotated,
    "delete_part": delete_part,
    "translate_part": translate_part,
    "rotate_part": rotate_part,
    "scale_part": scale_part,
    "substitute_part_with_primitive": substitute_part_with_primitive,
}
