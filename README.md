# 3DConstruct: CounterShape

**Prior or Pixels? Measuring category-prior dominance in single-image 3D generation.**

Image-to-3D models have seen thousands of four-legged chairs. Show them a chair with **five** legs: do they build what they see, or what they expect? CounterShape builds objects that are recognizable but geometrically atypical, from exact part-level ground truth. It renders each one from a camera where the anomaly is **visible** and one where it is **hidden**, and measures whether each model's output is closer to the counterfactual shape or to the category prior.

- 📄 **[PROPOSAL.md](PROPOSAL.md)**: research question, hypotheses, method, full experiment plan
- 🛠️ **[SETUP.md](SETUP.md)**: engineering spec and milestones M0–M7
- 📊 **[RESULTS.md](RESULTS.md)**: what we have run so far and what it means (plain language)
- 🧾 **[docs/decisions.md](docs/decisions.md)**: every design decision, with numbers

## Headline (eight categories, 30 sets, three models — 26 Nov 2026)

**Dataset: 623 counterfactual objects in 30 sets** (260 PartNet chairs in 8 families, 52 PartNet tables in 3, 40 PartNet mugs in 2, 40 PartNet lamps in 2, 40 PartNet faucets in 2, 40 procedural eyeglasses in 2, 40 PartNet bottles in 2, 40 PartNet scissors in 2, 20 procedural pilot chairs, 9 procedural cultural pairs, 42 damaged GSO scans), each with exact part-level ground truth and V/P/O/C renders; every first-wave set has an independent replication batch.

> **29 Nov:** a calibrated score on the edited part only (v2) is proposed to replace this table; it confirms the overall pattern but not every number below (e.g. the visibly missing table leg is 0 to 7 % repaired, not 38 %). See [results/region2/headline.md](results/region2/headline.md) and the update at the top of [RESULTS.md](RESULTS.md).

Normalized PDR: **0 = output copies what the image shows, 1 = output copies the typical object.** "V" = unusual part clearly visible, "C" = the typical object shown from the same camera. Full tables in [results/tables.md](results/tables.md).

| Axis | Set | Hunyuan3D-2mini V → C | TRELLIS V → C | TripoSR V → C | Where the prior wins |
|---|---|---|---|---|---|
| Extra part (5th leg) | 20 PartNet chairs | 0.27 → 0.78 | 0.31 → 0.74 | 0.41 → 0.67 | real vs procedural chairs; TripoSR |
| Shortened leg (dose-response) | 10 chairs × 4 magnitudes | 0.28 → 0.72 (50 %) | 0.30 → 0.66 (50 %) | 0.25 → 0.42 | **small deviations**: at 20 % half of the missing leg is restored |
| Missing armrest | 15 PartNet armchairs | 0.24 → 0.63 | 0.28 → 0.62 | 0.31 → 0.40 | partial visibility; a visibly missing arm stays missing (11 % put back) |
| Cultural object vs Western counterpart | 9 procedural pairs | 0.21 → 0.72 | 0.28 → 0.67 | 0.36 → 0.69 | **wok, kyusu, molcajete** |
| Damage on real scans (bite) | 20 GSO objects | 0.32 → 0.64 | 0.44 → 0.56 | 0.45 → 0.50 | **damage**: 40–54 % of a visible bite is filled back |
| Missing leg (three legs) | 20 PartNet chairs | 0.20 → 0.71 | 0.22 → 0.69 | 0.28 → 0.47 | hidden view: leg restored 60–80 %; visible: 3 % put back |
| One leg 2.6× thick | 20 PartNet chairs | 0.33 → 0.71 | 0.45 → 0.68 | 0.46 → 0.59 | **local proportion**: TRELLIS keeps only half the thick leg |
| Back tilted 30° / 1.6× taller | 20 + 20 PartNet chairs | 0.22 → 0.80 / 0.17 → 0.87 | 0.28 → 0.78 / 0.15 → 0.81 | 0.44 → 0.69 / 0.25 → 0.61 | nowhere: global shape changes are copied |
| Round legs (square → cylinder) | 20 PartNet chairs | 0.42 → 0.69 | 0.45 → 0.61 | 0.49 → 0.52 | below metric resolution (negative control) |
| Table with five legs | 20 PartNet tables | 0.35 → 0.84 | 0.41 → 0.81 | 0.56 → 0.67 | hidden view = canonical table; 89 % of the leg kept when visible |
| Table with three legs | 20 PartNet tables | 0.14 → 0.78 | 0.24 → 0.61 | 0.27 → 0.42 | **visibly missing table leg** 38 % repaired (chair: 3 %) |
| Table leg shortened to 65 % | 12 PartNet tables | 0.24 → 0.78 | 0.23 → 0.59 | 0.32 → 0.37 | 52 % of the short leg restored in plain view |
| Mug without handle | 20 PartNet mugs | 0.12 → 0.84 | 0.24 → 0.81 | 0.52 → 0.53 | nowhere: a cup is its own category, no prior to fight |
| Mug with two handles | 20 PartNet mugs | 0.14 (P) → 0.72 | 0.22 (P) → 0.54 | 0.69 → 0.68 | read at the partial view: 91 % of the 2nd handle kept |
| Lamp with a second shade / shade upside down | 20 + 20 PartNet lamps | 0.21 → 0.79 / 0.17 → 0.83 | 0.34 → 0.71 / 0.24 → 0.74 | 0.34 → 0.63 / 0.36 → 0.68 | nowhere when visible: 2nd shade kept 89 %, flipped shade kept 92 % (no hidden view exists) |
| Faucet with a second spout / spout pointing up | 20 + 20 PartNet faucets | 0.24 → 0.80 / 0.22 → 0.83 | 0.33 → 0.58 / 0.33 → 0.65 | 0.47 → 0.65 / 0.34 → 0.65 | hidden view: 2nd spout kept 78 % visible, 42 % hidden (Hunyuan 0.24 → 0.62) |
| Bottle with a second neck / neck off-centre | 20 + 20 PartNet bottles | 0.19 → 0.85 / 0.32 → 0.84 | 0.34 → 0.82 / 0.40 → 0.79 | 0.42 → 0.81 / 0.40 → 0.77 | **sharpest hidden-view result**: 2nd neck kept 93 % visible, 8 % hidden (Hunyuan 0.19 → 0.80); off-centre neck re-centred from an oblique view (86 %) |
| Scissors with a third blade / one blade 1.6× longer | 20 + 20 PartNet scissors | 0.41 → 0.61 / 0.46 → 0.70 | 0.44 → 0.57 / 0.33 → 0.49 | 0.46 → 0.56 / 0.49 → 0.59 | below metric resolution (thin coplanar blades, small in frame); visible anomaly copied (3rd blade kept 85 %) |
| Eyeglasses with three lenses / one lens missing | 20 + 20 procedural frames | 0.11 → 0.87 / 0.31 → 0.82 | 0.13 → 0.86 / 0.38 → 0.78 | 0.40 → 0.49 / 0.49 → 0.62 | 3rd lens kept 99 %; **missing lens 29 % rebuilt in plain view** (broken-object repair); TripoSR cannot build wire frames at all |

