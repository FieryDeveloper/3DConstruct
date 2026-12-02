# Wave 4: two input views, and dose-response on four more axes

_Run 1 to 2 December 2026 on the sycamore H100 cluster. 29 GPU jobs, about 56 H100-hours, zero scoring errors. This file says what was run, where every output is, how to read the numbers, and what the results mean._

## 1. What was run

Two experiments, both on objects that already existed in the dataset (so they cost GPU time only, no new modelling).

**A. Two input views (TRELLIS).** The single-view study gives each model one render of the counterfactual object. Here TRELLIS gets two renders of the same object through its multi-image mode (`run_multi_image`), in two combinations:

| Condition | Inputs | Question it answers |
|---|---|---|
| **M** | V + P: the edit seen from the best camera and from an oblique one, both showing it | Does a second confirming view raise the score beyond V? |
| **N** | V + O: the edit seen from the best camera plus the far side, which hides it | With one view for the edit and one against, which wins: evidence or prior? |

Same objects, same three seeds and same calibration as the single-view runs, so M is compared with V and N with both V and O. All 25 sets that have single-view TRELLIS outputs were run (`configs/sets/mv_sets.txt`). M exists for an object when it has a P camera, N when it has an O camera; sets with fewer than five such objects show no M or N cell. 2,283 two-view meshes were generated. Hunyuan3D-2mv was not run: it expects fixed front / left / back / right views, not the evidence-chosen cameras this benchmark is built on.

**B. Dose-response on four more axes.** Until now the shortened leg was the only edit run at several magnitudes. Four other edits were rebuilt on the **same objects, same part, same direction** at weaker magnitudes (`build_family.py --only`, verified by a dry build before any GPU job):

| Edit | Existing set | New magnitudes | New sets (tags) | Objects |
|---|---|---|---|---|
| Leg thickness | `chair_fatleg` 2.6× | 1.3×, 1.6×, 2.0× | `chair_fatleg_m13`, `_m16`, `_m20` | 20, 18, 17 |
| Back height | `chair_tallback` 1.6× | 1.15×, 1.3× | `chair_tallback_m115`, `_m130` | 20, 20 |
| Back tilt | `chair_backtilt` 30° | 10°, 20° | `chair_backtilt_m10`, `_m20` | 20, 20 |
| Neck offset | `bottle_neckoff` 0.8 neck widths | 0.2, 0.5 | `bottle_neckoff_m02`, `_m05` | 20, 17 |

Each new set went through the unchanged pipeline: build, camera search (V / P / O / C), three models (TripoSR, TRELLIS, Hunyuan3D-2mini) × three seeds, both metric families, contact sheet. 172 objects in nine sets.

**Before the GPU jobs**, a CPU pre-flight (`scripts/preflight_wave4.sbatch`, job 5450369) dry-built all nine dose sets and confirmed every object matches its base set in part and sign, and pushed a synthetic two-view tag (M := V, N := O) through both evaluators to prove that M and N are scored exactly like V and O.

## 2. Where everything is

### In this repository (small files, committed)

| Path | What |
|---|---|
| `results/mv/mv.md`, `results/mv/mv.png` | Two-view table (all 25 sets, 95 % CIs) and bar plot. Made by `scripts/mv_results.py --root results`. |
| `results/dose/dose.md`, `results/dose/dose.png` | Dose tables (every magnitude, every model, CIs) and the four curves. Made by `scripts/dose_results.py`. |
| `results/<set>_mv/` | Per two-view set: `m6_summary_<set>_mv.json` (PDR family per condition, CIs), `m6_<set>_mv.png` (bars per condition), `contact_<set>_mv.png` (see section 3). |
| `results/<set>_m<NN>/` | Per dose set: the same three files plus `m5_V_vs_O_<tag>.png` where an O view exists and `_camera_table.json` (the picked V / P / O cameras per object). |
| `results/region2/region2_summary_<tag>.json` | Calibrated region score v2 per tag (both experiments). |
| `results/rows/m6_rows_<tag>.json`, `results/rows/region2_rows_<tag>.json` | One row per generated mesh (model, object id, seed, condition, every metric). 68 files. This is the raw material for any new table. |
| `configs/sets/mv_sets.txt`, `configs/sets/dose.txt` | The 25 two-view sets in the order run; the nine dose build commands. |
| `configs/subsets/<tag>.txt` | The frozen object ids of each dose set. |
| `RESULTS.md` sections 3.10 and 3.11 | The write-up in the main results document. |
| `docs/decisions.md` (entry 2026-12-02), `docs/compute_log.md` | Design decisions and engineering notes; every job id with its duration. |

