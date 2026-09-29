# Baseline: Hunyuan3D-2mini

Native 3D latent generation with a different tokenizer from TRELLIS: a VecSet (ShapeVAE) latent with a flow-matching DiT. We use **shape generation only** (`hy3dgen.shapegen`); texture painting is not needed for geometric metrics. About 17 s per object on one RTX 6000 Ada.

| | |
|---|---|
| Upstream | [Tencent/Hunyuan3D-2](https://github.com/Tencent/Hunyuan3D-2), git submodule `Hunyuan3D-2/` pinned at `f8db630` |
| Checkpoint | `tencent/Hunyuan3D-2mini`, subfolder `hunyuan3d-dit-v2-mini` (fp16 safetensors) |
| License | Tencent Hunyuan 3D 2.0 Community License (upstream). Referenced as a submodule, not redistributed; check its territory and use terms before use |
| Environment | `cs-hunyuan`: Python 3.10, torch 2.4.0 + cu121, **transformers 4.49.0**, diffusers 0.31.0 (`environment.yml`, `install.sh`) |

## Files

- `run_hunyuan.py`: `Hunyuan3DDiTFlowMatchingPipeline` with 30 steps, `octree_resolution=380`, `num_chunks=20000`, and `torch.manual_seed(seed)`, producing a `trimesh`. The input is passed as RGBA, so the pipeline's preprocessor uses the alpha matte.
- `install.sh`: installs upstream `requirements.txt` plus `pip install -e .`. **The pins matter:** upstream leaves `transformers` unpinned, and 5.x disables itself under torch 2.4, after which the DINOv2 image encoder fails to load with a misleading "PyTorch not found" error. `hy3dgen` needs `transformers>=4.48`, so we pin 4.49.0.
- `environment.yml`: the exact exported environment.

## How we run it

`run_hunyuan.py` exposes `load_pipeline()` / `generate()`; the batch driver is `scripts/m6_generate.py --model hunyuan`.

## Our results

**CounterShape pilot, 20 five-legged chairs × 3 seeds**

| Condition | PDR | 5th-leg recall@0.02 |
|---|---|---|
| V (leg visible) | 0.383 | 0.438 |
| P (partly visible) | 0.373 | 0.448 |
| O (leg hidden) | 0.570 | 0.077 |
| C (4-leg chair shown) | 0.577 | 0.079 |
| **Δ_EU = PDR(O) − PDR(V)** | **+0.187** [+0.168, +0.207] | |

This is the largest evidence-use gap of the three models, and the highest fifth-leg recall when the leg is visible.

Not yet evaluated on GSO val50.
