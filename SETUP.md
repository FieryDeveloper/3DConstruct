# CounterShape — Setup & Bring-Up Guide (for Claude Code)

**Read this first. Then read `README.md` for the research context.**
This document is the *engineering* spec: what to install, what to download, what to run, and in what order.
Hardware: 4 × NVIDIA RTX A6000 (48 GB each, Ampere / sm_86). Linux, CUDA 12.x.

---

## 0. Ground rules for the agent

1. **Do not train any 3D generative model.** Everything is inference on released checkpoints, plus (much later) a single small LoRA.
2. **One conda environment per generator.** These repos have mutually incompatible pinned versions of `torch`, `spconv`, `flash-attn` and `xformers`. Do not attempt a unified environment. Name them `cs-trellis`, `cs-hunyuan`, `cs-triposr`, etc.
3. **Never let an LLM or VLM produce geometry or ground truth.** They propose specs and filter renders only. All meshes come from deterministic code.
4. **Every milestone below has an acceptance test. Do not proceed to the next milestone until the current one passes.** Report the acceptance output verbatim.
5. **Fix and version every subset.** Whenever you sample objects from a dataset, write the ID list to `configs/subsets/*.txt` and commit it. Reproducibility depends on this.
6. **Log wall-clock and GPU-hours per milestone** into `docs/compute_log.md`.
7. If a dependency fails to build after ~2 hours of effort, stop and write the failure to `docs/blockers.md` rather than continuing to try variations.

---

## 1. Repository scaffold

Create this structure first, with stub files and `__init__.py`s, before installing anything:

```
countershape/
├── README.md                   # research context (provided separately)
├── SETUP.md                    # this file
├── env/
│   ├── trellis.yml
│   ├── hunyuan.yml
│   ├── triposr.yml
│   └── tools.yml               # shared: trimesh, pytorch3d, nvdiffrast, bpy
├── configs/
│   ├── categories.yaml
│   ├── violations/             # per-category violation specs (JSON)
│   ├── cameras.yaml
│   └── subsets/                # frozen object-ID lists
├── data/
│   ├── raw/{partnet,partnet_mobility,gso,toys4k}/
│   ├── built/                  # generated counterfactual + canonical meshes
│   ├── renders/
│   └── outputs/                # generated meshes from each model
├── src/
│   ├── grammar/{schema.py,propose.py,operations.py}
│   ├── build/{build_object.py,validate.py}
│   ├── render/{blender_script.py,camera_search.py,visibility.py}
│   ├── gates/vlm_gate.py
│   ├── models/run_<model>.py
│   ├── metrics/{align.py,chamfer.py,pdr.py,regions.py,symmetry.py}
│   ├── interventions/{i1_guidance_schedule.py,i2_silhouette_guidance.py,i3_lora.py}
│   └── analysis/timestep_pdr.py
├── scripts/                    # end-to-end drivers
├── tests/
└── docs/{compute_log.md,blockers.md,decisions.md}
```

---

## 2. Datasets to download

| Dataset | Source | Size | Used for | Priority |
|---|---|---|---|---|
| **PartNet** | ShapeNet account → PartNet release (part-segmented OBJs + `result.json` hierarchy) | ~10 GB for needed categories | **Primary raw material** — counterfactual construction | P0 |
| **PartNet-Mobility** | SAPIEN | ~5 GB | Articulated categories + URDF joints | P1 |
| **Google Scanned Objects (GSO)** | TF Datasets / official mirror | ~5 GB | In-distribution control; metric-pipeline validation | **P0** |
| **Toys4K** | official release | ~3 GB | Second in-distribution control | P1 |
| **Objaverse (metadata only)** | HuggingFace `allenai/objaverse` | metadata | Optional nearest-neighbour memorization probe | P3 |

**Access note:** PartNet requires a ShapeNet account with approval, which can take days. **Request access on day one**, before doing anything else. If it stalls, `PartNet-Mobility` (SAPIEN, easier access) and `ABO` are fallbacks — flag this in `docs/blockers.md` immediately if it happens.

Categories needed from PartNet (write to `configs/categories.yaml`): Chair, Table, Mug, Lamp, Refrigerator, StorageFurniture, Display, Faucet, Knife, Scissors, Bottle, Clock, Keyboard, Dishwasher, TrashCan.

---

## 3. Models to install, in this order

Install in ascending order of pain. Do **not** start with TRELLIS.

| # | Model | Why this one | Install difficulty |
|---|---|---|---|
| 1 | **TripoSR** | Pure PyTorch, minimal deps, single forward pass. Use it as the smoke test for the whole harness. | Easy |
| 2 | **TRELLIS** | **Primary baseline.** The model whose sampler we later modify for interventions I1/I2. | Hard |
| 3 | **Hunyuan3D-2.1 / 2mini** | Second native-3D family; different tokenizer (VecSet vs. sparse voxel) | Medium |
| 4 | **TripoSG** | Third native-3D point of comparison | Medium |
| 5 | **Direct3D-S2** | Fourth native-3D; sparse attention | Medium-hard |
| 6 | **Zero123-XL + LGM** | Multi-view paradigm representative | Medium |
| 7 | *(stretch)* TRELLIS.2, VGGT / π³ | Newer native model; reconstruction arm | — |