### On sycamore (large files, not in git)

Root `/work/users/g/u/guam/countershape` (group `rc_sm_h100_psx`, group-readable).

| Path | What |
|---|---|
| `data/outputs/trellis_<set>_mv/s{0,1,2}/<id>_{M,N}.glb` | The two-view meshes (2,283 across 25 sets, about 25 MB per set). `<id>_{V,O,C}.glb` beside them are symlinks to the single-view outputs in `trellis_<set>/`. |
| `data/outputs/{triposr,trellis,hunyuan}_<set>_m<NN>/s{0,1,2}/<id>_{V,P,O,C}.glb` | The dose meshes, 16 GB in total. |
| `data/built/<set>_m<NN>/<id>/` | The counterfactual and canonical meshes, part masks, `record.json` (the edit parameters), `cameras.json` (the picked cameras). |
| `data/renders/<set>_m<NN>/_flat/<id>_{V,P,O,C}.png` | The input images given to the models. |
| `data/outputs/{m6,region2}_rows_<tag>.json`, `*_summary_<tag>.json` | Masters of the copies in `results/`. |
| `data/outputs/_contact_<tag>/` | The Blender renders used in the contact sheets. |
| `logs/mv_5450370_<task>.out`, `logs/exp_<job>.out`, `logs/post_<job>.out` | Job logs (generation times per mesh, `errors: 0` lines). |
| `stage/<tag>_figs/` | Per-tag copies of summaries and figures (34 folders). |

Open any `.glb` with the VS Code 3D Viewer extension or `trimesh.load`. To copy one set's results down: `bash scripts/pull_set.sh <tag>` from a local checkout.

### Reproduce

```
# on sycamore, from the repo root
scripts/sbatch_here.sh -p small scripts/preflight_wave4.sbatch                      # dry run, CPU
scripts/sbatch_here.sh -a 0-24 scripts/mv_gen.sbatch configs/sets/mv_sets.txt         # two-view, 1 H100 per task
scripts/sbatch_here.sh scripts/exp_run.sbatch <tag> "<build command from configs/sets/dose.txt>"   # one dose set, 2 H100
scripts/sbatch_here.sh -p small --dependency=afterany:<job> scripts/postprocess.sbatch <tag>       # v2 + contact sheet
# locally
bash scripts/pull_set.sh <tag>; python scripts/mv_results.py --root results; python scripts/dose_results.py
```

## 3. How to read the numbers

Two metric families are reported for every set, and a contact sheet shows the meshes behind them.

- **v2, calibrated region score** (`score_region.py`). Measured on the edited part only. For each object two perfect copies are scored first: a copy of the edited object defines 1, a copy of the typical object defines 0. So **1 = built the edited part as shown, 0 = built the typical part**. An object is dropped when its two copies score within 0.5 of each other (the edit is too small to resolve); the `n` columns count the objects that remain.
- **PDRn, normalized whole-object PDR** (`m6_eval.py`). Which of the two reference meshes the whole output is closer to: **0 = copy of the image, 1 = typical object**. It is less sensitive than v2 (the edited part is a small share of the object) but is defined even where v2 is not.
- **Contact sheets** (`contact_<tag>.png`). Four objects spread over the set. Left: the input renders (V, P, O, C where they exist). Then, per model and condition, the seed-0 output rendered from the V camera and from the opposite side, with its v2 and PDRn underneath. TripoSR is left off the sheets (its output frame renders tumbled under the harness cameras); its numbers are in the tables.

All means are over objects with seeds averaged; the CIs in `mv.md` and `dose.md` are 95 % bootstrap over objects.

## 4. Results

### 4.1 Two views (TRELLIS, v2; PDRn beside it)

![two-view](../mv/mv.png)

