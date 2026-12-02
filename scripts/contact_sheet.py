"""Contact sheet for one experiment set: input renders beside the models' seed-0 outputs, with both scores under each.

  python scripts/contact_sheet.py --tag chair_fatleg_m13 [--built data/built/<tag>] [--n 4] [--models trellis hunyuan]
  -> docs/contact_<tag>.png (and <stage>/<tag>_figs/ if CS_STAGE is set)

Row = one object. First the input images (every condition that has a render: V, P, O, C). Then, per model and condition,
the output mesh rendered by the Blender harness from the input V camera and from the opposite side (yaw + 180 deg),
so the edited part is seen whichever way the model oriented its output. Under each output: v2 = calibrated region
score for that object (1 = built the edit as shown, 0 = typical; from data/outputs/region2_rows_<tag>.json, seed 0),
PDRn = normalized PDR (0 = copy of the image, 1 = typical; from data/outputs/m6_rows_<tag>.json, seed 0).
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.render.render import render_object  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--built", default=None)
ap.add_argument("--renders", default=None, help="default data/renders/<tag or base set> (the set the inputs came from)")
ap.add_argument("--n", type=int, default=4)
ap.add_argument("--models", nargs="+", default=["trellis", "hunyuan"], help="TripoSR is left out: its output frame renders tumbled")
ap.add_argument("--res", type=int, default=256)
ap.add_argument("--out", default=None)
A = ap.parse_args()
TAG = A.tag
BASE = TAG[:-3] if TAG.endswith("_mv") else TAG
BUILT = A.built or f"data/built/{BASE}"
RENDERS = A.renders or f"data/renders/{BASE}"
_all = open(f"configs/subsets/{BASE}.txt").read().split()
IDS = _all[:: max(1, len(_all) // A.n)][: A.n]  # spread over the set (dose sets list one chair x 4 magnitudes in a row)
OUT = A.out or f"docs/contact_{TAG}.png"
TMP = f"data/outputs/_contact_{TAG}"
INPUT_CONDS = [c for c in ["V", "P", "O", "C"] if any(os.path.exists(os.path.join(RENDERS, "_flat", f"{i}_{c}.png")) for i in _all)]  # sets without an O view (scaled parts) skip that column
OUT_CONDS = ["V", "M", "P", "N", "O", "C"]  # shown in this order where outputs exist


def available_conds(model):
    seen = set()
    for p in glob.glob(f"data/outputs/{model}_{TAG}/s0/*_[A-Z].glb"):
        seen.add(p[-5])
    return [c for c in OUT_CONDS if c in seen]


# scores, seed 0 -----------------------------------------------------------------------------------------------
pdrn = {}
f = f"data/outputs/m6_rows_{TAG}.json"
if os.path.exists(f):
    for r in json.load(open(f)):
        if r["seed"] == 0 and "pdr_norm" in r:
            pdrn[(r["model"], r["id"], r["cond"])] = r["pdr_norm"]
v2 = {}
f = f"data/outputs/region2_rows_{TAG}.json"
if os.path.exists(f):
    rows = json.load(open(f))
    cal = {(r["id"], r["model"]): r for r in rows if r["model"].startswith("copy") and "error" not in r}
    for r in rows:
        if r["seed"] != 0 or "error" in r or r["model"].startswith("copy"):
            continue
        for key in ("evidence_kept@0.02", "prior_fill@0.02"):
            a = cal.get((r["id"], "copy_canon"), {}).get(key)
            b = cal.get((r["id"], "copy_cf"), {}).get(key)
            if a is not None and b is not None and abs(b - a) >= 0.5 and key in r:
                v2[(r["model"], r["id"], r["cond"])] = (r[key] - a) / (b - a)
                break  # the calibratable region is the headline one (added part -> evidence_kept; removed -> prior_fill)


def label(model, oid, cond):
    parts = []
    if (model, oid, cond) in v2:
        parts.append(f"v2 {v2[(model, oid, cond)]:.2f}")
    if (model, oid, cond) in pdrn:
        parts.append(f"PDRn {pdrn[(model, oid, cond)]:.2f}")
    return "  ".join(parts) or "-"


# renders --------------------------------------------------------------------------------------------------------
def view_for(oid):
    cams = json.load(open(os.path.join(BUILT, oid, "cameras.json")))["picked"]
    v = dict(cams["V"]["view"])
    v2_ = dict(v)
    v2_["yaw"] = float(v["yaw"] + np.pi)
    return [v, v2_]


def render_output(model, oid, cond):
    glb = f"data/outputs/{model}_{TAG}/s0/{oid}_{cond}.glb"
    d = os.path.join(TMP, f"{model}_{oid}_{cond}")
    if not os.path.exists(glb):
        return None
    if not os.path.exists(os.path.join(d, "001.png")):
        try:
            render_object(glb, view_for(oid), d, res=A.res, face_ids=False)
        except RuntimeError as e:
            print(f"render failed for {glb}: {str(e)[:200]}")
            return None
    return [Image.open(os.path.join(d, f"{i:03d}.png")).convert("RGBA") for i in (0, 1)]


def thumb(img, size):
    if img is None:
        return Image.new("RGB", (size, size), (235, 235, 235))
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    bg.alpha_composite(img)
    return bg.convert("RGB").resize((size, size), Image.LANCZOS)


S = A.res
PAD, TXT = 6, 16
conds_by_model = {m: available_conds(m) for m in A.models}
n_in = len(INPUT_CONDS)
n_out = sum(len(c) for c in conds_by_model.values())
W = PAD + n_in * (S + PAD) + PAD + n_out * (2 * S + 2 * PAD) + PAD
H = PAD + 2 * TXT + len(IDS) * (S + TXT + PAD)
sheet = Image.new("RGB", (W, H), "white")
dr = ImageDraw.Draw(sheet)
x0 = PAD
for c in INPUT_CONDS:
    dr.text((x0 + 4, PAD), f"input {c}", fill="black")
    x0 += S + PAD
x0 += PAD
for m in A.models:
    for c in conds_by_model[m]:
        dr.text((x0 + 4, PAD), f"{m} {c}: V cam | far side", fill="black")
        x0 += 2 * S + 2 * PAD
for i, oid in enumerate(IDS):
    y = PAD + 2 * TXT + i * (S + TXT + PAD)
    x = PAD
    for c in INPUT_CONDS:
        p = os.path.join(RENDERS, "_flat", f"{oid}_{c}.png")
        sheet.paste(thumb(Image.open(p).convert("RGBA") if os.path.exists(p) else None, S), (x, y))
        x += S + PAD
    dr.text((PAD, y + S + 2), oid, fill="black")
    x += PAD
    for m in A.models:
        for c in conds_by_model[m]:
            ims = render_output(m, oid, c)
            sheet.paste(thumb(ims[0] if ims else None, S), (x, y))
            sheet.paste(thumb(ims[1] if ims else None, S), (x + S + PAD, y))
            dr.text((x + 4, y + S + 2), label(m, oid, c), fill="black")
            x += 2 * S + 2 * PAD
os.makedirs(os.path.dirname(OUT), exist_ok=True)
sheet.save(OUT)
print("wrote", OUT, sheet.size)
stage = os.environ.get("CS_STAGE")
if stage:
    d = os.path.join(stage, f"{TAG}_figs")
    os.makedirs(d, exist_ok=True)
    sheet.save(os.path.join(d, os.path.basename(OUT)))
