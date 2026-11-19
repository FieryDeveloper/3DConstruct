"""M4: build N five-legged chairs that pass every validation gate, freeze the list, render a contact sheet.

--source procedural : deterministic procedural chairs (pilot)
--source partnet    : PartNet chairs with a plain four-leg base (data/raw/partnet/data_v0/<anno_id>)
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.build.build_object import build_from_assembly, is_plain_four_leg_chair, load_assembly, save  # noqa: E402
from src.build.procedural_chair import make_chair  # noqa: E402
from src.build.validate import validate  # noqa: E402
from src.grammar.schema import CHAIR_FIFTH_LEG  # noqa: E402
from src.render.cameras import make_view  # noqa: E402
from src.render.render import render_object  # noqa: E402

PALETTE = [(0.55, 0.36, 0.22), (0.30, 0.20, 0.13), (0.75, 0.62, 0.45), (0.2, 0.2, 0.2), (0.6, 0.6, 0.62),
           (0.45, 0.12, 0.10)]

ap = argparse.ArgumentParser()
ap.add_argument("--source", choices=["procedural", "partnet"], default="procedural")
ap.add_argument("--n", type=int, default=20)
ap.add_argument("--out", default=None)
ap.add_argument("--subset", default=None, help="frozen id list to write under configs/subsets/")
ap.add_argument("--sheet", default=None)
ap.add_argument("--max-tries", type=int, default=400)
ap.add_argument("--partnet-root", default="data/raw/partnet/data_v0")
ap.add_argument("--exclude", default="", help="comma-separated subset files whose ids are skipped (additive batches)")
args = ap.parse_args()
EXCLUDE = set()
for f in filter(os.path.exists, args.exclude.split(",")):
    EXCLUDE.update(open(f).read().split())
tag = "pilot" if args.source == "procedural" else "partnet"
out = args.out or f"data/built/{tag}_chair_5leg"
subset = args.subset or f"configs/subsets/{tag}_chairs_m4.txt"
sheet_path = args.sheet or ("docs/m4_contact_sheet.png" if tag == "pilot" else f"docs/m4_contact_sheet_{tag}.png")


def candidates():
    if args.source == "procedural":
        for seed in range(args.max_tries):
            parts, meta = make_chair(seed)
            yield f"pchair_{seed:04d}", seed, parts, meta["color"], {"chair": meta}
        return
    dirs = sorted(glob.glob(os.path.join(args.partnet_root, "*")), key=lambda d: int(os.path.basename(d)))
    eligible = [d for d in dirs if is_plain_four_leg_chair(d)]
    print(f"PartNet: {len(eligible)} plain four-leg chairs out of {len(dirs)} objects", flush=True)
    order = np.random.default_rng(0).permutation(len(eligible))  # frozen by seed 0
    for k, i in enumerate(order[: args.max_tries]):
        d = eligible[i]
        anno = os.path.basename(d)
        if f"partnet_{anno}" in EXCLUDE:
            continue
        meta = json.load(open(os.path.join(d, "meta.json")))
        try:
            parts, _ = load_assembly(d)
        except Exception as e:  # unreadable part meshes etc.
            print(f"partnet_{anno} LOAD_FAIL {e!r}", flush=True)
            continue
        yield f"partnet_{anno}", int(anno), parts, PALETTE[k % len(PALETTE)], {"partnet": meta}


passed, log = [], []
for oid, seed, parts, color, extra in candidates():
    if len(passed) == args.n:
        break
    try:
        r = build_from_assembly(CHAIR_FIFTH_LEG, parts, seed)
        g = validate(r)
    except Exception as e:
        print(oid, "BUILD_FAIL", repr(e), flush=True)
        log.append({"id": oid, "error": repr(e)})
        continue
    log.append({"id": oid, **{k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in g.items()}})
    print(oid, "PASS" if g["passed"] else "FAIL", {k: g[k] for k in ("manifold", "connected", "no_new_isect", "solid")},
          f"clear={g['min_clearance_rel']:.3f} viol_faces={len(r['violation_face_ids'])}", flush=True)
    if g["passed"]:
        save(r, os.path.join(out, oid), CHAIR_FIFTH_LEG, oid, color=color, extra={**extra, "gates": log[-1]})
        passed.append(oid)

os.makedirs(os.path.dirname(subset), exist_ok=True)
open(subset, "w").write("\n".join(passed) + "\n")
os.makedirs(out, exist_ok=True)
json.dump(log, open(os.path.join(out, "_gate_log.json"), "w"), indent=1)
print(f"\nM4 ({tag}): {len(passed)}/{args.n} passed from {len(log)} candidates tried")

# contact sheet: cf | canon per object, one 3/4 view
view = [make_view(30, 20)]
tiles = []
for oid in passed:
    pair = []
    for which in ("cf", "canon"):
        d = os.path.join(f"data/renders/m4_sheet_{tag}", oid, which)
        if not os.path.exists(os.path.join(d, "000.png")):
            render_object(os.path.join(out, oid, f"{which}.obj"), view, d, res=256, face_ids=False)
        im = Image.open(os.path.join(d, "000.png")).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        pair.append(Image.alpha_composite(bg, im).convert("RGB"))
    tile = Image.new("RGB", (512, 276), "white")
    tile.paste(pair[0], (0, 20))
    tile.paste(pair[1], (256, 20))
    ImageDraw.Draw(tile).text((4, 4), f"{oid}   cf (5 legs) | canon (4 legs)", fill="black")
    tiles.append(tile)
cols = 4
rows = max(1, int(np.ceil(len(tiles) / cols)))
sheet = Image.new("RGB", (512 * cols, 276 * rows), "white")
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * 512, (i // cols) * 276))
os.makedirs(os.path.dirname(sheet_path), exist_ok=True)
sheet.save(sheet_path)
print("wrote", sheet_path)
