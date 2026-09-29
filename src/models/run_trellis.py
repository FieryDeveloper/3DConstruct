"""Run TRELLIS image-to-3D on RGBA renders -> .glb (via postprocessing_utils.to_glb) + raw mesh .ply."""
import argparse
import os
import sys
import time

os.environ.setdefault("ATTN_BACKEND", "flash-attn")
os.environ.setdefault("SPCONV_ALGO", "native")

import torch  # noqa: E402
import trimesh  # noqa: E402
from PIL import Image  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "third_party", "TRELLIS"))
from trellis.pipelines import TrellisImageTo3DPipeline  # noqa: E402
from trellis.utils import postprocessing_utils  # noqa: E402


def load_pipeline(name="JeffreyXiang/TRELLIS-image-large"):
    pipe = TrellisImageTo3DPipeline.from_pretrained(name)
    pipe.cuda()
    return pipe


def generate(pipe, image, seed=0, ss_steps=None, slat_steps=None, textured=True):
    """Return (glb trimesh.Scene or None, raw trimesh.Trimesh)."""
    ss = {} if ss_steps is None else {"steps": ss_steps}
    sl = {} if slat_steps is None else {"steps": slat_steps}
    out = pipe.run(image, seed=seed, formats=["mesh", "gaussian"] if textured else ["mesh"],
                   sparse_structure_sampler_params=ss, slat_sampler_params=sl)
    m = out["mesh"][0]
    raw = trimesh.Trimesh(m.vertices.detach().cpu().numpy(), m.faces.detach().cpu().numpy(), process=False)
    glb = postprocessing_utils.to_glb(out["gaussian"][0], m, simplify=0.95, texture_size=1024, verbose=False) if textured else None
    return glb, raw


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    pipe = load_pipeline()
    for p in args.images:
        name = os.path.splitext(os.path.basename(p))[0]
        if os.path.exists(os.path.join(args.out, f"{name}.glb")):
            continue
        t = time.time()
        glb, raw = generate(pipe, Image.open(p), seed=args.seed)
        glb.export(os.path.join(args.out, f"{name}.glb"))
        raw.export(os.path.join(args.out, f"{name}_raw.ply"))
        print(f"{name}: {time.time() - t:.1f}s faces={len(raw.faces)}", flush=True)
        torch.cuda.empty_cache()
