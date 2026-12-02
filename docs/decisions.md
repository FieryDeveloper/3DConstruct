# Decisions

## 2026-09-28 — Cluster hardware

The a6000 partition nodes are actually **RTX 6000 Ada (sm_89, 48 GB, driver 590.48)**, not A6000 (sm_86). Extensions are built with `TORCH_CUDA_ARCH_LIST="8.6;8.9"`. All project state lives on gpu1:/playpen/guam (node-local); jobs must use `--nodelist=gpu1`.

## 2026-09-28 — torchmcubes build

Upstream master sets C++20 / CUDA C++20, which breaks with `std::lerp`; we build it as C++17 with conda gcc 11 (system gcc 14 is unsupported by CUDA 12.1). See `env/install_triposr.sh`.

## 2026-09-29 — M1 metric definitions

- **Normalization:** every mesh is centred at its bounding-box centre and scaled so the longest side is 1.
- **Chamfer:** 50k surface samples per mesh; symmetric CD = mean nearest-neighbour L2 distance pred→GT + GT→pred (not squared).
- **F-score** at τ = 0.01 and 0.05 of the GT bounding-box diagonal.
- **Alignment:** the 24 proper cube rotations (6 axis choices × 4 up-rotations), minimum CD on a 10k subsample. We **also refine each of the 24 candidates with rigid ICP** (no scale) and report both.
  - Why: single-view models output in a view-dependent frame (TripoSR's output is rotated by the input camera's yaw), so the discrete 24-pose search leaves a residual rotation. On gso_val50 (renders at yaw 45°) TripoSR's CD is 0.136 with 24-pose only vs **0.077 with 24-pose + ICP**. The ICP number is the one we treat as primary; the 24-pose-only number is kept for comparability with papers that use it.
- **Unit test** `tests/test_align.py`: a GSO mesh under a random 24-pose rotation is recovered with CD < 0.02 (only sampling noise remains); 6/6 pass.

### TripoSR on gso_val50 vs. published numbers

| | CD ↓ | F@0.01 ↑ | F@0.05 ↑ |
|---|---|---|---|
| raw (no alignment) | 0.162 | 0.124 | 0.507 |
| 24-pose | 0.136 | 0.140 | 0.563 |
| 24-pose + ICP | **0.077** | **0.249** | **0.800** |

The TripoSR paper reports GSO CD ≈ 0.111 and F-score@0.1 ≈ 0.651 (their Table 1, as we recall it — to be verified against the PDF), with their own normalization, CD convention and threshold. Our pipeline normalizes to a unit longest side and uses a tighter τ, so the numbers are the same order of magnitude but not directly comparable. The consistency check that matters is M2 (TRELLIS vs TripoSR under identical code) and M3 (harness renders vs simple renders).

## 2026-09-29 — Render harness (M3)

- `src/render/blender_script.py` is TRELLIS's `dataset_toolkits/blender_script/render.py`, verbatim except: OBJ import with identity axes (`axis_forward='Y', axis_up='Z'`, our meshes are Z-up), extra per-view metadata, depth always on, and `bpy.context.view_layer` instead of `view_layers['View Layer']` (that key does not exist in Blender 3.0.1's default scene, so TRELLIS's depth path crashes as written). Blender 3.0.1, Cycles, 128 spp, TRELLIS's three-light rig.
- The **face-index buffer** comes from nvdiffrast with the identical camera model (`src/render/cameras.py`), not from Blender. Every render records the IoU between Blender's alpha and our rasterized silhouette to prove the two agree.
- **Visible fraction** of a face set is area-weighted: sample points on those faces and depth-test them against the rasterized depth (robust to faces smaller than a pixel).

## 2026-09-29 — Validation gates for PartNet-style parts (M4)

PartNet parts are separate open meshes that touch without sharing vertices, so "manifold / single component / watertight" cannot be checked on the raw concatenated mesh. `src/build/validate.py` implements:

| SETUP gate | Implementation |
|---|---|
| manifold | every edge of each new/changed part is shared by ≤ 2 faces |
| single connected component | part-contact graph (parts within 1% of the diagonal) is connected whenever the canonical object's is |
| no new self-intersections | new/changed part keeps > 1% of the diagonal clearance from every same-role part |
| watertight after repair | voxelized counterfactual (pitch = diag/128) is one connected solid and its marching-cubes surface is watertight |

