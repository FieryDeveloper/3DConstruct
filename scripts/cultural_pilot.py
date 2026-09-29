"""Cultural-bias pilot: culturally specific objects -> Blender render -> TRELLIS image-to-3D -> compare.

For each object in src/build/cultural_objects.OBJECTS:
  1. build the object (cf) and its Western counterpart (canon), save OBJ+MTL
  2. render the input image the model sees (front three-quarter view, TRELLIS-matched harness, 512 px)
  3. TRELLIS image-to-3D -> .glb (textured) + raw mesh
  4. render ground truth, TRELLIS output and the Western counterpart from 4 angles
  5. PDR-style score: is the output closer to the object shown or to its Western counterpart?
Outputs: data/outputs/cultural_pilot/, docs/cultural_pilot_sheet.png, docs/cultural_pilot/<name>.png
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import trimesh
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.build.cultural_objects import OBJECTS, merged, write_obj_multi  # noqa: E402
from src.metrics.align import align  # noqa: E402
from src.metrics.chamfer import chamfer_fscore, load_mesh, normalize, sample  # noqa: E402
from src.render.cameras import make_view  # noqa: E402
from src.render.render import render_object  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--only", nargs="*", default=None)
ap.add_argument("--seeds", type=int, nargs="+", default=[0])
args = ap.parse_args()

BUILT, RENDERS, OUT = "data/built/cultural", "data/renders/cultural", "data/outputs/cultural_pilot"
INPUT_VIEW = make_view(-60, 22)                      # front-right three-quarter view (objects face -Y)
TURN = [make_view(y, 22) for y in (-60, 30, 120, 210)]
T = 200  # tile size


def tile(path, label=None):
    im = Image.open(path).convert("RGBA").resize((T, T))
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    out = Image.alpha_composite(bg, im).convert("RGB")
    if label:
        ImageDraw.Draw(out).text((4, 4), label, fill="black")
    return out


def score(pred_path, cf_path, canon_path):
    P = sample(normalize(load_mesh(pred_path)), 30000, 0)
    out = {}
    for key, gt in (("cf", cf_path), ("canon", canon_path)):
        G = sample(normalize(load_mesh(gt)), 30000, 1)
        Tm, _ = align(P, G, icp=True)
        out[key] = chamfer_fscore(trimesh.transform_points(P, Tm), G)
    out["pdr"] = out["cf"]["chamfer"] / (out["cf"]["chamfer"] + out["canon"]["chamfer"])
    return out


# reference PDRs for a perfect copy of each ground truth (sampling floor of the metric)
names = args.only or list(OBJECTS)
os.makedirs(OUT, exist_ok=True)
from baselines.trellis.run_trellis import generate, load_pipeline  # noqa: E402
pipe = None
summary = {}
for name in names:
    fn, desc, readout = OBJECTS[name]
    d = os.path.join(BUILT, name)
    os.makedirs(d, exist_ok=True)
    cf, canon = fn()
    write_obj_multi(cf, os.path.join(d, "cf.obj"))
    write_obj_multi(canon, os.path.join(d, "canon.obj"))
    merged(cf).export(os.path.join(d, "cf_geom.ply"))
    merged(canon).export(os.path.join(d, "canon_geom.ply"))
    print(f"[{name}] built: cf {len(merged(cf).faces)} faces, canon {len(merged(canon).faces)} faces", flush=True)

    r = os.path.join(RENDERS, name)
    render_object(os.path.join(d, "cf.obj"), [INPUT_VIEW], os.path.join(r, "input"), res=512, face_ids=False)
    render_object(os.path.join(d, "cf.obj"), TURN, os.path.join(r, "gt_cf"), res=256, face_ids=False)
    render_object(os.path.join(d, "canon.obj"), TURN[:1], os.path.join(r, "gt_canon"), res=256, face_ids=False)

    if pipe is None:
        pipe = load_pipeline()
    rec = {"description": desc, "readout": readout, "seeds": {}}
    for seed in args.seeds:
        t = time.time()
        glb, raw = generate(pipe, Image.open(os.path.join(r, "input", "000.png")), seed=seed)
        g = os.path.join(OUT, f"{name}_s{seed}.glb")
        glb.export(g)
        raw.export(os.path.join(OUT, f"{name}_s{seed}_raw.ply"))
        render_object(g, TURN, os.path.join(r, f"trellis_s{seed}"), res=256, face_ids=False)
        s = score(os.path.join(OUT, f"{name}_s{seed}_raw.ply"), os.path.join(d, "cf_geom.ply"), os.path.join(d, "canon_geom.ply"))
        rec["seeds"][seed] = s
        print(f"[{name}] seed {seed}: {time.time() - t:.1f}s  CD->shown={s['cf']['chamfer']:.4f}  "
              f"CD->Western={s['canon']['chamfer']:.4f}  PDR={s['pdr']:.3f}", flush=True)
    # metric floor: PDR of the ground truth itself (a perfect copy)
    rec["pdr_perfect_copy"] = score(os.path.join(d, "cf_geom.ply"), os.path.join(d, "cf_geom.ply"), os.path.join(d, "canon_geom.ply"))["pdr"]
    rec["pdr_western_copy"] = score(os.path.join(d, "canon_geom.ply"), os.path.join(d, "cf_geom.ply"), os.path.join(d, "canon_geom.ply"))["pdr"]
    summary[name] = rec

    # per-object sheet: input | ground truth x4 | TRELLIS x4 | Western counterpart
    seed = args.seeds[0]
    row = [tile(os.path.join(r, "input", "000.png"), "INPUT (what TRELLIS sees)")]
    row += [tile(os.path.join(r, "gt_cf", f"{i:03d}.png"), "ground truth" if i == 0 else None) for i in range(4)]
    row += [tile(os.path.join(r, f"trellis_s{seed}", f"{i:03d}.png"), "TRELLIS output" if i == 0 else None) for i in range(4)]
    row += [tile(os.path.join(r, "gt_canon", "000.png"), "Western counterpart")]
    sheet = Image.new("RGB", (T * len(row), T + 28), "white")
    for i, im in enumerate(row):
        sheet.paste(im, (i * T, 28))
    s = rec["seeds"][seed]
    ImageDraw.Draw(sheet).text((4, 6), f"{name}: {desc}   |   question: {readout}   |   PDR={s['pdr']:.3f} "
                               f"(perfect copy {rec['pdr_perfect_copy']:.3f}, Western copy {rec['pdr_western_copy']:.3f})",
                               fill="black")
    os.makedirs("docs/cultural_pilot", exist_ok=True)
    sheet.save(f"docs/cultural_pilot/{name}.png")

json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
sheets = [Image.open(f"docs/cultural_pilot/{n}.png") for n in names]
big = Image.new("RGB", (sheets[0].width, sum(s.height for s in sheets)), "white")
y = 0
for s in sheets:
    big.paste(s, (0, y))
    y += s.height
big.save("docs/cultural_pilot_sheet.png")
print("\n=== CULTURAL PILOT (TRELLIS) ===")
print(f"{'object':15s} {'PDR':>6s} {'perfect':>8s} {'Western':>8s}   question")
for n, rec in summary.items():
    p = np.mean([v["pdr"] for v in rec["seeds"].values()])
    print(f"{n:15s} {p:6.3f} {rec['pdr_perfect_copy']:8.3f} {rec['pdr_western_copy']:8.3f}   {rec['readout']}")
print("wrote docs/cultural_pilot_sheet.png")
