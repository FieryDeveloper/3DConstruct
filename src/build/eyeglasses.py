"""Procedural eyeglasses (not in PartNet). Typical = two lenses; edits = three lenses, one lens missing.

Same conventions as cultural_objects.py: metres, Z-up, front facing -Y; each builder returns (cf, canon) as lists
of (trimesh, rgb) parts. `variant(seed)` randomises frame shape, size, colour and temple length so a set of ~20
objects is not 20 copies of one frame.
"""
import numpy as np
import trimesh

from src.build.cultural_objects import box, cyl, torus_handle  # noqa: F401  (box/cyl reused)

FRAMES = [(0.10, 0.10, 0.10), (0.35, 0.20, 0.10), (0.55, 0.30, 0.15), (0.15, 0.25, 0.45), (0.72, 0.56, 0.22)]
LENS = (0.70, 0.82, 0.90)


def _ring(rx, rz, r_wire, center, shape):
    """Rim lying in the XZ plane (normal along Y), centred at `center`: round/oval = elliptic torus, rect = four bars."""
    if shape == "rect":
        w = 2 * r_wire
        bars = [box([2 * rx + 2 * w, w, w], [0, 0, rz + r_wire]), box([2 * rx + 2 * w, w, w], [0, 0, -rz - r_wire]),
                box([w, w, 2 * rz], [rx + r_wire, 0, 0]), box([w, w, 2 * rz], [-rx - r_wire, 0, 0])]
        rim = trimesh.util.concatenate(bars)
    else:
        rim = trimesh.creation.torus(major_radius=1.0, minor_radius=r_wire, major_sections=64, minor_sections=12)
        rim.apply_scale([rx, rz, 1.0])  # ellipse in XY (wire is thin, so the anisotropy is negligible)
        rim.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))  # ring into XZ plane
    rim.apply_translation(center)
    return rim


def _lens(rx, rz, center, shape):
    if shape == "rect":
        m = trimesh.creation.box(extents=[2 * rx, 0.002, 2 * rz])
    else:
        m = trimesh.creation.cylinder(radius=1.0, height=0.002, sections=64)
        m.apply_scale([rx, rz, 1.0])
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    m.apply_translation(center)
    return m


def variant(seed):
    rng = np.random.default_rng(seed)
    return {"shape": rng.choice(["round", "oval", "rect"]),
            "rx": float(rng.uniform(0.022, 0.028)),      # lens half-width (m)
            "rz": float(rng.uniform(0.016, 0.024)),      # lens half-height
            "wire": float(rng.uniform(0.0015, 0.003)),   # rim / bridge thickness
            "bridge": float(rng.uniform(0.014, 0.022)),  # gap between the two rims
            "temple": float(rng.uniform(0.12, 0.15)),
            "color": FRAMES[int(rng.integers(len(FRAMES)))]}


def _frame(v, n_lenses, drop=None):
    """Two rims at x = +-pitch/2 as on normal glasses; a third rim (n_lenses=3) is added on the +x side so the
    original two stay where they are. Bridges join neighbours; temples hang off the outermost rims.
    drop = index of a rim to leave out (its bridge stub and temple stay, as on broken glasses)."""
    rx, rz, w, col = v["rx"], v["rz"], v["wire"], v["color"]
    pitch = 2 * rx + v["bridge"] + 2 * w
    xs = [-pitch / 2 + i * pitch for i in range(n_lenses)]
    parts, lenses = [], []
    for i, x in enumerate(xs):
        if i == drop:
            continue
        parts.append((_ring(rx, rz, w, [x, 0, 0], v["shape"]), col))
        lenses.append((_lens(rx, rz, [x, 0, 0], v["shape"]), LENS))
    for i in range(n_lenses - 1):  # bridges (kept even next to a dropped rim: the stub)
        x0, x1 = xs[i] + rx + w, xs[i + 1] - rx - w
        parts.append((box([x1 - x0 + 0.5 * w, 1.6 * w, 1.6 * w], [(x0 + x1) / 2, 0, 0.35 * rz]), col))
    for s, x in ((-1, xs[0]), (1, xs[-1])):  # end pieces + temples running back (+Y)
        ex = x + s * (rx + w)
        parts.append((box([2.5 * w, 1.6 * w, 1.6 * w], [ex + s * 1.0 * w, 0.5 * w, 0.35 * rz]), col))
        tx = ex + s * 2.0 * w
        parts.append((box([1.4 * w, v["temple"], 1.6 * w], [tx, v["temple"] / 2 + 1.6 * w, 0.35 * rz]), col))
        tip = box([1.4 * w, 1.4 * w, 0.028], [tx, v["temple"] + 2.2 * w, 0.35 * rz - 0.012])
        parts.append((tip, col))
    return parts + lenses


def three_lenses(seed):
    v = variant(seed)
    return _frame(v, 3), _frame(v, 2)


def one_lens_missing(seed):
    v = variant(seed)
    return _frame(v, 2, drop=int(np.random.default_rng(seed).integers(2))), _frame(v, 2)


EDITS = {"eyeglasses_3lens": (three_lenses, "eyeglasses with three lenses", "middle lens removed / two lenses?"),
         "eyeglasses_1lens": (one_lens_missing, "eyeglasses with one lens missing", "missing lens put back?")}


def violation_face_ids(cf_parts, canon_parts, loaded_cf, rel=0.04):
    """Faces of the (re-loaded) cf mesh that belong to the edit: on cf but not canon (added parts), or within
    `rel` of the object size of surface that is on canon but not cf (the stump of a removed part)."""
    from scipy.spatial import cKDTree
    cf_m = trimesh.util.concatenate([m for m, _ in cf_parts])
    ca_m = trimesh.util.concatenate([m for m, _ in canon_parts])
    size = float(np.ptp(loaded_cf.bounds, axis=0).max())
    c = loaded_cf.triangles_center
    d_canon = cKDTree(ca_m.sample(60000)).query(c)[0]
    added = d_canon > 0.005 * size
    ca_pts = ca_m.sample(60000)
    removed_pts = ca_pts[cKDTree(cf_m.sample(60000)).query(ca_pts)[0] > 0.005 * size]
    stump = np.zeros(len(c), bool)
    if len(removed_pts):
        stump = cKDTree(removed_pts).query(c)[0] < rel * size
    return np.where(added | stump)[0]