## 2026-09-29 — PDR alignment (M6)

`PDR = CD(M̂, M_cf) / (CD(M̂, M_cf) + CD(M̂, M_canon))`, each CD with its **own** 24-pose + ICP alignment, as the README's definition implies. M_cf and M_canon are normalized with the *same* transform (the canonical object's), so shared geometry coincides.

Because M_cf and M_canon differ only in the violation region, whole-object PDR moves in a narrow band. We therefore also report **violation recall@τ**: the fraction of points sampled on M_cf's violation faces that have an output point within τ, after aligning the output to the canonical (shared) geometry. Sanity test `tests/test_pdr.py`: showing M_cf gives low PDR and recall ≈ 1; showing M_canon gives high PDR and low recall.

## 2026-09-29 — Pilot base assets while PartNet is gated

PartNet on Hugging Face (`ShapeNet/PartNet-archive`) returns 403 for our account until the maintainers approve access (see blockers.md). To exercise M4–M6 end to end now, `src/build/procedural_chair.py` generates **deterministic, part-segmented four-legged chairs** (random seat/leg/back dimensions; box, cylindrical or tapered legs; slab or slatted backs; optional arms) from closed primitives. They use the same part roles as the PartNet loader, so the build → validate → camera search → PDR code is identical for both sources.

**All M4–M6 results on these are labelled "pilot".** They test the pipeline and give a first signal, but procedural chairs are simpler than PartNet's, so the headline M6 number must be re-run on PartNet chairs once access lands (one command: point `scripts/m4_build.py` at the PartNet loader).

## 2026-09-29 — Third model for M6

Hunyuan3D-2mini (`tencent/Hunyuan3D-2mini`, subfolder `hunyuan3d-dit-v2-mini`), shape generation only: a second native-3D family (VecSet) next to TRELLIS (sparse voxels), per SETUP.md §3.

## 2026-09-29 — Visible fraction is relative to self-visibility (M5)

The first M5 run defined the visible fraction as visible area / total area of the violation part. For any closed part that is at most ~0.5 from a single view (its far side always faces away; a leg's top meets the seat), so **no camera could ever reach V ≥ 0.80** (0/20 objects had a V view; the best views reached ~0.50).

The quantity V/P/O are meant to capture is *occlusion*, so `visible_fraction` now measures: of the part's surface that the camera would see with nothing else in the scene, the fraction still visible in the full scene (1 = unoccluded, 0 = completely hidden by other geometry). The absolute fraction is still recorded (`vf_abs` in each object's `cameras.json`).

## 2026-09-29 — M2 / M3 results

| TRELLIS on gso_val50 (24-pose + ICP) | CD ↓ | F@0.01 ↑ | F@0.05 ↑ |
|---|---|---|---|
| TripoSR, simple pyrender renders (M1) | 0.0767 | 0.249 | 0.800 |
| **TRELLIS, simple renders, `to_glb` (M2)** | **0.0337** | **0.579** | **0.964** |
| TRELLIS, simple renders, raw mesh | 0.0356 | 0.563 | 0.959 |
| TRELLIS, Blender harness 512 px (M3) | 0.0410 | 0.507 | 0.951 |
| TRELLIS, Blender harness 1024 px | 0.0255 | — | — |