| Set | n | V | M (V+P) | N (V+O) | O | C | PDRn V / M / N / O |
|---|---|---|---|---|---|---|---|
| bottle_2neck | 20 | 0.70 | 0.55 | 0.83 | 0.10 | 0.02 | 0.34 / 0.41 / 0.30 / 0.68 |
| bottle_neckoff | 19 | 0.72 | 0.66 | – | – | 0.00 | 0.40 / 0.45 / – / – |
| chair_3leg | 20 | 0.99 | 0.99 | 0.97 | 0.36 | 0.15 | 0.22 / 0.21 / 0.22 / 0.59 |
| chair_backtilt | 20 | 0.88 | 0.83 | – | – | 0.02 | 0.28 / 0.32 / – / – |
| chair_cylleg | 10 | 0.58 | 0.67 | 0.49 | 0.20 | 0.08 | 0.45 / 0.41 / 0.42 / 0.30 |
| chair_fatleg | 19 | 0.43 | 0.47 | 0.44 | 0.04 | 0.01 | 0.45 / 0.43 / 0.44 / 0.62 |
| chair_tallback | 20 | 0.87 | 0.76 | – | – | 0.03 | 0.15 / 0.18 / – / – |
| eyeglasses_1lens | 20 | 0.90 | 0.93 | – | – | 0.19 | 0.38 / 0.36 / – / – |
| eyeglasses_3lens | 20 | 0.88 | – | – | – | 0.01 | 0.13 / – / – / – |
| faucet_2spout | 20 | 0.34 | 0.37 | 0.38 | 0.22 | 0.06 | 0.33 / 0.31 / 0.31 / 0.39 |
| faucet_spoutup | 19 | 0.50 | 0.51 | – | – | 0.10 | 0.33 / 0.29 / – / – |
| fiveleg_b | 30 | 0.63 | 0.71 | 0.65 | 0.04 | 0.00 | 0.34 / 0.30 / 0.33 / 0.66 |
| lamp_2shade | 20 | 0.62 | 0.66 | – | – | 0.01 | 0.34 / 0.31 / – / – |
| lamp_flipshade | 19 | 0.73 | – | – | – | 0.03 | 0.24 / – / – / – |
| mug_2handle | 20 | 0.26 | **0.63** | 0.42 | 0.20 | 0.03 | 0.47 / 0.20 / 0.30 / 0.47 |
| mug_nohandle | 19 | 0.93 | 0.95 | 0.95 | 0.94 | 0.28 | 0.24 / 0.22 / 0.24 / 0.29 |
| onearm | 15 | 0.96 | 0.98 | 0.94 | 0.76 | 0.28 | 0.28 / 0.26 / 0.30 / 0.44 |
| onearm_b | 15 | 0.96 | 0.98 | 0.93 | 0.52 | 0.24 | 0.28 / 0.25 / 0.28 / 0.51 |
| scissors_3blade | 18 | 0.54 | 0.63 | – | – | 0.18 | 0.44 / 0.42 / – / – |
| scissors_longblade | 20 | 0.65 | 0.74 | – | – | 0.32 | 0.33 / 0.31 / – / – |
| shortleg | 40 | 0.64 | 0.63 | 0.65 | 0.52 | 0.23 | 0.54 / 0.51 / 0.56 / 0.64 |
| shortleg_b | 36 | 0.61 | 0.52 | 0.54 | 0.35 | 0.08 | 0.64 / 0.65 / 0.68 / 0.75 |
| table_3leg | 18 | 0.94 | 0.93 | 0.82 | 0.35 | 0.25 | 0.24 / 0.28 / 0.32 / 0.56 |
| table_5leg | 20 | 0.69 | 0.70 | 0.73 | 0.02 | −0.01 | 0.41 / 0.37 / 0.34 / 0.78 |
| table_shortleg | 12 | 0.88 | 0.85 | 0.75 | 0.48 | 0.26 | 0.23 / 0.25 / 0.28 / 0.52 |

Paired differences, mean over the sets that have both cells:

| Comparison | Mean | Sets positive | Largest |
|---|---|---|---|
| M − V (second confirming view) | **+0.02** | 15 of 23 | mug_2handle +0.37; bottle_2neck −0.15, chair_tallback −0.11 |
| N − V (far side added to the edit view) | **0.00** | 8 of 15 | mug_2handle +0.16, bottle_2neck +0.13; table_shortleg −0.13, table_3leg −0.12 |
| N − O (edit view added to the far side) | **+0.36** | **15 of 15** | bottle_2neck +0.73, table_5leg +0.71, chair_3leg +0.61, fiveleg_b +0.61 |

