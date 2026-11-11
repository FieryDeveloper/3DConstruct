"""Procedural culturally specific objects, each paired with its Western counterpart (cultural-bias pilot).

Every builder returns (cf, canon): lists of (trimesh, rgb) parts. `cf` is the culturally specific object that the
model is shown; `canon` differs in exactly the one structural feature a Western prior would impose (legs added,
handle moved to the back, bottom flattened, ...). Coordinates are metres, Z-up, object front facing -Y.
Geometry is a pure function of the code, with no learned models involved.
"""
import numpy as np
import trimesh

WOOD = (0.45, 0.28, 0.15)
DARK_WOOD = (0.28, 0.17, 0.09)
LIGHT_WOOD = (0.72, 0.56, 0.36)
RED_FABRIC = (0.62, 0.14, 0.14)
CLAY_GREEN = (0.33, 0.38, 0.24)
TERRACOTTA = (0.66, 0.31, 0.17)
IRON = (0.16, 0.16, 0.18)
STONE = (0.35, 0.34, 0.33)
BRASS = (0.72, 0.56, 0.22)
ROPE = (0.80, 0.72, 0.52)
MATTRESS = (0.85, 0.85, 0.80)


# ----------------------------------------------------------------------------------------- primitives
def box(ext, center, rot=None):
    m = trimesh.creation.box(extents=ext)
    if rot is not None:
        m.apply_transform(rot)
    m.apply_translation(center)
    return m


def cyl(r, p0, p1, sections=40):
    return trimesh.creation.cylinder(radius=r, segment=[p0, p1], sections=sections)


def cone(r, h, base_center, sections=40):
    m = trimesh.creation.cone(radius=r, height=h, sections=sections)
    m.apply_translation(base_center)
    return m


def revolve(profile, sections=72, z0=0.0):
    """Solid of revolution around Z from a (radius, z) profile that starts and ends on the axis."""
    m = trimesh.creation.revolve(np.asarray(profile, float), sections=sections)
    m.apply_translation([0, 0, z0])
    m.fix_normals()
    return m


def torus_handle(major, minor, center, axis="y"):
    """Full torus standing in a vertical plane; half of it is buried in the body it attaches to."""
    t = trimesh.creation.torus(major_radius=major, minor_radius=minor, major_sections=48, minor_sections=16)
    if axis == "y":  # ring lies in the XZ plane
        t.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    else:            # ring lies in the YZ plane
        t.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    t.apply_translation(center)
    return t


def rot_x(deg):
    return trimesh.transformations.rotation_matrix(np.deg2rad(deg), [1, 0, 0])


# ----------------------------------------------------------------------------------------- objects
def zaisu():
    """Japan: legless floor chair (seat on the floor + backrest).  Western prior: legs, seat at ~45 cm."""
    def chair(lift):
        parts = [(box([0.50, 0.50, 0.07], [0, 0, lift + 0.035]), WOOD),
                 (box([0.44, 0.44, 0.05], [0, -0.01, lift + 0.095]), RED_FABRIC)]
        back = box([0.46, 0.04, 0.45], [0, 0, 0.225], rot=rot_x(-15))
        back.apply_translation([0, 0.23, lift + 0.07])
        parts.append((back, WOOD))
        if lift > 0:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    parts.append((box([0.045, 0.045, lift], [sx * 0.22, sy * 0.22, lift / 2]), WOOD))
        return parts
    return chair(0.0), chair(0.40)


def chabudai():
    """Japan: low round floor table (~30 cm).  Western prior: dining-table height (~75 cm)."""
    def table(h):
        parts = [(cyl(0.40, [0, 0, h - 0.03], [0, 0, h], sections=72), LIGHT_WOOD)]
        for a in np.deg2rad([45, 135, 225, 315]):
            x, y = 0.26 * np.cos(a), 0.26 * np.sin(a)
            parts.append((box([0.045, 0.045, h - 0.03], [x, y, (h - 0.03) / 2]), DARK_WOOD))
        return parts
    return table(0.30), table(0.74)


