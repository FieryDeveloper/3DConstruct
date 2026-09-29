# 3DConstruct: CounterShape

**Prior or Pixels? Measuring category-prior dominance in single-image 3D generation.**

Image-to-3D models have seen thousands of four-legged chairs. Show them a chair with **five** legs: do they build what they see, or what they expect? CounterShape builds objects that are recognizable but geometrically atypical, from exact part-level ground truth. It renders each one from a camera where the anomaly is **visible** and one where it is **hidden**, and measures whether each model's output is closer to the counterfactual shape or to the category prior.

- 📄 **[PROPOSAL.md](PROPOSAL.md)**: research question, hypotheses, method, full experiment plan
- 🛠️ **[SETUP.md](SETUP.md)**: engineering spec and milestones M0–M7
- 📊 **[RESULTS.md](RESULTS.md)**: what we have run so far and what it means (plain language)
- 🧾 **[docs/decisions.md](docs/decisions.md)**: every design decision, with numbers

## Headline (pilot, 20 procedural five-legged chairs)

| Model | PDR, leg visible | PDR, leg hidden | Δ_EU (evidence-use gap) | 5th-leg recall, visible |
|---|---|---|---|---|
| TripoSR | 0.45 | 0.52 | +0.07 | 23% |
| TRELLIS | 0.39 | 0.56 | +0.16 | 40% |
| Hunyuan3D-2mini | 0.38 | 0.57 | +0.19 | 44% |

All three models respond to visible evidence, but even the best rebuilds under half of the visible fifth leg. See [RESULTS.md](RESULTS.md). These are pilot numbers; the PartNet re-run is next.

![M6 pilot result](results_figures/m6_pdr.png)

## Repository layout

```
baselines/            one folder per model we evaluate
  triposr/            run_triposr.py, install.sh, environment.yml, README (+ TripoSR submodule)
  trellis/            run_trellis.py, install.sh, environment.yml, README (+ TRELLIS submodule)
  hunyuan/            run_hunyuan.py, install.sh, environment.yml, README (+ Hunyuan3D-2 submodule)
src/
  grammar/            violation spec schema, whitelisted part operations, proposal gatekeeper
  build/              PartNet loader, procedural chairs, counterfactual builder, validation gates
  render/             TRELLIS-matched Blender script, camera model, nvdiffrast visibility, camera search
  metrics/            normalization, Chamfer/F-score, 24-pose + ICP alignment, PDR
  gates/ interventions/ analysis/    stubs for M7+ (VLM gates, I1–I3, timestep PDR)
scripts/              milestone drivers (m0 … m6) and the SLURM job files we ran
tests/                alignment, visibility, and PDR unit tests
configs/              categories, camera-search thresholds, frozen object-ID subsets
env/common.sh         shared environment variables (caches, CUDA arch, attention backend)
results/metrics/      small JSON outputs behind every number in RESULTS.md
results_figures/      figures used in RESULTS.md
docs/                 decisions, blockers, compute log
```

Not in git: datasets (`data/raw`), renders, generated meshes, model checkpoints, built CUDA extensions (`third_party/`).

## Quickstart

```bash
git clone --recurse-submodules https://github.com/FieryDeveloper/3DConstruct.git
cd 3DConstruct
# edit env/common.sh (CS_ROOT, cache dirs) for your machine, then build one env per model:
bash baselines/triposr/install.sh
bash baselines/trellis/install.sh
bash baselines/hunyuan/install.sh
# data: GSO subset (for M0–M3)
python scripts/download_gso.py --ids configs/subsets/gso_val50.txt
# milestones: see scripts/m*.sbatch for the exact commands we ran (SLURM, one node)
python -m pytest tests/
```

Blender 3.0.1 (the version TRELLIS renders with) is expected at `$CS_BLENDER`, default `/playpen/guam/tools/blender-3.0.1-linux-x64/blender`.

Hardware used: RTX 6000 Ada 48 GB (sm_89); everything is inference on released checkpoints. The pilot M0–M6 took about 7 GPU-hours.
