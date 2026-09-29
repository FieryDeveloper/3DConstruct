# Baseline: TripoSR

Feed-forward image-to-3D (triplane transformer + marching cubes). The fastest model we run: about 1 s per object on one RTX 6000 Ada.

| | |
|---|---|
| Upstream | [VAST-AI-Research/TripoSR](https://github.com/VAST-AI-Research/TripoSR), git submodule `TripoSR/` pinned at `107cefd` |
| Checkpoint | `stabilityai/TripoSR` (`model.ckpt`, downloaded to the HF cache on first run) |
| License | MIT (upstream) |
| Environment | `cs-triposr`: Python 3.10, torch 2.4.0 + cu121 (`environment.yml`, `install.sh`) |

## Files

- `run_triposr.py`: loads the model and converts RGBA renders to `.glb`. Preprocessing mirrors upstream `run.py`: `resize_foreground(0.85)`, then composite onto a 0.5-grey background. Marching-cubes resolution is 256.
- `install.sh`: builds the env. It includes the fixes needed on our cluster:
  - conda `gcc/gxx 11` (CUDA 12.1 rejects the system gcc 14)
  - `cmake<4`
  - an env `lib64 → lib` symlink so torch finds `libnvToolsExt`
  - building `torchmcubes` as **C++17** (its master targets C++20, where its `lerp()` collides with `std::lerp`)
- `environment.yml`: the exact exported environment.

## How we run it

```bash
source env/common.sh
export PATH=$CS_ENVS/cs-triposr/bin:$PATH
python baselines/triposr/run_triposr.py data/renders/<set>/*.png --out data/outputs/triposr_<set>
```

TripoSR is deterministic (there is no sampling), so seeds are irrelevant; we run it once per input.

## Our results

**GSO, 50 objects (`configs/subsets/gso_val50.txt`), 512 px renders at yaw 45° / pitch 20°**

| Alignment | Chamfer ↓ | F@0.01 ↑ | F@0.05 ↑ |
|---|---|---|---|
| none | 0.162 | 0.124 | 0.507 |
| 24-pose | 0.136 | 0.140 | 0.563 |
| 24-pose + ICP | **0.077** | **0.249** | **0.800** |

The outputs are rotated to the input camera's frame, which is why the ICP refinement matters.

**CounterShape pilot, 20 five-legged chairs**

| Condition | PDR | 5th-leg recall@0.02 |
|---|---|---|
| V (leg visible) | 0.453 | 0.227 |
| P (partly visible) | 0.461 | 0.196 |
| O (leg hidden) | 0.519 | 0.091 |
| C (4-leg chair shown) | 0.525 | 0.066 |
| **Δ_EU = PDR(O) − PDR(V)** | **+0.067** [+0.048, +0.086] | |

Raw per-output numbers are in `results/metrics/`.
