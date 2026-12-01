"""Hunyuan3D-2mini shape generation on RGBA renders -> .glb (geometry only)."""
import os
import sys

import torch
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "Hunyuan3D-2"))
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline  # noqa: E402


def load_pipeline():
    return Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
        "tencent/Hunyuan3D-2mini", subfolder="hunyuan3d-dit-v2-mini", use_safetensors=True)


def generate(pipe, image, seed=0, steps=30, cfg=None):
    """Return a trimesh.Trimesh. RGBA input: the pipeline's preprocessor uses the alpha matte directly.
    cfg: guidance_scale (pipeline default 5.0)."""
    kw = {} if cfg is None else {"guidance_scale": cfg}
    return pipe(image=image.convert("RGBA"), num_inference_steps=steps, octree_resolution=380, num_chunks=20000,
                generator=torch.manual_seed(seed), output_type="trimesh", **kw)[0]