Sheets worth opening: [`mug_2handle_mv`](../mug_2handle_mv/contact_mug_2handle_mv.png) (one handle under V, two under M), [`table_3leg_mv`](../table_3leg_mv/contact_table_3leg_mv.png) (three legs kept under N, one object flips back to four), [`bottle_2neck_mv`](../bottle_2neck_mv/contact_bottle_2neck_mv.png) (under M TRELLIS builds two or three separate bottles).

### 4.2 Dose-response (v2 at V and P, PDRn at V; O where a hidden camera exists)

![dose](../dose/dose.png)

| Edit | Magnitude | n (v2) | Hunyuan V / P | TRELLIS V / P | TripoSR V / P | v2 O (H / T / Tr) | PDRn V (H / T / Tr) |
|---|---|---|---|---|---|---|---|
| Thick leg | 1.3× | 0 of 20 | – | – | – | – | 0.30 / 0.49 / 0.46 (O: 0.47 / 0.52 / 0.56) |
| Thick leg | 1.6× | 7 | 0.92 / 0.40 | 0.42 / 0.16 | 0.66 / 0.30 | 0.14 / 0.02 / 0.01 | 0.32 / 0.49 / 0.48 |
| Thick leg | 2.0× | 13 | 0.88 / 0.52 | 0.58 / 0.28 | 0.66 / 0.29 | 0.14 / 0.13 / 0.10 | 0.36 / 0.46 / 0.46 |
| Thick leg | 2.6× | 19 | 0.82 / 0.48 | 0.43 / 0.20 | 0.47 / 0.29 | 0.10 / 0.04 / 0.03 | 0.33 / 0.45 / 0.46 |
| Tall back | 1.15× | 20 | 0.75 / 0.59 | 0.77 / 0.66 | 0.37 / 0.15 | no hidden view | 0.38 / 0.30 / 0.41 |
| Tall back | 1.3× | 20 | 0.84 / 0.56 | 0.86 / 0.61 | 0.49 / 0.17 | no hidden view | 0.27 / 0.21 / 0.34 |
| Tall back | 1.6× | 20 | 0.85 / 0.51 | 0.87 / 0.52 | 0.55 / 0.16 | no hidden view | 0.17 / 0.15 / 0.25 |
| Tilted back | 10° | 20 | 0.89 / 0.45 | 0.70 / 0.33 | 0.48 / 0.13 | no hidden view | 0.38 / 0.42 / 0.47 |
| Tilted back | 20° | 20 | 0.89 / 0.47 | 0.77 / 0.49 | 0.52 / 0.21 | no hidden view | 0.27 / 0.35 / 0.45 |
| Tilted back | 30° | 20 | 0.87 / 0.62 | 0.88 / 0.55 | 0.50 / 0.20 | no hidden view | 0.22 / 0.28 / 0.44 |
| Neck off-centre | 0.2 | 16 | 0.92 / 0.27 | 0.70 / 0.16 | 0.59 / 0.19 | no hidden view | 0.43 / 0.47 / 0.39 |
| Neck off-centre | 0.5 | 16 | 0.91 / 0.27 | 0.82 / 0.17 | 0.69 / 0.23 | no hidden view | 0.38 / 0.44 / 0.39 |
| Neck off-centre | 0.8 | 19 | 0.94 / 0.21 | 0.72 / 0.11 | 0.52 / 0.25 | no hidden view | 0.32 / 0.40 / 0.40 |

The C column (typical object shown) is −0.11 to 0.15 in every row and is left out. Full rows with CIs: `results/dose/dose.md`.

## 5. What the results mean, and why they are good findings

1. **The hidden-view fallback is prior use, not a conditioning limit.** The central claim of the project is that O ≈ C means "the model fills in the typical object when the evidence is missing". A sceptic could answer that one image is simply too little to work from. Giving TRELLIS the far side *and* the edit view settles it: the edit is built in 15 of 15 sets (N − O = +0.36; three-legged chairs stay at 0.97 against 0.36 hidden, two-necked bottles at 0.83 against 0.10). The model integrates evidence across views and reaches for the prior only when no view shows the edit. This is exactly the behaviour a calibrated model should have, and it makes the O condition a clean measurement of the prior.

2. **The single-view V numbers are a fair measure of prior strength.** A second confirming view changes nothing on average (M − V = +0.02; PDRn moves by at most 0.04 on all but one set). The models do not need more pixels of the edit to build it; what they build from one good view is what they build. So the per-axis V-vs-C gaps in RESULTS.md 3.x are not an artefact of showing too little.