Models build what they see when the unusual part is salient, fall back on the typical object when it is hidden, and "correct" small *local* deviations and damage even when they are in plain view; global changes (a tilted or taller back) are copied almost perfectly. The prior is a *category* prior: it acts when the counterfactual leaves a familiar category (a three-legged table looks broken and is repaired) and not when it lands in another one (a handle-less mug is a cup). Replication batches on fresh objects reproduce every first-wave number (RESULTS.md §3.6). See [RESULTS.md](RESULTS.md).

![dose-response](results/shortleg/m6_shortleg_dose.png)

## Update 2 Dec 2026: two input views, and dose-response on four more axes

Two more experiments on the same objects, 29 GPU jobs, zero scoring errors. Full write-up with every storage path: [results/wave4/README.md](results/wave4/README.md); sections 3.10 and 3.11 of [RESULTS.md](RESULTS.md). Scores below are the calibrated region score v2 (1 = built the edit as shown, 0 = typical part).

- **Two views settle what the hidden-view result means.** TRELLIS given the edit view *and* the far side builds the edit in 15 of 15 sets (N − O = +0.36; three-legged chairs 0.97 against 0.36 hidden). The fallback to the typical object under O is prior use in the absence of evidence, not a limit of one-image conditioning. A second confirming view changes nothing on average (M − V = +0.02), so the single-view numbers are a fair measure of the prior. Exception that proves it: the two-handled mug, whose V camera hides the original handle, goes 0.26 to 0.63 with two views. And a new failure mode: two views of a two-necked bottle become two or three ordinary bottles (0.70 to 0.55).
- **Small deviations are not "corrected" on four more axes.** A leg 60 % thicker, a back 15 % taller, a back tilted 10° and a neck 0.2 widths off-centre are kept at the weakest magnitude the metric resolves (Hunyuan 0.75 to 0.92, TRELLIS 0.70 to 0.86). Only the shortened leg, which makes a chair that cannot stand, is partly restored at small doses. The prior repairs what looks broken and leaves style alone.
- **Metric floor measured:** below about a 1.6× local change the region score cannot be calibrated (0 of 20 chairs at 1.3× leg thickness); only whole-object PDR remains there.

![two-view conditioning](results/mv/mv.png)
![dose-response on four axes](results/dose/dose.png)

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
results/              per-set figures, summaries, per-object rows (results/rows) and tables.md
results_figures/      September pilot figures
tools/                nprocs_shim.c (LD_PRELOAD CPU-count shim for process-capped nodes)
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