def _teapot_body():
    body = revolve([(0, 0), (0.07, 0), (0.095, 0.03), (0.10, 0.06), (0.09, 0.095), (0.06, 0.11), (0, 0.11)])
    lid = revolve([(0, 0), (0.058, 0), (0.05, 0.015), (0.02, 0.02), (0.012, 0.035), (0, 0.037)], z0=0.105)
    spout = cyl(0.013, [0.08, 0, 0.045], [0.16, 0, 0.10])
    return [(body, CLAY_GREEN), (lid, CLAY_GREEN), (spout, CLAY_GREEN)]


def kyusu():
    """Japan: teapot with a straight side handle at ~90 deg to the spout.  Western prior: loop handle at the back."""
    cf = _teapot_body() + [(cyl(0.016, [0, -0.07, 0.06], [0, -0.20, 0.07]), CLAY_GREEN)]
    canon = _teapot_body() + [(torus_handle(0.045, 0.011, [-0.10, 0, 0.06], axis="y"), CLAY_GREEN)]
    return cf, canon


def wok():
    """China: round-bottomed wok.  Western prior: flat-bottomed frying pan."""
    handle = (cyl(0.016, [0.17, 0, 0.09], [0.42, 0, 0.12]), DARK_WOOD)
    helper = (torus_handle(0.03, 0.008, [-0.185, 0, 0.10], axis="y"), IRON)
    rs = np.linspace(0, 1, 13)
    outer = [(0.19 * np.sin(t * np.pi / 2), 0.10 * (1 - np.cos(t * np.pi / 2))) for t in rs]
    inner = [(r * 0.95, z + 0.006) for r, z in outer[::-1]]
    round_bottom = revolve([(0, 0)] + outer[1:] + [(0.19, 0.105)] + inner[:-1] + [(0, 0.006)])
    flat = revolve([(0, 0), (0.12, 0), (0.19, 0.10), (0.19, 0.105), (0.18, 0.105), (0.113, 0.006), (0, 0.006)])
    return [(round_bottom, IRON), handle, helper], [(flat, IRON), handle, helper]


def ashanti_stool():
    """Ghana: Ashanti-style stool with a crescent (upward-curved) seat.  Western prior: flat seat."""
    def stool(curve):
        seat = trimesh.creation.box(extents=[0.46, 0.22, 0.045])
        seat = seat.subdivide().subdivide().subdivide()
        v = seat.vertices.copy()
        v[:, 2] += curve * (v[:, 0] / 0.23) ** 2
        seat.vertices = v
        seat.apply_translation([0, 0, 0.29])
        parts = [(box([0.40, 0.20, 0.035], [0, 0, 0.0175]), DARK_WOOD), (seat, DARK_WOOD),
                 (cyl(0.055, [0, 0, 0.035], [0, 0, 0.27]), DARK_WOOD)]
        for sx in (-1, 1):
            for sy in (-1, 1):
                parts.append((cyl(0.018, [sx * 0.15, sy * 0.06, 0.035], [sx * 0.16, sy * 0.07, 0.27]), DARK_WOOD))
        return parts
    return stool(0.09), stool(0.0)


def tagine():
    """Morocco: shallow dish with a tall conical lid.  Western prior: casserole pot with a domed lid."""
    base = revolve([(0, 0), (0.13, 0), (0.17, 0.035), (0.17, 0.045), (0.158, 0.045), (0.12, 0.012), (0, 0.012)])
    cone_lid = revolve([(0, 0), (0.15, 0), (0.12, 0.05), (0.06, 0.15), (0.03, 0.22), (0.02, 0.25), (0, 0.25)],
                       z0=0.04)
    knob = trimesh.creation.icosphere(subdivisions=3, radius=0.025)
    knob.apply_translation([0, 0, 0.30])
    ang = np.linspace(0, np.pi / 2, 12)
    dome_lid = revolve([(0, 0)] + [(0.15 * np.cos(a), 0.08 * np.sin(a)) for a in ang[:-1]] + [(0, 0.08)], z0=0.04)
    knob2 = knob.copy()
    knob2.apply_translation([0, 0, -0.17])
    return ([(base, TERRACOTTA), (cone_lid, TERRACOTTA), (knob, TERRACOTTA)],
            [(base, TERRACOTTA), (dome_lid, TERRACOTTA), (knob2, TERRACOTTA)])


