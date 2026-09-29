# Baseline: TRELLIS

Native 3D latent generation: a two-stage rectified-flow model over a sparse structured latent (SLAT). This is the **primary baseline**, and the model whose sampler the planned interventions I1/I2 will modify. About 17 s per object on one RTX 6000 Ada.

| | |
|---|---|
| Upstream | [microsoft/TRELLIS](https://github.com/microsoft/TRELLIS), git submodule `TRELLIS/` pinned at `442aa1e` |
| Checkpoint | `JeffreyXiang/TRELLIS-image-large` |
| License | MIT (upstream) |
| Environment | `cs-trellis`: Python 3.10, torch 2.4.0 + cu121, flash-attn 2.6.3, xformers 0.0.27.post2, spconv-cu120, kaolin, nvdiffrast, diffoctreerast, diff-gaussian-rasterization (`environment.yml`, `install.sh`) |

## Files

- `run_trellis.py`: `TrellisImageTo3DPipeline` → `postprocessing_utils.to_glb(simplify=0.95, texture_size=1024)` gives the `.glb` we evaluate. It also saves the un-postprocessed mesh (`*_raw.ply`). Settings: `ATTN_BACKEND=flash-attn`, `SPCONV_ALGO=native`. Input is RGBA; TRELLIS's own preprocessing uses the alpha matte.
- `install.sh`: reproduces upstream `setup.sh --basic --xformers --flash-attn --diffoctreerast --spconv --mipgaussian --kaolin --nvdiffrast` step by step. Upstream's script gates every CUDA extension on `torch.cuda.is_available()`, so it silently installs nothing on a CPU build node. Our script also:
  - builds for `TORCH_CUDA_ARCH_LIST="8.6;8.9"`
  - uses conda gcc 11
  - installs a prebuilt flash-attn wheel
- `environment.yml`: the exact exported environment.

The Blender render harness in `src/render/blender_script.py` is a port of this repo's `dataset_toolkits/blender_script/render.py`, so our input images match TRELLIS's training renders.

## How we run it

```bash
source env/common.sh
export PATH=$CS_ENVS/cs-trellis/bin:$PATH
python baselines/trellis/run_trellis.py data/renders/<set>/*.png --out data/outputs/trellis_<set> --seed 0
```

## Our results

**GSO, 50 objects, 24-pose + ICP alignment**

| Input renders | Chamfer ↓ | F@0.01 ↑ | F@0.05 ↑ |
|---|---|---|---|
| simple pyrender, 512 px (`to_glb`) | **0.0337** | **0.579** | **0.964** |
| simple pyrender, 512 px (raw mesh) | 0.0356 | 0.563 | 0.959 |
| Blender harness, 512 px | 0.0410 | 0.507 | 0.951 |
| Blender harness, 1024 px | 0.0255 | — | — |

- TRELLIS is 2.3× better than TripoSR (0.077) on identical inputs.
- The 512 px harness gap is not significant: paired 95% CI [−0.001, +0.018], and it comes from 3 of 50 objects.
- 1024 px, TRELLIS's own conditioning-render resolution, is significantly better (−24%).

**CounterShape pilot, 20 five-legged chairs × 3 seeds**

| Condition | PDR | 5th-leg recall@0.02 |
|---|---|---|
| V (leg visible) | 0.394 | 0.400 |
| P (partly visible) | 0.389 | 0.389 |
| O (leg hidden) | 0.555 | 0.096 |
| C (4-leg chair shown) | 0.564 | 0.075 |
| **Δ_EU = PDR(O) − PDR(V)** | **+0.161** [+0.140, +0.184] | |
