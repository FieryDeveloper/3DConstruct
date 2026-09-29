"""Run TripoSR on RGBA renders -> .glb meshes. Mirrors TripoSR/run.py preprocessing."""
import argparse
import os
import sys
import time

import numpy as np
import torch
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "third_party", "TripoSR"))
from tsr.system import TSR  # noqa: E402
from tsr.utils import resize_foreground  # noqa: E402


def preprocess(path, fg_ratio=0.85):
    img = resize_foreground(Image.open(path).convert("RGBA"), fg_ratio)
    arr = np.asarray(img).astype(np.float32) / 255.0
    arr = arr[..., :3] * arr[..., 3:4] + (1 - arr[..., 3:4]) * 0.5
    return Image.fromarray((arr * 255.0).astype(np.uint8))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--out", default="data/outputs/triposr")
    ap.add_argument("--mc-resolution", type=int, default=256)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    model = TSR.from_pretrained("stabilityai/TripoSR", config_name="config.yaml", weight_name="model.ckpt")
    model.renderer.set_chunk_size(8192)
    model.to("cuda")
    for p in args.images:
        t = time.time()
        with torch.no_grad():
            codes = model([preprocess(p)], device="cuda")
        mesh = model.extract_mesh(codes, True, resolution=args.mc_resolution)[0]
        name = os.path.splitext(os.path.basename(p))[0]
        mesh.export(os.path.join(args.out, f"{name}.glb"))
        print(f"{name}: {time.time() - t:.1f}s", flush=True)