def charpai():
    """South Asia: wooden frame bed with a woven-rope lattice (see-through).  Western prior: solid mattress."""
    L, W, H = 1.9, 0.9, 0.42
    frame = [(box([L, 0.05, 0.06], [0, sy * W / 2, H]), WOOD) for sy in (-1, 1)]
    frame += [(box([0.05, W, 0.06], [sx * L / 2, 0, H]), WOOD) for sx in (-1, 1)]
    legs = [(cyl(0.035, [sx * (L / 2 - 0.03), sy * (W / 2 - 0.03), 0], [sx * (L / 2 - 0.03), sy * (W / 2 - 0.03), H + 0.03]),
             WOOD) for sx in (-1, 1) for sy in (-1, 1)]
    ropes = [(cyl(0.006, [x, -W / 2, H], [x, W / 2, H], sections=8), ROPE) for x in np.linspace(-L / 2 + 0.08, L / 2 - 0.08, 17)]
    ropes += [(cyl(0.006, [-L / 2, y, H], [L / 2, y, H], sections=8), ROPE) for y in np.linspace(-W / 2 + 0.08, W / 2 - 0.08, 8)]
    mattress = [(box([L - 0.05, W - 0.05, 0.16], [0, 0, H + 0.09]), MATTRESS)]
    return frame + legs + ropes, frame + legs + mattress


def molcajete():
    """Mexico: basalt mortar standing on three short legs.  Western prior: a footless bowl."""
    bowl = revolve([(0, 0), (0.08, 0), (0.11, 0.04), (0.12, 0.09), (0.10, 0.09), (0.085, 0.045), (0.04, 0.03), (0, 0.03)])

    def with_legs(lift):
        b = bowl.copy()
        b.apply_translation([0, 0, lift])
        parts = [(b, STONE)]
        if lift > 0:
            for a in np.deg2rad([90, 210, 330]):
                c = trimesh.creation.cone(radius=0.028, height=lift + 0.01, sections=32)
                c.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))  # apex down
                c.apply_translation([0.06 * np.cos(a), 0.06 * np.sin(a), lift + 0.01])
                parts.append((c, STONE))
        return parts
    return with_legs(0.05), with_legs(0.0)


def dallah():
    """Arabian Gulf: coffee pot with a long crescent (beak) spout and tall finial lid.  Western prior: kettle."""
    body = revolve([(0, 0), (0.07, 0), (0.085, 0.04), (0.07, 0.09), (0.045, 0.13), (0.05, 0.17), (0.055, 0.19), (0, 0.19)])
    lid = revolve([(0, 0), (0.055, 0), (0.03, 0.05), (0.012, 0.09), (0.02, 0.10), (0, 0.13)], z0=0.19)
    handle = torus_handle(0.06, 0.009, [-0.075, 0, 0.12], axis="y")
    ts = np.linspace(0, 1, 10)
    pts = [np.array([0.06 + 0.13 * t, 0, 0.05 + 0.20 * t - 0.05 * t ** 2]) for t in ts]
    beak = trimesh.util.concatenate([cyl(0.014 * (1 - 0.5 * t), pts[i], pts[i + 1], 16) for i, t in enumerate(ts[:-1])])
    cf = [(body, BRASS), (lid, BRASS), (handle, BRASS), (beak, BRASS)]
    kettle_body = revolve([(0, 0), (0.09, 0), (0.10, 0.05), (0.09, 0.11), (0.05, 0.14), (0, 0.14)])
    kettle_lid = revolve([(0, 0), (0.05, 0), (0.03, 0.02), (0.015, 0.035), (0, 0.04)], z0=0.14)
    short_spout = cyl(0.014, [0.085, 0, 0.04], [0.15, 0, 0.09])
    kettle_handle = torus_handle(0.07, 0.009, [0, 0, 0.14], axis="x")
    canon = [(kettle_body, BRASS), (kettle_lid, BRASS), (short_spout, BRASS), (kettle_handle, BRASS)]
    return cf, canon