### Known TRELLIS install notes

- Repo ships `setup.sh` with flags roughly: `--new-env --basic --xformers --flash-attn --diffoctreerast --spconv --mipgaussian --kaolin --nvdiffrast`. Use it rather than hand-installing.
- Expect Python 3.10, a pinned torch (check the repo — do not upgrade it), and CUDA-compiled extensions: `spconv`, `flash-attn`, `kaolin`, `nvdiffrast`, `diffoctreerast`, `vox2seq`.
- Set `ATTN_BACKEND=flash-attn` and `SPCONV_ALGO=native` (the default `auto` spends a long time benchmarking on first call).
- A6000 is sm_86 — set `TORCH_CUDA_ARCH_LIST=8.6` before building extensions to cut compile time substantially.
- TRELLIS exposes both a mesh and a Gaussian output path. **We need the mesh path** (`outputs['mesh']`, extracted via its `postprocessing_utils.to_glb`).
- The image pipeline expects background-removed, square, centred input. We control rendering, so produce renders that already satisfy this — but still route through their preprocessing so we match their expected distribution exactly.

---

## 4. Milestones

Each milestone has a deliverable and an acceptance test. Work strictly in order.

### M0 — Environment + smoke test
**Do:** Create the repo scaffold. Install `cs-triposr`. Download GSO. Render 10 GSO objects with a temporary simple renderer (`pyrender` is fine here). Run TripoSR on all 10.

**Accept when:** 10 `.glb` files exist in `data/outputs/triposr/`, each loads in `trimesh` with > 1000 faces and a non-degenerate bounding box. Print face counts.

---

### M1 — Metric pipeline validated ⭐ **most important early milestone**
**Do:** Implement `metrics/align.py` (24-pose canonical alignment: 6 axis permutations × 4 up-rotations, pick minimum Chamfer), `metrics/chamfer.py` (sample 50k points per mesh, symmetric Chamfer + F-score at τ = 0.01 and 0.05 of the bounding-box diagonal), and a normalization step (unit bounding box, centred at origin).

Then run TripoSR on a **frozen 50-object GSO subset** and compute Chamfer + F-score against GSO ground truth.

**Why this matters:** without the 24-pose alignment, different pipelines emit meshes in different canonical orientations and every geometric number is garbage. This milestone is what makes the rest of the project trustworthy.

**Accept when:**
- The 50-object ID list is committed to `configs/subsets/gso_val50.txt`.
- Mean Chamfer is in a plausible published range for TripoSR on GSO, and you have written the comparison (our number vs. the number in the TripoSR/LGM/Cue3D papers) into `docs/decisions.md`.
- A unit test in `tests/test_align.py` shows: take a GSO mesh, apply a random known rotation from the 24-pose set, and confirm alignment recovers Chamfer ≈ 0.

---

### M2 — TRELLIS running, on the same subset
**Do:** Install `cs-trellis`. Run TRELLIS image-to-3D on the same frozen `gso_val50` renders. Compute the same metrics.

**Accept when:** TRELLIS Chamfer on `gso_val50` is meaningfully better than TripoSR's on the identical inputs and identical metric code. If it isn't, something is wrong — stop and debug before continuing. Report both numbers side by side.

---

### M3 — Production render harness
**Do:** Port TRELLIS's `dataset_toolkits/blender_script.py` into `src/render/`. Make it headless (`bpy` via pip, or `blender -b -P`). Parameterize: object path, camera list (azimuth/elevation/radius/FOV), resolution, lighting, output directory. Also emit, per view: RGB, alpha mask, depth, camera JSON, and a **face-index buffer**.

**Accept when:**
- Re-rendering `gso_val50` through this harness and re-running TRELLIS gives Chamfer within ~5% of M2's numbers (confirms no domain gap was introduced).
- `src/render/visibility.py` can, for a given mesh + camera, return the set of visible face IDs; unit test confirms a face on the far side of a closed sphere is reported as not visible.

---

### M4 — Counterfactual mesh builder
**Do:** Implement `grammar/schema.py` (JSON spec: `{category, target_part_role, operation, params}`), `grammar/operations.py` (the whitelist: `duplicate_part`, `delete_part`, `translate_part`, `rotate_part`, `scale_part`, `substitute_part_with_primitive`), and `build/build_object.py` (spec + PartNet object → `M_cf`, `M_canon`, `violation_face_ids`).

Start with **Chair / cardinality only** — add a fifth leg.

Implement `build/validate.py` gates: manifold check, single connected component, no *new* self-intersections relative to the base asset, watertight after `manifold3d` repair.