- **M2 passes:** TRELLIS's CD is 2.3× lower than TripoSR's on identical inputs and metric code.
- **M3, harness at 512 px vs M2:** the mean is +22%, but the paired difference is +0.0074 with 95% CI [−0.0013, +0.0178], which includes 0. The median per-object change is −1.8%, and the mean is driven by three generation failures (e.g. Nestle_Nips 0.014 → 0.175); excluding the top-3 |diff| objects, both means are 0.0319. So the harness introduces **no systematic domain gap**; the strict "mean within 5%" criterion is not met only because of those outliers.
- **Harness at 1024 px (TRELLIS's own conditioning-render resolution):** CD 0.0255, −24% vs M2, paired 95% CI [−0.0123, −0.0044]. Rendering at the training resolution helps.
- **M6 pilot inputs are 512 px**, the README's input spec. A 1024 px re-run of M6 is queued as a robustness check.
- Silhouette IoU between Blender alpha and our rasterizer: 0.9996–0.9998 on all 50 objects.

## 2026-09-29 — M6 first result (pilot: 20 procedural five-legged chairs)

Setup: 20 chairs × {V, P, O, C = canonical four-legged chair shown at the V camera} × 3 seeds (TripoSR is deterministic, 1 seed); inputs are 512 px Blender-harness renders. 560 outputs, 0 scoring errors. 95% bootstrap CIs over objects (seeds averaged within object). Reference points from `tests/test_pdr.py`: an output identical to M_cf scores PDR ≈ 0.35, identical to M_canon ≈ 0.64.

| Model | PDR V | PDR P | PDR O | PDR C | Δ_EU = PDR(O) − PDR(V) | 5th-leg recall@0.02 V / O / C |
|---|---|---|---|---|---|---|
| TripoSR | 0.453 | 0.461 | 0.519 | 0.525 | +0.067 [+0.048, +0.086] | 0.23 / 0.09 / 0.07 |
| TRELLIS | 0.394 | 0.389 | 0.555 | 0.564 | +0.161 [+0.140, +0.184] | 0.40 / 0.10 / 0.08 |
| Hunyuan3D-2mini | 0.383 | 0.373 | 0.570 | 0.577 | +0.187 [+0.168, +0.207] | 0.44 / 0.08 / 0.08 |

Reading:
- **Not a null result.** All three models condition on the visible geometry: Δ_EU > 0 with CIs well clear of 0, and under V the output moves toward M_cf (PDR < 0.5).
- **O ≈ C for every model:** when the fifth leg is hidden, the output is statistically the same as when a normal chair is shown, which is the correct Bayesian behaviour the README anticipates.
- **Evidence is under-used even when fully visible:** the best model reproduces the visible fifth leg in only ~40–44% of its surface (recall@0.02), and PDR under V (≈ 0.38–0.45) is well above the pure-evidence 0.35. That residual is the prior-override signal to study on PartNet.
- Native-3D models (TRELLIS, Hunyuan) use the evidence ~2.5× more than TripoSR (Δ_EU 0.16–0.19 vs 0.07).
- **Caveat:** procedural chairs, not PartNet. They are simpler and cleaner than real assets, so the size of these effects must be re-measured on PartNet chairs.

Hunyuan env fix: `requirements.txt` leaves `transformers` unpinned; 5.x disables itself under torch 2.4 (DINOv2 then fails to load). Pinned `transformers==4.49.0` (hy3dgen needs ≥ 4.48), `diffusers==0.31.0`.

## 2026-11-12 — Engineering: per-user process cap on gpu1, TRELLIS export without xatlas

Jobs 45835/45838/46591/46593/46594/46595 failed with `fork: Resource temporarily unavailable`, `libgomp: Thread creation failed`, a Hunyuan segfault at start-up, `RuntimeError: Resource temporarily unavailable` inside `xatlas.parametrize` (TRELLIS `to_glb`), and `pthread_create has failed` inside the manifold boolean of the repair builder. Diagnosis (jobs 48799/48801): gpu1 reports **256 logical CPUs** while `ulimit -u` (RLIMIT_NPROC, processes + threads per user) has a **soft limit of 256** and a hard limit of ~3.1 M. Any library that spawns one thread per core therefore exhausts the quota on its own; failures looked random because they depended on what else was running. Fixes:

- `env/common.sh` raises the soft limit (`ulimit -u 8192`) and caps OMP/OpenBLAS/MKL pools; Blender runs with `-t 8`.
- TRELLIS outputs are exported geometry-only (`baselines/trellis/run_trellis.py: geometry_glb`): the same `postprocess_mesh` (95% simplification + hole filling) and z-up→y-up rotation as `to_glb`, but no xatlas parametrization or texture baking. Metrics never use the texture, so scores are comparable with the earlier textured exports (identical triangles; only UV-seam vertex duplication differs).
- `tools/nprocs_shim.c` (LD_PRELOAD) can fake an 8-CPU machine for thread-per-core libraries if the limit ever bites again.
- `scripts/exp_run.sbatch` gained a `resume` mode (keep build/renders/outputs, generate only what is missing) and a 3-attempt retry per model; `m6_generate.py` already skips existing outputs.
- GSO scans are closed surfaces but their OBJs duplicate vertices along UV seams, so `trimesh` reported them as open: `build_repair.py` now merges coincident vertices before the watertightness test (20/24 val50 objects usable; 3 have no valid bite in the 3–18 % volume window, 1 is genuinely open).

## 2026-12-02 — Wave 4: two-view conditioning and dose-response on new axes (run 1 to 2 Dec)

- **Why these two.** After 30 sets the open questions were (a) whether the hidden-view prior effect is a limit of single-image conditioning and (b) whether other proportion edits show the shortened leg's small-dose correction. Both reuse built objects, so they cost GPU time only (1 to 2.6 GPU-hours per set).
- **Two-view design.** TRELLIS `run_multi_image` (stochastic mode) on two existing renders of the same object: M = V + P and N = V + O; same three seeds; outputs under `data/outputs/trellis_<set>_mv/` with the single-view V/O/C meshes linked beside them, so one tag scores every condition against the same calibration copies. Hunyuan3D-2mv is not used: it conditions on fixed front / left / back / right views, not on evidence-chosen cameras, so a fair comparison would need a different camera protocol. `m6_eval.py` and `score_region.py` now accept any capital-letter condition found in the outputs; a synthetic tag (M := V, N := O) scored identically to V and O in both scripts before any GPU time was spent (pre-flight job 5450369).
- **Dose design.** `build_family.py --only <base subset>` rebuilds the same objects at a new magnitude; the per-object RNG is seeded by the annotation, so the edited part and the sign of a tilt or offset are unchanged. Verified by a dry build of all nine sets against their base sets (every id present, same part and sign). Tags `<set>_m<NN>` (fatleg m13 / m16 / m20, tallback m115 / m130, backtilt m10 / m20, neckoff m02 / m05) run through the unchanged `exp_run.sbatch` pipeline.
- **Both metric families, always.** Each new set reports normalized PDR (whole object) and the calibrated region score v2, with a contact sheet (`contact_sheet.py`: four objects spread over the set, inputs, seed-0 outputs from the V camera and the far side, v2 and PDRn under each). TripoSR is left off the sheets because its output frame renders tumbled under the harness cameras; its numbers are in the tables. Aggregation: `mv_results.py` (`results/mv/`), `dose_results.py` (`results/dose/`), `pull_set.sh` (cluster to `results/`).
- **Limit found: v2 has no scale for subtle edits.** The calibration gate drops an object when its two perfect copies score within 0.5 of each other. For a leg 1.3× thicker that is every object (0 of 20 calibratable); at 1.6× 13 of 20 are dropped, at 2.0× 7. Below roughly a 1.6× local change the region metric cannot be used and PDRn is the only number. Reported as such in RESULTS.md 3.11 rather than patched: a lower gate would admit noise.
- **Results** (RESULTS.md 3.10, 3.11; reader summary `results/wave4/README.md`). Two views: M − V = +0.02 over 23 sets, N − V = 0.00 over 15, N − O = +0.36 with 15 of 15 positive; the hidden-view effect is prior use, not a conditioning limit, and the single-view V numbers stand. The two-handled mug (V camera hides the original handle) goes 0.26 to 0.63 under V + P, which turns the section 5 caveat into a positive control. New failure mode: on the two-necked bottle V + P makes TRELLIS build two or three separate bottles (M 0.55 against V 0.70). Dose: thick leg, tall back, tilted back and off-centre neck are all kept at the weakest magnitude the metric resolves (Hunyuan 0.75 to 0.92, TRELLIS 0.70 to 0.86); only the shortened leg shows small-dose restoration, so the rule is "the prior repairs what looks broken", not "small edits get corrected". Dose dependence appears only for weaker models and from the oblique camera; the off-centre neck is re-centred from P at every offset (0.11 to 0.27) and kept side-on at every offset (0.70 to 0.94).
- **Contact sheets earned their place:** the bottle failure mode and the mug gain were both seen in the sheets before the tables were read; `contact_sheet.py` is now part of every post-processing job (and skips input columns a set does not have).
- **Engineering.** One H100 node (g15070306) carried a stray 77 GB process that killed the first submissions (TRELLIS OOM at load; Blender "out of GPU memory" 45 s into the builds). Job scripts now read `nvidia-smi` at start and requeue elsewhere above 20 GB, and the node is excluded. The second failure came from the mirror: after `git update-ref HEAD`, `git checkout -- scripts` restored files from the stale index, so the patched script never reached the cluster; the sync is now update-ref, `git reset -q`, checkout. Running the pre-flight on the login node and in a Slurm job at the same time collided on shared `*_chk` directories. The CS cluster was unreachable (ssh never gets a shell) on 1 Dec, so everything runs on sycamore under the 3-GPU account cap.
- **Status 2 Dec 14:00:** all 29 GPU jobs and all post-processing done (last task finished 13:22); every set pulled to `results/`, tables and sheets regenerated, write-up in RESULTS.md 3.10 / 3.11, README update block, `results/wave4/README.md`. Job ids and durations in `docs/compute_log.md` (about 56 H100-hours in total).

## 2026-11-30 — Collaborator metric work (yuvraj, 29–30 Nov) pulled from sycamore: calibrated region score v2 proposed as headline

- **What was added** (all under `results/region2/`, scripts in `scripts/`, id lists in `configs/ablation/`): Metric A v2 (`score_region.py`, calibrated per object with perfect copies of the edited and typical object, 24-pose × 4-scale alignment to each reference separately, 2 % threshold); `headline.md` (every set, all models, CIs, removal rows gated at 3 % alignment error); `probe_table.md` (known-good / known-bad fake outputs: added-part score rejects junk, removed-part score accepts it, hence the gate); `metricB_vs_v2.md` (2D silhouette cross-check, r = 0.95); `metric_ablation.md` (alignment is the choice that matters; whole-object PDR compresses the scale by about half); `ablations.md` (visibility sweep 11 sets × 8 levels, guidance 1–10, input resolution 128 / 64 px, removal control with the typical object seen from the O camera); `seed_spread.md`; `removal_visibility_*.json` (ray-cast visibility of removed parts). `m6_generate.py` gained `--cfg`, `--conds`, `--ids` (defaults unchanged); the TRELLIS / Hunyuan runners accept a guidance value.
- **What changes in the story.** The V-vs-O-vs-C orderings and model ranking from RESULTS.md 3.x all hold under v2 and under Metric B. Three absolute "prior repairs a visible gap" numbers do not: visibly missing table leg 38 % repaired (v2: 0–7 %), table leg shortened to 65 % 52 % restored (6–20 %), missing lens 29 % rebuilt (5–9 %); the missing-armrest 11 % is 0–4 % and the mug second handle 91 % at P is 79 %. These came from the old region metric's separate per-reference alignment. Whole-object PDR also never lets the typical object reach 0 (C 0.15–0.42), so the 3.x gaps understate evidence use. Sections 3.x are left as written with the banner yuvraj added at the top of RESULTS.md and README; a rewrite of the per-axis numbers onto the v2 scale is the next documentation task.
- **New results from the ablations:** Hunyuan builds an added part once 15–60 % of it is visible and the curve saturates by 75–90 %; the "100 % visible" camera is head-on and often hides the rest of the object (mug: 0.84 → 0.14), so curves are read to 90 %. Guidance above the default barely helps for added parts and pulls a shortened leg back toward the typical length (TRELLIS guidance 1 minus 10: +0.27). Blurred input breaks TRELLIS outputs (all fail the alignment gate) rather than revealing prior use. For removals, the O score equals the typical object's score from the same camera (O ≈ C_O), so the "hidden removed part is filled in" effect is the prior alone. Seed spread at O is as low as at C for hidden added parts: the models do not hedge.
- **Caveat found 30 Nov:** the camera search measured visibility of a removed part on faces of the edited mesh next to it, a stand-in; ray casting the typical object's part shows 12–35 % of it still in view at O. The removal O columns are therefore "mostly hidden", not hidden. A re-shoot at truly hidden cameras (`<set>_o2`) and a 3-seed guidance follow-up are queued on sycamore (jobs 5439910–5439968).
- **Repo handling:** these files were uncommitted in the shared sycamore checkout (its CLAUDE.md asks that no one push from there); they are committed here from the user's checkout with yuvraj named in the message, unchanged, so GitHub and the mirror stay the same tree. Large per-row outputs (`data/outputs/region2*`, `region2sil*`, ablation renders and meshes) stay on sycamore only.

## 2026-11-26 — First six new-category sets scored on sycamore; exit-code fix; what the new families show

- **Scored:** `lamp_2shade`, `lamp_flipshade`, `faucet_2spout`, `faucet_spoutup`, `eyeglasses_3lens`, `eyeglasses_1lens` (jobs 5267317–5267322, 2x H100 each, 1–1.6 h per set under the account's 3-GPU cap). Written up as RESULTS.md 3.9; tables appended to `results/tables.md`; figures, summaries, camera tables and samples in `results/<tag>/`, rows in `results/rows/`.
- **All six jobs ended "FAILED 1:0" although generation and scoring completed with 0 errors.** The last line of `exp_run.sbatch` still copied figures to the CS cluster's `/common/guam/cs_logs`, which does not exist on sycamore. The staging directory is now `$CS_STAGE` from `env/common.sh` (CS: `/common/guam/cs_logs`; sycamore: `$CS_ROOT/stage`) and the copy can no longer fail the job. Results of the six runs are unaffected (the copy was the final step).
- **Sets without a hidden view.** A second shade on a lamp and a third lens on a frame are visible from every camera; those sets have no O column and only 1–6 objects with a P camera, so they are read as V against C, like the tall-back chairs. The faucet sets do have O views (10 and 3 objects) and show the usual Hunyuan hidden-view jump (0.24 → 0.62 for the second spout).
- **Evidence recall is undefined for pure removals** (`eyeglasses_1lens`, as for any set whose counterfactual only removes surface): the cf-only region is empty by construction. Prior fill (how much of the missing lens is rebuilt: 29 % visible, 93 % canonical) is the number to read; `mug_nohandle` shows a value only because PartNet handle removal leaves a cf-only patch where the handle joined the body.
- **Why the eyeglasses are the cleanest set:** procedural, high-contrast, thin geometry that the models either copy or do not; TRELLIS and Hunyuan reproduce the three-lens frame at PDRn 0.11–0.13 and the two-lens frame at 0.86–0.87. TripoSR cannot build the wire frame in either condition (C = 0.49), so its gap is uninformative there.
- **Later the same day:** `bottle_neckoff`, `bottle_2neck`, `scissors_3blade`, `scissors_longblade` scored (jobs 5267432, 5267578, 5267581, 5267582); the dataset is complete at 623 objects in 30 sets. Two findings worth keeping: the two-necked bottle is the sharpest hidden-view result so far (Hunyuan 0.19 visible → 0.80 hidden, second neck kept 93 % → 8 %, Δ_EU +0.62), and the off-centre neck is re-centred from an oblique camera (86 % of the centred neck rebuilt at P) but kept side-on, a symmetry prior that only acts when the image under-determines the shape.
- **Scissors are below the benchmark's resolution** (canonical PDRn 0.49–0.70, thin coplanar blades, small in frame); reported as such, like the round-leg control, not as evidence either way. A closer camera or blade-restricted region metric (review item #7) is the fix; not changed here because the task was to run the pipeline unchanged.

## 2026-11-25 — Move to sycamore (UNC RC, H100); reproduction before new sets; new-category builders

**Why move.** The CS cluster gave 2 GPUs, a 100 GB shared quota and node-local data; the group has H100 access on sycamore and the collaborators work in `/work/users/g/u/guam/countershape`. Review item #1 (chairs only) asks for scissors, lamps, faucets, bottles and procedural eyeglasses.

**Port.** `env/common.sh` selects paths by host; job scripts carry no partition/node lines and are submitted from the repo root by `scripts/sbatch_here.sh` (account `h100_ssriva_snigdhac`, partition `h100_priority`, 3-GPU cap; CPU jobs on `small`). `TORCH_CUDA_ARCH_LIST=9.0`. PartNet lives at `/work/users/g/u/guam/partnet/data_v0` (symlinked under `data/raw`), model weights in `/work/users/g/u/guam/hf_cache` including the torch.hub DINOv2 cache TRELLIS needs, Blender 3.0.1 under `/work/users/g/u/guam/tools`.

**Reproduction (required before trusting the new machine).** Re-scoring `mug_nohandle` from the copied outputs reproduces the 21 Nov summary to three decimals for all three models. Regenerating the same set at seed 0 on one H100 gives meshes within unit-normalized Chamfer 0.006 (TripoSR) to 0.008 (TRELLIS, Hunyuan) of the published seed-0 meshes (77 pairs each); differences of that size are GPU/kernel noise, well below any effect in RESULTS.md. Decision: results from the two clusters are pooled without a cluster flag.

**Builders.** `build_family.py` gains a count selector (`--selector count --require lamp_cover=1,...`), per-object helpers (`offset_rel`, `angle_deg:"up"`, `pivot:"top"`) and `--skip-gates`. Role map: `lamp_cover` (shade), `spout`, `frame`, `blade`, `neck`, `mouth`; a node and its descendant must not both be mapped (the parent claims the meshes, which is why the first lamp build found no shade). Lamp shades are open shells: the manifold and solid gates are recorded but not required for the two lamp sets (connectivity and no-new-intersection still are). Camera search needs CUDA (nvdiffrast), so build + cameras run in a 1-GPU job (`build_cams_multi.sbatch`) and generation follows with `exp_run.sbatch ... resume`. Procedural eyeglasses (`src/build/eyeglasses.py`): randomised frame shape/size/colour, third lens added on one side so the original two stay put; one-lens-missing keeps the bridge stub and temple.

## 2026-11-21 — Tables and mugs scored; /common quota; V-camera limit for symmetric duplicates

**Results** (RESULTS.md §3.8). Tables reproduce and sharpen the chair findings (five-leg table: O = C, 89 % of the leg kept at V; three-leg table: Δ_EU +0.57, the largest in the dataset). A visibly missing *table* leg is 38 % repaired where a chair leg was 3 %: the prior corrects what reads as damage. The handle-less mug shows no effect at all (PDRn 0.12 at V, P and O) because a cup is a category of its own. Conclusion added to §4: the prior is a category prior.

**Method limit found.** `mug_2handle`: the V camera maximises visibility of the *added* handle, which for a 180° duplicate hides the original one behind the body, so the models see and build a one-handled mug (PDRn 0.70). The P camera sees both handles and gives PDRn 0.14 with 91 % of the new handle kept. Decision: report this set at P; change the camera search to maximise joint visibility of every part involved in the violation before running further duplicate/symmetry families.

**Build pool.** `table_shortleg` stopped at 12 objects: the extracted pool of plain four-leg tables (160) minus the 40 used by the other two table sets minus 19 with missing part meshes was exhausted. More tables need a second extraction pass with a wider selector (allow stretchers).

**Engineering.** Four jobs died silently when the shared home `/common/guam` hit its 100 GB quota (SLURM could not write stdout); ~99 GB of that is unrelated projects. Freed 1.3 GB (git bundles, already-downloaded sample folders) and re-ran; mug_nohandle used `exp_run.sbatch ... resume` so only scoring repeated. Helper sbatch scripts now raise `ulimit -u` like `env/common.sh` does (a staging job had died on the process cap).

## 2026-11-20 — Dataset expansion: replication batches, five new chair families, tables and mugs

**Goal.** Reach a dataset of well over 150 counterfactual objects with several independent families per bias axis, and check the 12 Nov numbers on fresh objects.

**What was built.** (1) Batch B of every first-wave set on disjoint objects: `fiveleg_b` 30, `shortleg_b` 40, `onearm_b` 15, `repair_b` 22 (the builders gained `--tag/--exclude/--base`). (2) A generic family builder, `scripts/build_family.py` (category × selector × part role × operation × JSON params, per-object random part choice, `pivot:"bottom"` hinge, `sign:"random"`), used for five chair families of 20: delete a leg (`chair_3leg`), scale one leg 2.6× in x/y (`chair_fatleg`), replace a leg by a cylinder (`chair_cylleg`), rotate the back ±30° about its base (`chair_backtilt`), scale the back 1.6× in z (`chair_tallback`). (3) Table and mug selectors (`table4`: regular_leg_base with exactly four legs and one tabletop; `mug`: one handle, one body) plus a `duplicate_part_rotated` operation (copy rotated about the body axis, for a second mug handle); five sets of 20 are running: `table_5leg`, `table_3leg`, `table_shortleg`, `mug_nohandle`, `mug_2handle`. Gate pass rates for the new chair families were 20/20 (3leg), 20/30 (fatleg, connectivity), 20/36 (backtilt, manifold), 20/25 (tallback), 20/20 (cylleg).

**Results.** All first-wave conclusions replicate (RESULTS.md §3.6). New: visible absence of a leg is believed (3 % put back) but the hidden leg is restored 60–80 %, more than the hidden armrest; a tilted or taller back is copied almost perfectly (PDRn 0.15–0.22, 87–92 % of the new surface kept); a 2.6× thick leg is half-slimmed by TRELLIS/TripoSR; the cylinder-leg substitution is below the metric's resolution and is kept as a negative control.

**Decisions.** Keep `chair_cylleg` in the release as a negative control, not as evidence. Treat *prior fill* as undefined for enlargements and hinge rotations (the canon-only region is empty or within tolerance); report PDRn and evidence-kept for those. The O condition is reported only where ≥ 10 objects have an O camera (`chair_backtilt` has 3, `chair_tallback` 0).

**Engineering.** The build command in `exp_run.sbatch` is now run without `eval` (brace expansion mangled JSON `--params`; three jobs were lost to it). PartNet table/mug meshes were extracted from the 107 GB archive by anno id (`--list-only` + `set -f`; an unquoted glob had silently matched only meta files the first time). The mirror on sycamore (`/work/users/g/u/guam/countershape`, group `rc_sm_h100_psx`, rw) carries code, results and built data for rishp and yuvraj.

## 2026-11-12 — Bias-axis results (five sets, three models)

Full tables: `results/tables.md`; plain-language reading: `RESULTS.md` §3–4. Metrics changed since September (see `src/metrics/pdr.py`): normalized PDR (0 = copy of M_cf, 1 = copy of M_canon, per-object references), region metrics computed on the cf-only / canon-only surfaces (`diff_regions`, 1.5 % tolerance) instead of all faces of the added part, and seed diversity.

- **Metric correction.** The September "5th-leg recall 44 %" counted leg faces buried in the seat; on the cf-only surface the same Hunyuan outputs score 93 % (pilot) / 92 % (PartNet). Legacy `viol_recall` is still written for comparison.
- **Five-leg, PartNet (n = 20):** PDRn V 0.41 / 0.31 / 0.27 (TripoSR / TRELLIS / Hunyuan), O 0.60 / 0.65 / 0.68, C 0.67 / 0.74 / 0.78; Δ_EU(norm) +0.23 / +0.36 / +0.42, all CIs > 0. Real chairs pull every model toward the prior relative to procedural ones (pilot PDRn V 0.39 / 0.18 / 0.14). Seed diversity does not increase under O.
- **Shortened leg, dose-response (10 chairs × 10/20/35/50 %):** prior fill under V falls with magnitude (Hunyuan 77 → 46 → 32 → 23 %; TRELLIS 68 → 57 → 38 → 25 %) while under O it stays ≈ 80 % (Hunyuan) / 50 % (TRELLIS) and under C ≈ 99 % / 75 %. Δ_EU(norm) grows with magnitude (Hunyuan +0.26 → +0.35, TRELLIS −0.04 → +0.22). The 10 % level is not interpretable with normalized PDR (perfect-copy references 0.499 vs 0.500); it is kept in the data but excluded from claims. Decision: add a perceptibility gate before the next dose-response run.
- **One armrest removed (15 armchairs; O for 12):** prior fill V 1 / 11 / 11 %, P 11 / 17 / 34 %, O 26 / 29 / 40 %, C 5 / 69 / 79 %. Evidence of absence is believed; symmetric completion of a hidden side happens < 50 % of the time and seed diversity doubles under O (TRELLIS 0.04 → 0.08).
- **Cultural (9 procedural pairs; V for 8, O for 4):** pooled PDRn V 0.36 / 0.28 / 0.21 vs C 0.69 / 0.67 / 0.72. Object-level: wok ≈ 0.5 for all models (frying-pan prior), kyusu 0.55 for TRELLIS only, molcajete 0.55–0.66 (P/O only); the rest ≤ 0.26. P is 0.2–0.4 worse than V for zaisu / Ashanti stool / charpai.
- **Repair (20 GSO bites; V for 8, P for 20, no O):** prior fill V 31 / 54 / 40 %, P 41 / 49 / 47 %, C 45 / 70 / 85 %; PDRn V 0.45 / 0.44 / 0.32 vs C 0.50 / 0.56 / 0.64. The concave cut has no hidden view under the relative-visibility definition (no self-visible surface to normalize by); P is the main condition for this axis. Decision: for damage-type violations define O as "cut centroid on the far side of the object" rather than by visible fraction.
- **Cross-axis:** model order Hunyuan > TRELLIS > TripoSR on every axis. The prior acts most on changes that read as imprecision or damage (small shortening, bite) and least on changes that read as design (missing arm, extra leg).
