"""Deterministic, part-segmented four-legged chairs (pilot base assets while PartNet access is pending).

Every chair is built from closed primitives, Z-up, facing -Y (back rest on +Y). Parts carry the same roles the
PartNet loader produces ("seat", "back", "leg", "arm", "other"), so build_object/validate/camera search run
unchanged on either source. No learned model is involved: geometry is a pure function of the seed.
"""
import numpy as np
import trimesh

from src.grammar.operations import Part


def _box(ext, center):
    m = trimesh.creation.box(extents=ext)
    m.apply_translation(center)
    return m


def _leg(style, size, height, xy, taper):
    x, y = xy
    if style == "box":
        return _box([size, size, height], [x, y, height / 2])
    m = trimesh.creation.cylinder(radius=size / 2, height=height, sections=24)
    if style == "tapered":  # thinner at the floor
        v = m.vertices.copy()
        low = v[:, 2] < 0
        v[low, :2] *= taper
        m.vertices = v
    m.apply_translation([x, y, height / 2])
    return m


def make_chair(seed):
    rng = np.random.default_rng(seed)
    W, D = rng.uniform(0.40, 0.55), rng.uniform(0.38, 0.52)
    t, H = rng.uniform(0.03, 0.07), rng.uniform(0.40, 0.48)
    style = rng.choice(["box", "cylinder", "tapered"])
    s = rng.uniform(0.028, 0.05)
    inset = rng.uniform(0.005, 0.04)
    taper = rng.uniform(0.55, 0.8)
    leg_h = H - t
    parts = [Part("seat", 0, _box([W, D, t], [0, 0, H - t / 2]))]
    for k, (sx, sy) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):
        xy = (sx * (W / 2 - inset - s / 2), sy * (D / 2 - inset - s / 2))
        parts.append(Part("leg", 10 + k, _leg(style, s, leg_h, xy, taper)))

    Hb, tb = rng.uniform(0.32, 0.52), rng.uniform(0.02, 0.045)
    back_y = D / 2 - tb / 2
    if rng.random() < 0.5:
        back = _box([W, tb, Hb], [0, back_y, H + Hb / 2])
    else:  # posts + top rail + slats
        n_slats = int(rng.integers(3, 6))
        post = rng.uniform(0.03, 0.045)
        rail = rng.uniform(0.05, 0.09)
        pieces = [_box([post, tb, Hb], [sx * (W / 2 - post / 2), back_y, H + Hb / 2]) for sx in (-1, 1)]
        pieces.append(_box([W, tb, rail], [0, back_y, H + Hb - rail / 2]))
        inner = W - 2 * post
        sw = inner / (2 * n_slats + 1)
        for j in range(n_slats):
            x = -inner / 2 + sw * (2 * j + 1.5)
            pieces.append(_box([sw, tb * 0.8, Hb - rail], [x, back_y, H + (Hb - rail) / 2]))
        back = trimesh.util.concatenate(pieces)
    parts.append(Part("back", 1, back))

    if rng.random() < 0.3:  # armrests on posts
        ah = rng.uniform(0.18, 0.25)
        for k, sx in enumerate((-1, 1)):
            x = sx * (W / 2 - 0.02)
            arm = trimesh.util.concatenate([
                _box([0.03, 0.03, ah], [x, -D / 2 + 0.06, H + ah / 2]),
                _box([0.05, D * 0.85, 0.03], [x, -D * 0.075, H + ah + 0.015]),
            ])
            parts.append(Part("arm", 20 + k, arm))
    color = rng.choice([(0.55, 0.36, 0.22), (0.30, 0.20, 0.13), (0.75, 0.62, 0.45), (0.2, 0.2, 0.2),
                        (0.6, 0.6, 0.62), (0.45, 0.12, 0.10)])
    meta = {"seed": int(seed), "W": W, "D": D, "t": t, "H": H, "leg_style": str(style), "leg_size": s,
            "inset": inset, "back_height": Hb, "color": list(map(float, color))}
    return parts, meta