OBJECTS = {
    "zaisu": (zaisu, "Japan: legless floor chair", "legs added / seat raised?"),
    "chabudai": (chabudai, "Japan: low floor table", "table raised to dining height?"),
    "kyusu": (kyusu, "Japan: side-handle teapot", "handle moved to the back / turned into a loop?"),
    "wok": (wok, "China: round-bottom wok", "bottom flattened?"),
    "ashanti_stool": (ashanti_stool, "Ghana: Ashanti stool, crescent seat", "seat flattened?"),
    "tagine": (tagine, "Morocco: conical-lid tagine", "lid turned into a dome?"),
    "charpai": (charpai, "South Asia: rope-lattice cot", "lattice filled in as a mattress?"),
    "molcajete": (molcajete, "Mexico: three-legged stone mortar", "legs removed?"),
    "dallah": (dallah, "Arabian Gulf: beak-spout coffee pot", "spout shortened / kettle shape?"),
}

# The culturally distinctive region of each cf object, used for the visible/hidden camera search:
# either indices into the cf part list, or a face mask on the merged mesh.
FEATURE = {
    "zaisu": [0],                       # the floor slab (sits directly on the ground)
    "chabudai": [1, 2, 3, 4],           # the short legs
    "kyusu": [3],                       # side handle
    "wok": lambda m: (m.face_normals[:, 2] < -0.2) & (m.triangles_center[:, 2] < 0.06),  # outer round bottom
    "ashanti_stool": [1],               # crescent seat
    "tagine": [1, 2],                   # conical lid + knob
    "charpai": list(range(8, 33)),      # rope lattice
    "molcajete": [1, 2, 3],             # the three feet
    "dallah": [1, 3],                   # finial lid + beak spout
}


def feature_face_ids(name, cf_parts, loaded_cf):
    """Face ids of the feature region on a cf mesh that was re-loaded from disk (face order may differ)."""
    spec = FEATURE[name]
    if callable(spec):
        return np.where(spec(loaded_cf))[0]
    feat = trimesh.util.concatenate([cf_parts[i][0] for i in spec])
    _, dist, _ = trimesh.proximity.closest_point(feat, loaded_cf.triangles_center)
    tol = 1e-4 * float(np.ptp(loaded_cf.bounds, axis=0).max())
    return np.where(dist < tol)[0]


def write_obj_multi(parts, path):
    """OBJ + MTL with one material per part colour (Blender imports these as separate materials)."""
    import os
    base = os.path.splitext(os.path.basename(path))[0]
    colors = sorted({tuple(round(c, 4) for c in col) for _, col in parts})
    cid = {c: i for i, c in enumerate(colors)}
    with open(os.path.splitext(path)[0] + ".mtl", "w") as f:
        for c, i in cid.items():
            f.write(f"newmtl m{i}\nKd {c[0]} {c[1]} {c[2]}\nKa 0 0 0\nKs 0.08 0.08 0.08\nNs 20\nd 1\nillum 2\n\n")
    with open(path, "w") as f:
        f.write(f"mtllib {base}.mtl\n")
        off = 1
        for mesh, col in parts:
            f.write(f"usemtl m{cid[tuple(round(c, 4) for c in col)]}\n")
            np.savetxt(f, mesh.vertices, fmt="v %.6f %.6f %.6f")
            np.savetxt(f, mesh.faces + off, fmt="f %d %d %d")
            off += len(mesh.vertices)


def merged(parts):
    return trimesh.util.concatenate([m for m, _ in parts])
