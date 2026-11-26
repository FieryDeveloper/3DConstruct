"""spec + PartNet object -> (M_cf, M_canon, violation_face_ids)   (SETUP.md M4).

PartNet objects live in data/raw/partnet/data_v0/<anno_id>/ with result.json (part hierarchy; leaves list the
objs/<name>.obj files) and meta.json. PartNet is Y-up; we convert to Z-up so meshes drop straight into the
Blender harness (which imports OBJ with identity axes) and the visibility rasterizer.
"""
import argparse
import json
import os

import numpy as np
import trimesh

from src.grammar.operations import OPERATIONS, Part, adjacent_pairs
from src.grammar.schema import CHAIR_FIFTH_LEG, ViolationSpec

Y_UP_TO_Z_UP = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)

# PartNet node names that we treat as a given role (reviewed mapping table; extend per category).
ROLE_MAP = {
    "leg": "leg",
    "chair_seat": "seat", "seat_surface": "seat", "seat_frame": "seat",
    "chair_back": "back",
    "chair_arm": "arm",
    # Table
    "tabletop": "top",
    # Mug
    "handle": "handle", "body": "body",
    # Lamp (lamp_unit/lamp_head/lamp_cover is the shade), Faucet, Scissors, Bottle.
    # A node and one of its descendants must not both be mapped: the parent is visited first and claims every leaf mesh.
    "lamp_cover": "shade", "lamp_pole": "pole",
    "spout": "spout", "frame": "frame",
    "blade": "blade", "screw": "screw",
    "neck": "neck", "mouth": "mouth",
}


def _leaf_objs(node):
    if "objs" in node and not node.get("children"):
        return list(node["objs"])
    out = list(node.get("objs", [])) if not node.get("children") else []
    for c in node.get("children", []):
        out += _leaf_objs(c)
    return out


def _walk(node, parent=None):
    yield node, parent
    for c in node.get("children", []):
        yield from _walk(c, node)


def _load_objs(obj_dir, names):
    meshes = [trimesh.load(os.path.join(obj_dir, f"{n}.obj"), force="mesh", process=False) for n in names]
    m = trimesh.util.concatenate(meshes)
    m.apply_transform(Y_UP_TO_Z_UP)
    return m


def load_assembly(anno_dir):
    """Parts at role granularity: each role node (e.g. every 'leg') becomes one Part; the rest is 'other'."""
    root = json.load(open(os.path.join(anno_dir, "result.json")))[0]
    obj_dir = os.path.join(anno_dir, "objs")
    parts, claimed = [], set()
    for node, _ in _walk(root):
        role = ROLE_MAP.get(node.get("name"))
        if role is None:
            continue
        objs = [o for o in _leaf_objs(node) if o not in claimed]
        if objs:
            parts.append(Part(role, node["id"], _load_objs(obj_dir, objs)))
            claimed.update(objs)
    rest = [o for o in _leaf_objs(root) if o not in claimed]
    if rest:
        parts.append(Part("other", -2, _load_objs(obj_dir, rest)))
    return parts, root


def count_role(root, name, under=None):
    """Number of nodes called `name` (optionally only below a node called `under`)."""
    n = 0
    for node, parent in _walk(root):
        if node.get("name") == name and (under is None or (parent or {}).get("name") == under):
            n += 1
    return n


def is_plain_four_leg_chair(anno_dir):
    """PartNet chairs whose base is a regular_leg_base with exactly four 'leg' children and nothing else.

    Excludes stretchers/bars/runners: a fifth leg at the midpoint of two legs would pass straight through
    a bar joining them (a new self-intersection), so those chairs need a different placement rule.
    """
    try:
        meta = json.load(open(os.path.join(anno_dir, "meta.json")))
        if meta.get("model_cat") != "Chair":
            return False
        root = json.load(open(os.path.join(anno_dir, "result.json")))[0]
    except (OSError, ValueError):
        return False
    bases = [n for n, _ in _walk(root) if n.get("name") == "regular_leg_base"]
    if len(bases) != 1:
        return False
    kids = [c.get("name") for c in bases[0].get("children", [])]
    return len(kids) == 4 and all(k == "leg" for k in kids)


def merge(assembly):
    """Single mesh + per-part face ranges."""
    ranges, start = [], 0
    for p in assembly:
        ranges.append((start, start + len(p.mesh.faces)))
        start += len(p.mesh.faces)
    return trimesh.util.concatenate([p.mesh for p in assembly]), ranges


def build(spec: ViolationSpec, anno_dir, seed=0):
    canon, _ = load_assembly(anno_dir)
    return build_from_assembly(spec, canon, seed)


def build_from_assembly(spec: ViolationSpec, canon, seed=0):
    spec.validate()
    params = dict(spec.params)
    if params.get("pair") == "random":
        params["pair"] = int(np.random.default_rng(seed).integers(len(adjacent_pairs(canon, spec.target_part_role))))
    cf, changed = OPERATIONS[spec.operation](canon, spec.target_part_role, **params)
    m_cf, ranges = merge(cf)
    m_canon, _ = merge(canon)
    viol = np.concatenate([np.arange(*ranges[i]) for i in changed]) if changed else np.zeros(0, int)
    return {"cf": m_cf, "canon": m_canon, "violation_face_ids": viol, "cf_parts": cf, "canon_parts": canon,
            "changed": changed, "params": params}


def write_obj(mesh, path, color=(0.6, 0.6, 0.6)):
    """Plain OBJ + MTL (one diffuse colour); face order is preserved, so face ids stay valid."""
    base = os.path.splitext(os.path.basename(path))[0]
    with open(os.path.splitext(path)[0] + ".mtl", "w") as f:
        f.write(f"newmtl m0\nKd {color[0]:.4f} {color[1]:.4f} {color[2]:.4f}\nKa 0 0 0\nKs 0.05 0.05 0.05\nNs 10\nd 1\nillum 2\n")
    with open(path, "w") as f:
        f.write(f"mtllib {base}.mtl\nusemtl m0\n")
        np.savetxt(f, mesh.vertices, fmt="v %.6f %.6f %.6f")
        np.savetxt(f, mesh.faces + 1, fmt="f %d %d %d")


def save(result, out_dir, spec, anno_id, color=(0.6, 0.6, 0.6), extra=None):
    os.makedirs(out_dir, exist_ok=True)
    write_obj(result["cf"], os.path.join(out_dir, "cf.obj"), color)
    write_obj(result["canon"], os.path.join(out_dir, "canon.obj"), color)
    np.save(os.path.join(out_dir, "violation_face_ids.npy"), result["violation_face_ids"])
    rec = {"anno_id": anno_id, "spec": spec.to_dict(), "resolved_params": result["params"], **(extra or {}),
           "n_faces_cf": len(result["cf"].faces), "n_faces_canon": len(result["canon"].faces),
           "n_violation_faces": int(len(result["violation_face_ids"]))}
    json.dump(rec, open(os.path.join(out_dir, "record.json"), "w"), indent=1)
    return rec


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--anno-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    r = build(CHAIR_FIFTH_LEG, a.anno_dir, a.seed)
    print(save(r, a.out, CHAIR_FIFTH_LEG, os.path.basename(a.anno_dir.rstrip("/"))))
