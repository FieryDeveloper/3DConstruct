"""M4: build N five-legged chairs that pass every validation gate, freeze the list, render a contact sheet."""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.build.build_object import build_from_assembly, save  # noqa: E402
from src.build.procedural_chair import make_chair  # noqa: E402
from src.build.validate import validate  # noqa: E402
from src.grammar.schema import CHAIR_FIFTH_LEG  # noqa: E402
from src.render.cameras import make_view  # noqa: E402
from src.render.render import render_object  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=20)
ap.add_argument("--out", default="data/built/pilot_chair_5leg")
ap.add_argument("--max-seeds", type=int, default=200)
args = ap.parse_args()

passed, log = [], []
for seed in range(args.max_seeds):
    if len(passed) == args.n:
        break
    parts, meta = make_chair(seed)
    r = build_from_assembly(CHAIR_FIFTH_LEG, parts, seed)
    g = validate(r)
    log.append({"seed": seed, **{k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in g.items()}})
    oid = f"pchair_{seed:04d}"
    print(oid, "PASS" if g["passed"] else "FAIL", {k: g[k] for k in ("manifold", "connected", "no_new_isect", "solid")},
          f"clear={g['min_clearance_rel']:.3f} viol_faces={len(r['violation_face_ids'])}", flush=True)
    if g["passed"]:
        save(r, os.path.join(args.out, oid), CHAIR_FIFTH_LEG, oid, color=meta["color"], extra={"chair": meta, "gates": log[-1]})
        passed.append(oid)

os.makedirs("configs/subsets", exist_ok=True)
open("configs/subsets/pilot_chairs_m4.txt", "w").write("\n".join(passed) + "\n")
json.dump(log, open(os.path.join(args.out, "_gate_log.json"), "w"), indent=1)
print(f"\nM4: {len(passed)}/{args.n} passed from {len(log)} seeds tried")

# contact sheet: cf | canon per object, one 3/4 view
view = [make_view(30, 20)]
tiles = []
for oid in passed:
    pair = []
    for which in ("cf", "canon"):
        d = os.path.join("data/renders/m4_sheet", oid, which)
        if not os.path.exists(os.path.join(d, "000.png")):
            render_object(os.path.join(args.out, oid, f"{which}.obj"), view, d, res=256, face_ids=False)
        im = Image.open(os.path.join(d, "000.png")).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        pair.append(Image.alpha_composite(bg, im).convert("RGB"))
    tile = Image.new("RGB", (512, 276), "white")
    tile.paste(pair[0], (0, 20))
    tile.paste(pair[1], (256, 20))
    ImageDraw.Draw(tile).text((4, 4), f"{oid}   cf (5 legs) | canon (4 legs)", fill="black")
    tiles.append(tile)
cols = 4
rows = int(np.ceil(len(tiles) / cols))
sheet = Image.new("RGB", (512 * cols, 276 * rows), "white")
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * 512, (i // cols) * 276))
os.makedirs("docs", exist_ok=True)
sheet.save("docs/m4_contact_sheet.png")
print("wrote docs/m4_contact_sheet.png")