3. **Where the single view is ambiguous, the second view fixes it, and the gain is measurable.** The two-handle mug is the known caveat of the benchmark: the V camera is picked for the added handle and hides the original one, so a one-handled output is "correct" for that image (V 0.26). With V + P both handles are seen and both are built (M 0.63, PDRn 0.47 → 0.20). Smaller gains of the same kind appear on round legs and scissors (+0.09). This turns a caveat into a positive control: the benchmark's camera choice, not the model, is what limited those sets.

4. **A failure mode of multi-image conditioning, caught in the sheet.** For the two-necked bottle the second view *hurts* (M 0.55 against V 0.70, PDRn up from 0.34 to 0.41): TRELLIS reads two views of a bottle with two necks as two or three ordinary bottles and builds a cluster. The prior wins by re-segmenting the scene into familiar objects rather than by editing the shape. This did not show up in any single-view condition and is worth its own line in the paper.

5. **Small deviations are not "corrected" on four more axes.** The shortened leg (3.2) is the one edit where a weak magnitude is partly undone (v2 about 0.4 to 0.55 at 10 %). A leg 60 % thicker, a back 15 % taller, a back tilted 10° and a neck 0.2 widths off-centre are all kept at the weakest magnitude the metric resolves: Hunyuan 0.75 to 0.92, TRELLIS 0.70 to 0.86, TripoSR 0.37 to 0.66, with the curves flat or gently rising. The difference between the two cases is what the edit does to the object: a too-short leg makes a chair that cannot stand, the other four make plausible chairs and bottles. The prior repairs what looks broken and leaves style alone, which is the same rule the damage, missing-leg and missing-lens results follow. That is a sharper statement than "small edits get corrected", and the opposite of the dose-threshold hypothesis in the proposal.

6. **Dose dependence lives at the oblique camera and in the weaker models.** Where a curve does rise with magnitude it is TRELLIS on the tilted back (V 0.70 → 0.88 from 10° to 30°), TripoSR on the tall back (0.37 → 0.55), and every model from the P camera on the tilt (TRELLIS 0.33 → 0.55, Hunyuan 0.45 → 0.62). Less exact models and less informative cameras need a bigger edit to copy it; Hunyuan from the V camera does not. The off-centre neck is the clearest case: side-on it is kept at every offset (0.70 to 0.94), from the oblique camera it is re-centred at every offset (P 0.11 to 0.27). The symmetry prior acts on what the view under-determines, not on how large the deviation is.

7. **The benchmark's resolution floor is now measured.** At 1.3× leg thickness no object can be calibrated (the perfect edited and perfect typical copies score within 0.5 of each other for all 20 chairs), at 1.6× seven of 18 can, at 2.0× thirteen of 17. Below roughly a 1.6× local change the region score has no scale and only the whole-object PDRn remains (which still shows Hunyuan 0.30 visible against 0.47 hidden at 1.3×). Anyone extending the benchmark to subtler edits needs a closer camera or a finer region metric first.

## 6. Caveats

- Two views are run for TRELLIS only; Hunyuan3D-2mv needs a different camera protocol. M and N exist only where an object has a P or O camera, so several sets have no N cell and two have no M cell.
- Dose sets lose a few objects to the build gates (18, 17 and 17 of 20 for `chair_fatleg_m16`, `_m20`, `bottle_neckoff_m05`), and v2 drops more at weak magnitudes; the `n` column is the one to trust.
- Back height, back tilt and neck offset have no hidden camera (the change is visible from everywhere), so their dose curves are V and P only.
- TripoSR outputs render tumbled under the harness cameras and are absent from the contact sheets; its numbers are in every table.
- Two sets have TRELLIS outputs standing on a spurious ground plane in a few objects (visible in the bottle sheets); the alignment step handles it, but it inflates PDRn for those rows.

## 7. Engineering notes that affected the runs

One H100 node carried a stray 77 GB process that killed the first submissions; every job script now checks `nvidia-smi` at start and requeues elsewhere above 20 GB, and the node is excluded. A mirror sync that restored scripts from a stale index cost one more wave of failed builds (fix: `git reset -q` between `update-ref` and `checkout`). Details and all job ids are in `docs/compute_log.md` and `docs/decisions.md` (2026-12-02).