**Accept when:** 20 five-legged chairs built from 20 distinct PartNet chairs, all passing validation, each with `M_canon` and a non-empty `violation_face_ids`. Render a contact sheet to `docs/`.

---

### M5 — Camera search / visibility conditions
**Do:** Implement `render/camera_search.py`: sample ~200 cameras on a sphere (stratified over azimuth/elevation), compute visible fraction of `violation_face_ids` per camera, and select:
- **V**: visible fraction ≥ 0.80
- **P**: 0.30–0.60
- **O**: ≤ 0.05, subject to whole-object silhouette coverage ≥ some floor (reject degenerate views)

**Accept when:** For all 20 chairs, a valid V and O camera exist. Produce a figure showing the V and O render side by side for 5 objects — a human should immediately see the fifth leg in one and not the other. **Show this figure before proceeding.**

---

### M6 — First real result ⭐ **this is the proposal deliverable**
**Do:** Implement `metrics/pdr.py`. Run TripoSR + TRELLIS + one more model on the 20 chairs × {V, O} × 3 seeds. Compute PDR and Δ_EU.

**Accept when:** A plot exists showing PDR under V vs. O per model, with error bars. **Whatever the result, report it** — a null result here changes the project's framing and needs to be known before the October 1 proposal, not after.

---

### M7 onward (post-proposal)
Scale the violation grammar (LLM-assisted proposal, schema-validated) → all 15 categories → VLM gates → full model sweep → interventions I1/I2/I3 → timestep analysis. See `README.md` §4–§9.

---

## 5. Baselines: exactly what to run, on what

### Validation baselines (prove the harness works)
| Model | Dataset | Purpose | Expected |
|---|---|---|---|
| TripoSR | `gso_val50` | metric pipeline sanity | Chamfer in published ballpark |
| TRELLIS | `gso_val50` | primary model sanity | clearly better than TripoSR |
| TRELLIS | `toys4k_val50` | second in-distribution point | consistent ranking |

### Comparison baselines (the paper's Table 1)
All of: TRELLIS, TRELLIS.2, Hunyuan3D-2.1, TripoSG, Direct3D-S2, TripoSR, Zero123-XL+LGM — evaluated on CounterShape {V, P, O} **and** on the matched in-distribution control set.

### Prior-work baselines we reimplement for comparison
| What | Why | Where |
|---|---|---|
| Cue3D-style cue perturbation (silhouette-only, shading-removed) | Shows our conflict axis measures something their ablation axis does not | Analysis section |
| Naive "more denoising steps" | Compute-matched control for any intervention gain | Table 3 |
| Mesh-repair post-processing | Rules out "just fix it afterwards" | Table 3 |

---

## 6. VLM and LLM usage (M7+)

**VLM (instrument):** `Qwen2.5-VL-7B-Instruct` locally on one A6000, plus a second model (`InternVL` family or an API model) for agreement. Jobs: perceptibility gate, recognizability gate, counting readout on outputs. Require both models to agree; audit 10% by hand and report agreement rates.

**LLM (data engineering):** part-role normalization, violation-spec proposal (schema + whitelist validated), per-category transform-code synthesis inside the validation harness, text-prompt generation.

**Hard constraint to enforce in code:** `grammar/propose.py` must reject any proposal whose `operation` is not in the whitelist in `operations.py`. No `exec` of model-written code outside the sandboxed harness in `build/`.

---

## 7. First-week checklist

- [ ] Request PartNet access (do this first — approval takes days)
- [ ] Create repo scaffold + git init
- [ ] Download GSO
- [ ] `cs-triposr` env + M0 smoke test
- [ ] M1 metric pipeline + alignment unit test
- [ ] Start `cs-trellis` install in parallel (it will take a while)
- [ ] Write `docs/compute_log.md` and `docs/blockers.md` stubs

---

## 8. Things that will go wrong, and what to do

| Symptom | Likely cause | Action |
|---|---|---|
| Chamfer numbers are absurdly large across the board | Missing pose alignment or missing scale normalization | Re-check M1 unit test |
| TRELLIS extensions fail to compile | CUDA/torch version mismatch, or `TORCH_CUDA_ARCH_LIST` unset | Use their `setup.sh` exactly; do not upgrade torch |
| First TRELLIS call hangs for minutes | `SPCONV_ALGO=auto` benchmarking | Set `SPCONV_ALGO=native` |
| Generated meshes are hollow / have holes in thin parts | Expected behaviour of the model, not a bug | Note it — it is itself a finding about thin structures |
| Our renders give worse results than the model's demo images | Domain gap in lighting/background/FOV | Re-check M3; match TRELLIS's render settings exactly |
| PartNet parts are inconsistently named across instances | Known issue with the dataset | This is what the LLM normalization step is for; build a reviewed mapping table |
| Everything is slow | Running models sequentially on one GPU | Shard objects across the 4 GPUs with 4 worker processes; these are inference jobs, no distributed training needed |
