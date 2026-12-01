"""Run TRELLIS image-to-3D on RGBA renders -> .glb (to_glb geometry; texture optional) + raw mesh .ply."""
import argparse
import os
import sys
import time

os.environ.setdefault("ATTN_BACKEND", "flash-attn")
os.environ.setdefault("SPCONV_ALGO", "native")

import torch  # noqa: E402
import trimesh  # noqa: E402
from PIL import Image  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "TRELLIS"))
from trellis.pipelines import TrellisImageTo3DPipeline  # noqa: E402
from trellis.utils import postprocessing_utils  # noqa: E402


def load_pipeline(name="JeffreyXiang/TRELLIS-image-large"):
    pipe = TrellisImageTo3DPipeline.from_pretrained(name)
    pipe.cuda()
    return pipe


def geometry_glb(m, simplify=0.95):
    """Geometry-only equivalent of postprocessing_utils.to_glb: identical postprocess_mesh (simplify + hole
    filling) and the same z-up -> y-up rotation, but no xatlas parametrization / texture baking. xatlas spawns
    one thread per CPU core, which exceeds the per-user process limit on shared nodes; the metrics never use
    the texture."""
    import numpy as np
    v, f = postprocessing_utils.postprocess_mesh(
        m.vertices.cpu().numpy(), m.faces.cpu().numpy(), simplify=simplify > 0, simplify_ratio=simplify,
        fill_holes=True, fill_holes_max_hole_size=0.04, fill_holes_max_hole_nbe=int(250 * np.sqrt(1 - simplify)),
        fill_holes_resolution=1024, fill_holes_num_views=1000, debug=False, verbose=False)
    v = v @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])
    return trimesh.Trimesh(v, f, process=False)


def generate(pipe, image, seed=0, ss_steps=None, slat_steps=None, textured=False, cfg=None):
    """Return (postprocessed trimesh (textured glb if textured=True), raw trimesh.Trimesh).
    cfg: classifier-free guidance strength for both stages (pipeline default 5.0)."""
    ss = {} if ss_steps is None else {"steps": ss_steps}
    sl = {} if slat_steps is None else {"steps": slat_steps}
    if cfg is not None:
        ss["cfg_strength"] = sl["cfg_strength"] = cfg
    out = pipe.run(image, seed=seed, formats=["mesh", "gaussian"] if textured else ["mesh"],
                   sparse_structure_sampler_params=ss, slat_sampler_params=sl)
    m = out["mesh"][0]
    raw = trimesh.Trimesh(m.vertices.detach().cpu().numpy(), m.faces.detach().cpu().numpy(), process=False)
    if textured:
        glb = postprocessing_utils.to_glb(out["gaussian"][0], m, simplify=0.95, texture_size=1024, verbose=False)
    else:
        glb = geometry_glb(m)
    return glb, raw


def generate_multi(pipe, images, seed=0, cfg=None, mode="stochastic"):
    """Multi-image conditioning (TRELLIS run_multi_image): several views of the same object, no camera poses.
    mode 'stochastic' picks one view's condition per denoising step; 'multidiffusion' averages the views' predictions."""
    ss, sl = {}, {}
    if cfg is not None:
        ss["cfg_strength"] = sl["cfg_strength"] = cfg
    out = pipe.run_multi_image(list(images), seed=seed, formats=["mesh"], mode=mode,
                               sparse_structure_sampler_params=ss, slat_sampler_params=sl)
    m = out["mesh"][0]
    raw = trimesh.Trimesh(m.vertices.detach().cpu().numpy(), m.faces.detach().cpu().numpy(), process=False)
    return geometry_glb(m), raw


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--textured", action="store_true", help="bake a texture (xatlas + 100 views; slow, many threads)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    pipe = load_pipeline()
    for p in args.images:
        name = os.path.splitext(os.path.basename(p))[0]
        if os.path.exists(os.path.join(args.out, f"{name}.glb")):
            continue
        t = time.time()
        glb, raw = generate(pipe, Image.open(p), seed=args.seed, textured=args.textured)
        glb.export(os.path.join(args.out, f"{name}.glb"))
        raw.export(os.path.join(args.out, f"{name}_raw.ply"))
        print(f"{name}: {time.time() - t:.1f}s faces={len(raw.faces)}", flush=True)
        torch.cuda.empty_cache()
