"""Input-resolution ablation: downsample the V render to N px and back up (same size, less detail).

  python scripts/degrade_inputs.py --tag bottle_2neck --ids configs/ablation/bottle_2neck.txt --px 128 64

Writes data/renders/<tag>_res<N>/_flat/<oid>_V.png (RGBA, alpha degraded the same way).
"""
import argparse
import os

from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--ids", required=True)
ap.add_argument("--px", type=int, nargs="+", default=[128, 64])
args = ap.parse_args()
for oid in open(args.ids).read().split():
    src = f"data/renders/{args.tag}/_flat/{oid}_V.png"
    if not os.path.exists(src):
        continue
    im = Image.open(src).convert("RGBA")
    for n in args.px:
        d = f"data/renders/{args.tag}_res{n}/_flat"
        os.makedirs(d, exist_ok=True)
        im.resize((n, n), Image.BILINEAR).resize(im.size, Image.BILINEAR).save(f"{d}/{oid}_V.png")
print(args.tag, "done")
