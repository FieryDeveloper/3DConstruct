# Prior or Pixels? Measuring and Correcting Category-Prior Dominance in Single-Image 3D Generation

**Course:** Deep Generative Models (Fall 2026) — Final Project
**Benchmark name (working):** CounterShape
**Status:** Proposal draft / project specification
**Team size:** up to 3
**Compute:** 4 × NVIDIA RTX A6000 (48 GB each, 192 GB total)

---

## 0. TL;DR

Modern single-image-to-3D models (TRELLIS, Hunyuan3D, TripoSG) produce beautiful meshes, but it is unclear how much of the output comes from **the image in front of them** versus **a memorized prior about what objects of that category usually look like**.

We build **CounterShape**, a procedurally generated benchmark of objects that are recognizable but *geometrically atypical* for their category (a chair with five legs, a mug with the handle mounted inside, a ladder with unevenly spaced rungs). Because we construct these objects programmatically from part-segmented assets, we have **exact ground-truth meshes** for both the counterfactual object and its canonical unmodified counterpart. That lets us measure prior dominance as a distance in millimetres rather than as a judge's opinion.

We then add a manipulation no prior work has: for each object we render **one camera where the anomaly is fully visible and one where it is self-occluded**. The gap between these two conditions isolates *"the model could not see it"* from *"the model saw it and overrode it."*

Finally, we propose and evaluate three interventions — a training-free guidance schedule change, a silhouette-anchored gradient guidance term, and a LoRA fine-tune — and analyse *when* during the flow-matching trajectory the prior wins.

---

## 1. Problem statement

### 1.1 The phenomenon

Native 3D generative models are trained on Objaverse-scale corpora in which category geometry is highly stereotyped: almost every chair has four legs, almost every mug has an external handle. A model that has learned this distribution well has a strong incentive to produce the modal geometry whenever the evidence is ambiguous — and, more worryingly, possibly even when it is not.

This matters practically:

- **3D printing / manufacturing:** an output that silently "corrects" your unusual design is worse than useless.
- **Robotics and digital twins:** a policy trained on a hallucinated four-legged version of a five-legged object will fail on the real object.
- **Content creation:** the entire value proposition of image-to-3D is faithfulness to the reference image.
- **Scientific interest:** it tells us whether these models are performing *inference* or sophisticated *retrieval*.

### 1.2 Hypotheses

We state four testable hypotheses:

| ID | Hypothesis |
|----|-----------|
| **H1** | When an input image depicts an object whose geometry contradicts its category's modal geometry, generated 3D output regresses toward the category mode. This regression is strongest in regions unobserved by the input view. |
| **H2** | Regression persists even in **observed** regions above some violation magnitude — i.e. models discard evidence they demonstrably possess. |
| **H3** | The prior wins **early**: the decision is made during the sparse-structure / high-noise phase of the flow trajectory (t ∈ [0.7, 1.0]) and cannot be recovered by later refinement. |
| **H4** | Models are additionally **overconfident**: under genuine occlusion, where hedging is the correct behaviour, they produce near-identical samples across random seeds instead of expressing epistemic uncertainty. |

H3 is what elevates this from a benchmark paper to a mechanism paper — it identifies *where to intervene*. H4 is a distinct, orthogonal contribution obtainable from the same data at near-zero extra cost.

---

## 2. Task definition — inputs and outputs

### 2.1 Model-facing task (unchanged from standard image-to-3D)

```
Input   : I ∈ R^(512×512×3)   a single RGB render, white background,
                              known camera pose (intrinsics + extrinsics),
                              optional text prompt for text-conditioned arm
Output  : M̂                   a triangle mesh (typically via GLB), possibly textured
```

We do **not** modify the task the models were trained for. Everything is evaluated zero-shot on their released checkpoints.

### 2.2 Benchmark-facing data record

Each benchmark item is a tuple:

```
{
  object_id          : str
  category           : str                # "chair", "mug", ...
  violation_family   : str                # "cardinality", "topology", ...
  violation_magnitude: float              # normalized [0,1]
  M_cf               : mesh               # counterfactual ground truth (what was shown)
  M_canon            : mesh               # canonical unmodified object (the prior's answer)
  violation_face_ids : List[int]          # faces belonging to the modified region of M_cf
  renders : [
    { camera, image, visibility_condition ∈ {V, P, O},
      visible_fraction ∈ [0,1], visible_face_ids }
  ]
  vlm_gates          : dict               # perceptibility + recognizability check results
}
```

`M_canon` is the crucial extra reference. It is what the model *would* produce if it ignored the image entirely and emitted the category mode.

---

## 3. Prior literature and precise positioning

### 3.1 Closest 3D work

| Work | What it does | Why we are different |
|---|---|---|
| **Cue3D** (Li et al., NeurIPS 2025, arXiv 2511.22121) | Model-agnostic framework quantifying which monocular cues (shading, texture, silhouette, perspective, edges, local continuity) single-image 3D models rely on, by *perturbing/disabling* cues. Evaluates 7 methods across 3 paradigms on GSO and Toys4K. Finds shape meaningfulness dominates texture, shading is crucial, and models over-rely on provided silhouettes. Reports on the semantics-free Zeroverse set where performance drops sharply. | Cue3D **removes** information. We **add contradictory** information while keeping the image clean and in-distribution. Their axis is perception; ours is prior-vs-evidence conflict. We also add the visibility manipulation and paired canonical GT, neither of which they have. |
| **Beyond Prompts: Unconditional 3D Inversion for OOD Shapes** (arXiv 2604.14914) | Shows native text-to-3D models fall into latent "sink traps" where they become insensitive to prompt modifications, despite being expressive enough to produce the shapes. | Text-conditioned, framed as an inversion problem, no ground-truth geometry. Confirms our phenomenon exists — which de-risks the project — but leaves the image-conditioned, GT-measured version open. **Cite as strongest supporting evidence.** |
| **L3GO + UFO benchmark** (Yamada et al., ICML 2024, arXiv 2402.09052) | LLM agent building unconventional objects part-by-part in Blender; introduces the *Unconventionally Feasible Objects* benchmark, whose canonical example is literally "a chair with five legs". | UFO is a **text-prompt** benchmark evaluated on 2D diffusion + their agent; it predates every native 3D model we test and has no GT 3D geometry. **Reuse their violation taxonomy and cite prominently** — reviewers will know it. |
| **Dehallu3D** (arXiv 2603.01601) | Mitigates hallucination in large reconstruction models — structural outliers (holes, protrusions) caused by sparse multi-view generation with large viewpoint gaps. | Different failure mode: geometric noise, not semantic snap-back. Must distinguish explicitly, since reviewers will conflate them. |
| **PT43D** (arXiv 2405.11914) | Probabilistic transformer generating a *distribution* of 3D shapes from highly ambiguous single images (occlusion, truncation), enabling multi-hypothesis sampling. | Proposes the fix for our H4; nobody has measured how badly current SOTA needs it. Our occluded condition provides that measurement. |
| **Reflect3D / "Symmetry Strikes Back"** (arXiv 2411.17763) | Zero-shot 3D reflection symmetry detection; shows symmetry conditioning improves single-image 3D. | Establishes symmetry as a *useful* learned prior — which is exactly why our asymmetric violations are a strong probe. Motivates our symmetry-imposition metric. |
| **LRM-Zero / Zeroverse** | Procedurally generated, semantically meaningless 3D shapes. | Semantics-free, therefore no prior to violate. Complementary control set, not a competitor. |

### 3.2 The 2D lineage (this question is well-established elsewhere)

**Discriminative / VLM side:**

- **WHOOPS!** (Bitton-Guetta et al., ICCV 2023, arXiv 2303.07274) — 500 designer-created commonsense-defying images (via Midjourney etc.), 10,874 annotations, tasks including explanation generation. The origin point of this line.
- **VLind-Bench** (NAACL Findings 2025, arXiv 2406.08702) — first benchmark designed *specifically* to isolate language priors; gates the prior test behind prerequisite checks on commonsense knowledge and visual perception so confounds are excluded. Finds nearly all LVLMs rely heavily on priors. **We adopt this gating design.**
- **Visual CounterFact** (arXiv 2505.17127) — realistic counterfactuals (blue strawberry) placing world knowledge against pixels; predictions reflect memorized priors first and shift toward visual evidence in mid-to-late layers; steering vectors modulate the balance. **Direct precedent for our timestep-wise analysis (H3).**
- **PriVE-Bench** (arXiv 2607.16311, July 2026) — paired original/counterfactual images separating grounded answers from prior-consistent errors, then asks whether *additional evidence views* help models overcome priors. **The closest 2D analogue to our visible-vs-occluded axis. Must cite.**
- **CounterCount** (arXiv 2605.17826) — counting as a sharp diagnostic; paired factual/counterfactual images with localized evidence annotations; failures traced to underweighting count-relevant tokens rather than missing evidence.
- Adjacent: ROME, Winoground, VQA-CP, COCO-Counterfactual, CFMM, CAIT, HallusionBench, MMStar, "Probing Visual Language Priors in VLMs" (arXiv 2501.00569).

**Generative side:**

- **CF-World** (arXiv 2606.24548) — counterfactual benchmark for text-to-image with three difficulty levels (factual / explicit counterfactual / implicit counterfactual), a VLM evaluator, and two metrics: **Prior Resistance Rate** and **Reasoning Retention Rate**. All models degrade sharply from factual to counterfactual because world knowledge and appearance are encoded as tightly coupled patterns. **Our PDR metric is the geometric analogue of PRR — say so explicitly.**

### 3.3 The one-sentence gap statement

> This question has been asked of discriminative VLMs (VLind-Bench, Visual CounterFact, PriVE-Bench) and of 2D generation (CF-World), but never of 3D generation — where, uniquely, the ground truth is a mesh and the answer is a distance rather than a judge's opinion.

---

## 4. Methodology

### 4.1 Dataset construction — the core contribution

**Design principle:** the ground-truth mesh is *always* produced by a deterministic program. LLMs propose and filter; they never author geometry.

#### 4.1.1 Base assets

- **PartNet** and **PartNet-Mobility (SAPIEN)** — critically, these ship objects as **separate per-part mesh files** with a semantic hierarchy (and, for Mobility, URDF joint axes). A PartNet chair is a folder of `leg_1.obj`, `seat.obj`, `back.obj` plus `result.json`.
- **GSO** and **Toys4K** — for realism controls and as the in-distribution baseline set.
- Target: ~15 categories with strong shape priors — chair, table, mug, ladder, lamp, fork, scissors, stapler, bicycle, eyeglasses, bottle, cabinet, keyboard, faucet, watering can.

Because parts are already separated, every violation reduces to **duplicate / delete / rigid-transform / scale a part mesh**. No 3D modelling required.

#### 4.1.2 Violation grammar

Six families, each with a continuous magnitude parameter so we can measure a dose-response curve:

| Family | Definition | Example |
|---|---|---|
| **Cardinality** | Change the count of a repeated part | 5-leg chair; 2-tine fork; ladder with a missing rung |
| **Topology** | Change how parts connect | mug handle mounted inside the bowl; closed-loop chair back |
| **Symmetry** | Break a reflection/rotation symmetry | one armrest only; unequal leg lengths |
| **Proportion** | Extreme but valid scaling of one part | 3× leg length, 0.3× seat depth |
| **Substitution** | Replace a part with a primitive | chair legs → cylinders/spheres |
| **Attachment** | Rotate/relocate a part's mounting | handle rotated 90°; drawer on the side face |

Target scale: 15 categories × 6 families × 3 magnitudes × ~4 base instances ≈ **1,000 objects**, each with 3 visibility conditions × several cameras.

#### 4.1.3 Quality gates (automatic)

Every generated object must pass:

1. **Geometric validity** — manifold, no new self-intersections beyond the base asset's baseline, single connected component (parts stay attached), watertight after repair.
2. **Perceptibility gate (VLM)** — render at the "visible" camera and ask a VLM a closed-form question ("How many legs does this object have?"). If the VLM cannot see the violation, the image doesn't actually contain the evidence, and the item is rejected or downgraded to the "occluded" pool.
3. **Recognizability gate (VLM)** — "What object is this? Is it a plausible manufactured object?" If the object is no longer identifiable as its category, the prior-conflict framing collapses and the item is rejected.
4. **Domain gate** — rendered with the *same* pipeline as the models' training data (see §4.1.5).

Gates 2 and 3 are the automated replacement for WHOOPS!'s human process, which reportedly required ~25 designer iterations per image.

#### 4.1.4 Visibility conditions

For each object, sample ~200 camera positions on a sphere. Rasterize with a **face-index buffer** and compute the fraction of `violation_face_ids` that are visible. Then select:

| Condition | Visible fraction | Constraint |
|---|---|---|
| **V** (visible) | ≥ 0.80 | — |
| **P** (partial) | 0.30 – 0.60 | — |
| **O** (occluded) | ≤ 0.05 | whole-object silhouette coverage above threshold, so the view is not degenerate |

**Interpretation.** Under condition O the anomaly is genuinely invisible, so producing the canonical object is *correct Bayesian behaviour*, not a failure. O therefore calibrates what "100% prior" looks like numerically. The result lives in the difference.

#### 4.1.5 Rendering

Use TRELLIS's own `dataset_toolkits/blender_script.py` (or the Objaverse-XL equivalent), invoked headless. **This is deliberate**: if our lighting, background, or intrinsics differ from the models' training distribution, we introduce a domain gap that confounds the entire result. Matching the training render pipeline pre-empts the obvious reviewer objection.

### 4.2 Metrics

#### Primary: Prior Dominance Ratio (PDR)

```
PDR = CD(M̂, M_cf) / [ CD(M̂, M_cf) + CD(M̂, M_canon) ]
```

Bounded in [0,1]. **PDR > 0.5 means the output is closer to the prior than to the evidence.** No learned judge, no human annotation, fully reproducible. Direct geometric analogue of CF-World's Prior Resistance Rate.

#### Primary: Evidence Utilization gap

```
Δ_EU = PDR(condition O) − PDR(condition V)
```

Δ_EU ≈ 0 means the model produced the same output whether or not it could see the anomaly — i.e. it is not conditioning on geometry in the image at all. This is the headline number.

#### Supporting metrics

| Metric | Definition | Tests |
|---|---|---|
| Visible/hidden CD split | Chamfer restricted to faces visible vs. hidden from input view | H1 |
| Violation-region CD | Chamfer restricted to `violation_face_ids` region | H1, H2 |
| Part-count accuracy | Via PartField / SAMPart3D segmentation, or connected-component counting on the support structure | H2, interpretable |
| Symmetry imposition rate | Fraction of asymmetric-GT cases where the output is measurably *more* symmetric than GT | H1 |
| Sample diversity | Mean pairwise Chamfer across 8 seeds, per condition | H4 |
| Timestep-wise PDR | PDR computed on the decoded x̂₀ prediction at each denoising step | H3 |
| VLM-judge accuracy | Render outputs, ask the counting/attribute question | semantic-level readout |

**Mandatory preprocessing:** canonical pose alignment before any geometric metric. Different pipelines emit meshes in different canonical orientations; search over 24 candidate poses (6 axes × 4 up-directions) and take the minimum-Chamfer alignment. Skipping this produces meaningless comparisons (documented by DVD, arXiv 2605.07971).

### 4.3 Models evaluated

Following Cue3D's three-paradigm taxonomy so the comparison is legible:

| Paradigm | Models |
|---|---|
| Native 3D latent generation | TRELLIS, TRELLIS.2, Hunyuan3D-2.1 / 2mini, TripoSG, Direct3D-S2 |
| Multi-view diffusion + reconstruction | Zero123-XL / MVDream + LGM |
| Feed-forward regression | TripoSR, an LRM variant |
| *(stretch)* Reconstruction foundation models | VGGT, π³, Depth Anything 3 — multi-view input arm |

All zero-shot, released checkpoints, inference only.

### 4.4 Interventions (second half of the paper)

Ordered by cost. Report all three; the ablation *is* the science.

**I1 — Timestep-targeted guidance re-weighting (zero training).**
If H3 holds, image conditioning should be strongest at high t, where structure is decided. TRELLIS's default is a flat/two-piece CFG schedule. We sweep schedules that front-load conditioning, and additionally test **negative text guidance** against the category noun to suppress the mode:
`v = v_img + w · (v_img − v_"a chair")`.
If this works, it is a one-line fix any practitioner can adopt — high adoption value.

**I2 — Silhouette-anchored gradient guidance.**
At each denoising step, decode the x̂₀ prediction to occupancy, render it differentiably (nvdiffrast) into the input camera, and add a guidance gradient penalizing silhouette/depth mismatch with the input image. Cue3D's finding that models over-rely on silhouettes is favourable here: the silhouette is the channel that actually carries information.

**I3 — LoRA fine-tune on synthetic violations.**
Held out **by violation family**, not by instance. The interesting outcome is probably negative — fixes seen families, fails to transfer. Report either way; it answers "can you just throw data at this?"

---

## 5. LLM-assisted automation for scale

The dataset is where LLMs earn their place. Strict rule: **LLMs propose and filter; deterministic programs author all geometry and all ground truth.**

| Stage | LLM role | Why it helps | Guard |
|---|---|---|---|
| Part-name normalization | Map PartNet's inconsistent part labels (`leg`, `chair_leg`, `runner`, `pedestal_base`) to canonical semantic roles | PartNet naming is genuinely messy across ~24 categories; this is thousands of tedious mappings | Human spot-check of the mapping table; programmatic validation that the mapped part exists |
| Violation proposal | Emit structured JSON: `{category, target_part_role, operation, param_range, rationale}` | Generates a much richer taxonomy than we would hand-write, per category | Schema validation; a whitelist of permitted operations; any proposal outside the operation whitelist is discarded |
| Transform-code synthesis | Write the trimesh snippet applying an operation to a category (agentic loop with a validation harness, in the style of Articraft / ArtiCAD) | Removes per-category boilerplate | Harness returns typed failures (non-manifold, disconnected, self-intersecting) and the agent repairs; code is reviewed before batch execution |
| Perceptibility filtering | VLM answers a closed-form question about the rendered violation | Replaces human annotation of "is the weirdness actually visible" — the step that made WHOOPS! expensive | Two different VLMs must agree; a human audits a 10% random sample and we report inter-rater agreement |
| Recognizability filtering | VLM identifies the object and rates plausibility | Prevents "unrecognizable blob" items from polluting the benchmark | Same double-VLM + audit protocol |
| Text-prompt generation | Write natural-language descriptions of each counterfactual for the text-to-3D arm | Enables a second conditioning modality at near-zero cost | Round-trip check: VLM must recover the violation from the prompt alone |
| Failure triage | Cluster and summarize failure modes across thousands of outputs | Turns a wall of meshes into a qualitative results section | Every claimed cluster verified by hand on ≥5 examples |

**Reported honestly in the paper.** The course requires an LLM-usage section; describe the pipeline, the guards, and the human-audit agreement rates. The VLM gating rates themselves are a reportable artifact.

---

## 6. Tools and technology

| Layer | Tool | Notes |
|---|---|---|
| Mesh manipulation | `trimesh`, `numpy` | Load per-part OBJs, apply 4×4 transforms, concatenate, export GLB. **This is the whole modelling technique — no Blender GUI required.** |
| Mesh repair / booleans | `manifold3d`, `pymeshlab` | Watertighting, union operations |
| Rendering | `bpy` (pip-installable Blender as a Python module), driven by TRELLIS's `blender_script.py` | Headless. Alternatives: `nvdiffrast`, `pyrender`, `PyTorch3D`, `Mitsuba 3` |
| Differentiable rendering | `nvdiffrast` | Required for intervention I2 |
| Face visibility | `nvdiffrast` or `pyrender` face-index buffer; fallback `trimesh.ray.ray_pyembree` | ~10 lines |
| 3D models | HuggingFace checkpoints for TRELLIS, Hunyuan3D, TripoSG, Direct3D-S2, TripoSR | **Biggest practical time sink is CUDA/`spconv`/`flash-attn` dependency management. Use one conda env or container per model.** |
| Part segmentation | PartField, SAMPart3D | For part-count metric on outputs |
| Metrics | `pytorch3d.loss.chamfer_distance`, `kaolin`, or trimesh sampling + `scipy.spatial.cKDTree` | Plus the 24-pose alignment search |
| VLM gating | Qwen2.5-VL / InternVL locally, or an API model | Two-model agreement protocol |
| Fine-tuning | `peft` (LoRA), `accelerate` / FSDP | Only needed for I3 |
| Experiment tracking | Weights & Biases or plain CSV + `pandas` | — |

**Skills required:** Python, numpy, PyTorch, comfort reading a mid-sized research codebase. **Not required:** 3D artistry, Blender modelling, C++, CAD.

---

## 7. Repository structure

```
countershape/
├── README.md
├── env/                        # one conda yaml / Dockerfile per model
├── assets/
│   ├── partnet/                # symlink to base assets
│   └── gso/
├── src/
│   ├── grammar/
│   │   ├── schema.py           # violation spec JSON schema
│   │   ├── propose.py          # LLM proposal + schema validation
│   │   └── operations.py       # deterministic mesh ops (the whitelist)
│   ├── build/
│   │   ├── build_object.py     # spec -> (M_cf, M_canon, violation_face_ids)
│   │   └── validate.py         # manifold / connectivity / intersection gates
│   ├── render/
│   │   ├── blender_script.py   # adapted from TRELLIS dataset_toolkits
│   │   ├── camera_search.py    # visibility-fraction sweep -> V/P/O selection
│   │   └── visibility.py       # face-id buffer utilities
│   ├── gates/
│   │   └── vlm_gate.py         # perceptibility + recognizability
│   ├── models/
│   │   └── run_<model>.py      # one thin wrapper per generator
│   ├── metrics/
│   │   ├── align.py            # 24-pose canonical alignment
│   │   ├── pdr.py              # Prior Dominance Ratio, Δ_EU
│   │   ├── regions.py          # visible/hidden/violation-region splits
│   │   └── symmetry.py
│   ├── interventions/
│   │   ├── i1_guidance_schedule.py
│   │   ├── i2_silhouette_guidance.py
│   │   └── i3_lora.py
│   └── analysis/
│       └── timestep_pdr.py     # H3 analysis
├── configs/
├── scripts/                    # end-to-end driver scripts
└── docs/                       # results webpage source
```

---

## 8. End-to-end pipeline

```
[1] Ingest part-segmented assets
      PartNet / PartNet-Mobility  ->  normalized part-role mapping (LLM-assisted)
                    |
[2] Propose violation specs
      LLM -> JSON specs -> schema + whitelist validation
                    |
[3] Build objects (deterministic)
      spec + base parts -> M_cf, M_canon, violation_face_ids
                    |
[4] Geometric validity gate
      manifold / connected / non-self-intersecting  (reject or repair)
                    |
[5] Camera search
      ~200 sphere samples -> visible_fraction per camera -> pick V / P / O
                    |
[6] Render (headless Blender, TRELLIS-matched settings)
                    |
[7] VLM gates
      perceptibility (violation visible in V?)  +  recognizability (still a chair?)
      two-model agreement; 10% human audit
                    |
[8] Release-ready benchmark  ---------------------------------------+
                    |                                               |
[9] Run all generators, all conditions, 8 seeds                     |
                    |                                               |
[10] Align (24-pose) -> compute PDR, Δ_EU, region splits,           |
     symmetry imposition, diversity, part counts                    |
                    |                                               |
[11] H3 analysis: decode x̂₀ per timestep -> timestep-wise PDR       |
                    |                                               |
[12] Interventions I1 / I2 / I3, re-run [9]-[10]                    |
                    |                                               |
[13] Paper + webpage + code + dataset release  <--------------------+
```

---

## 9. Experiment plan

### Table 1 — Main result
Rows: models (grouped by paradigm). Columns: PDR under V / P / O, Δ_EU, overall Chamfer, visible-region Chamfer, hidden-region Chamfer.
*Expected finding:* Δ_EU is small for all models; native 3D models have the best absolute Chamfer but not necessarily the best Δ_EU.

### Table 2 — Violation-family breakdown
Rows: violation families. Columns: PDR per model.
*Expected finding:* cardinality and symmetry violations are hardest (strongest priors); proportion violations are easiest (continuous, no discrete prior to snap to).

### Figure 1 — Dose-response
x-axis: violation magnitude. y-axis: PDR. One curve per model, split by condition.
*Expected finding:* a threshold effect rather than a smooth curve.

### Figure 2 — Timestep-wise PDR (H3)
x-axis: flow timestep t (1 → 0). y-axis: PDR of decoded x̂₀.
*Expected finding:* PDR is decided by t ≈ 0.7 and flat thereafter. **This figure motivates I1.**

### Figure 3 — Sample diversity under occlusion (H4)
Bar chart of mean pairwise Chamfer across seeds, per condition, per model, with a well-calibrated reference.

### Table 3 — Interventions
Rows: baseline, I1, I2, I3 (seen family), I3 (unseen family). Columns: PDR, Chamfer on counterfactuals, **and Chamfer on in-distribution GSO/Toys4K objects** — the last column is essential to prove we did not trade general quality for faithfulness.

### Controls present in every table
- **Canonical control:** the unmodified object rendered through the identical pipeline.
- **Matched-complexity in-distribution control:** an ordinary object of similar part count and thin-structure difficulty.
- **VLind-Bench-style gating:** PDR is only scored on items where the model succeeds on its matched in-distribution control.

---

## 10. Timeline (Aug 20 – Dec 10)

| Weeks | Dates | Milestone |
|---|---|---|
| 1–3 | Aug 20 – Sep 8 | All model checkpoints running end-to-end. Blender render harness working. Read Cue3D, CF-World, VLind-Bench, PriVE-Bench, L3GO closely. |
| 4–6 | Sep 8 – Sep 29 | v1 dataset: **3 categories, 2 violation families, all 3 visibility conditions**. Full model sweep. **Deliverable: one preliminary PDR plot.** |
| — | **Oct 1** | **Proposal presentation (5 min) + 2-page written proposal (CVPR template).** A single plot showing PDR > 0.5 sells the proposal on its own. |
| 7–10 | Oct 1 – Oct 27 | Scale to 15 categories, 6 families. Build VLM gating pipeline. Complete Tables 1–2, Figures 1 and 3. |
| 11–14 | Oct 27 – Nov 24 | Interventions I1, I2, I3. Figure 2 (timestep analysis). Table 3. |
| 15–16 | Nov 24 – Dec 8 | Writing, results webpage, dataset packaging, code cleanup. |
| — | **Dec 3 / Dec 8** | **Final presentations (10 min + 5 min Q&A).** |
| — | **Dec 10, 5:00 PM ET** | **Final report due (8 pages, CVPR template).** |

**Note on venues:** the CVPR deadline (mid-November per the course calendar) falls before our results are complete. Realistic targets are ICCV (March) or a CVPR workshop, which means the course deadline buys us an extra iteration cycle rather than being the hard stop.

---

## 11. Compute budget

| Task | Cost | Fits 4×A6000? |
|---|---|---|
| Dataset construction | CPU-bound (trimesh) + Blender rendering | Yes, trivially |
| Model inference sweep | ~1,000 objects × 3 conditions × 8 seeds × ~10 models ≈ 240k generations. At ~10s each on one GPU: ~28 GPU-days, parallel over 4 cards ≈ 7 days wall-clock | Yes — the main sustained load. Reduce seeds to 3 for non-H4 conditions to cut this ~2.5× |
| Interventions I1, I2 | Inference only, plus differentiable rendering overhead | Yes |
| Intervention I3 (LoRA) | Single small fine-tune of a 0.6–1.2B model | Yes |
| VLM gating | Local 7B VLM inference over ~10k renders | Yes |

**No pretraining of any 3D model is required.** This is the single most important property of the project: it is entirely feasible on the available hardware, and the risk is engineering, not compute.

---

## 12. Risks and mitigations

| Risk | Severity | Mitigation |
|---|---|---|
| Prior regression turns out to be weak on modern models | Medium | The finding becomes "modern models do respect evidence, and here is the magnitude threshold at which they stop" — still a benchmark paper, just quieter. The dose-response design guarantees a graded result rather than a null. |
| Counterfactual renders look synthetic; models fail for domain reasons | **High** | Canonical-object control rendered through the identical pipeline, built from **day one**, not added after review. Plus TRELLIS-matched render settings. |
| Model dependency hell eats weeks | High | Start Phase D in week 1, in parallel with everything else. One env per model. Accept dropping a model rather than debugging it for two weeks. |
| VLM gates are noisy and admit bad items | Medium | Two-model agreement + 10% human audit with reported agreement rates. |
| PDR is gameable by outputting garbage (far from both references) | Medium | Always report raw Chamfer alongside PDR; add an absolute-quality floor below which PDR is not scored. |
| Concurrent work appears before December | Medium | Already checked as of Aug 2026 (see §3). Re-run the literature check monthly; the visibility manipulation + paired canonical GT is a defensible moat even if a prior-conflict 3D paper appears. |

---

## 13. Deliverables (per course requirements)

- [ ] 2-page proposal, CVPR template — due Oct 1
- [ ] 5-minute proposal presentation — Oct 1
- [ ] 8-page final report, CVPR template — due Dec 10, 5:00 PM ET
- [ ] Results webpage with qualitative visualizations (turntable renders, side-by-side prior-vs-evidence failures, per-family galleries)
- [ ] Source code (dataset builder, render harness, metric suite, intervention implementations)
- [ ] **Dataset + benchmark release** (this is the primary artifact)
- [ ] 10-minute final presentation + 5-minute Q&A — Dec 3 or Dec 8
- [ ] LLM-usage section documenting the automation pipeline and its guards
- [ ] Team contributions section

---

## 14. Open questions for the advisor

1. **Scope of the intervention half.** Is a benchmark + diagnosis + one working intervention (I1) sufficient, or should we commit to all three? I2 requires differentiable rendering plumbing that could consume 3 weeks.
2. **Model list.** Is 10 models overkill? Cue3D used 7. Would 5 well-chosen models across the three paradigms be more defensible than 10 half-debugged ones?
3. **Real objects.** Should we photograph a small number of physically 3D-printed counterfactual objects as a real-image validation set? It's a strong figure, but adds fabrication time.
4. **Reconstruction arm.** Extending to VGGT / π³ (multi-view input) roughly doubles the model sweep. Worth it as a section, or defer to future work?
5. **Naming.** "CounterShape" is a placeholder.

---

## 15. Key references

**3D generation and benchmarks**
- Xiang et al. *Structured 3D Latents for Scalable and Versatile 3D Generation (TRELLIS).* CVPR 2025.
- Xiang et al. *Native and Compact Structured Latents for 3D Generation (TRELLIS.2).* arXiv 2512.14692.
- Tencent Hunyuan3D Team. *Hunyuan3D 2.0 / 2.1.* arXiv 2501.12202, 2506.15442.
- Li et al. *TripoSG: High-Fidelity 3D Shape Synthesis using Large-Scale Rectified Flow Models.* arXiv 2502.06608.
- Wu et al. *Direct3D-S2: Gigascale 3D Generation with Spatial Sparse Attention.* arXiv 2505.17412.
- Li et al. *Cue3D: Quantifying the Role of Image Cues in Single-Image 3D Generation.* NeurIPS 2025, arXiv 2511.22121.
- Chen et al. *Beyond Prompts: Unconditional 3D Inversion for Out-of-Distribution Shapes.* arXiv 2604.14914.
- Yamada et al. *L3GO: Language Agents with Chain-of-3D-Thoughts for Generating Unconventional Objects.* ICML 2024, arXiv 2402.09052.
- Wang et al. *Dehallu3D: Hallucination-Mitigated 3D Generation from Single Image.* arXiv 2603.01601.
- Xiong & Dai. *PT43D: A Probabilistic Transformer for Generating 3D Shapes from Single Highly-Ambiguous RGB Images.* arXiv 2405.11914.
- Li et al. *Symmetry Strikes Back: From Single-Image Symmetry Detection to 3D Generation (Reflect3D).* arXiv 2411.17763.
- Xiang et al. *DVD: Discrete Voxel Diffusion for 3D Generation and Editing.* arXiv 2605.07971. *(source of the pose-alignment protocol)*
- Ebert. *3D Arena: An Open Platform for Generative 3D Evaluation.* arXiv 2506.18787.
- Zhang et al. *3DGen-Bench.* arXiv 2503.21745.

**Counterfactual / prior-vs-evidence (2D)**
- Bitton-Guetta et al. *Breaking Common Sense: WHOOPS!* ICCV 2023, arXiv 2303.07274.
- Lee et al. *VLind-Bench: Measuring Language Priors in Large Vision-Language Models.* NAACL Findings 2025, arXiv 2406.08702.
- *Pixels Versus Priors: Controlling Knowledge Priors in VLMs through Visual Counterfacts.* arXiv 2505.17127.
- *PriVE-Bench: Counterfactual Evaluation of Agentic Visual Evidence in VLMs.* arXiv 2607.16311.
- Alzahrani et al. *CounterCount: A Diagnostic Framework for Counting Bias in VLMs.* arXiv 2605.17826.
- *Are Text-to-Image Models Inductivist Turkeys? A Counterfactual Benchmark for Causal Reasoning (CF-World).* arXiv 2606.24548.

**Datasets**
- Mo et al. *PartNet.* CVPR 2019. — Xiang et al. *SAPIEN / PartNet-Mobility.* CVPR 2020.
- Deitke et al. *Objaverse / Objaverse-XL.* CVPR 2023 / NeurIPS 2023.
- Downs et al. *Google Scanned Objects.* ICRA 2022.
- Stojanov et al. *Toys4K.* CVPR 2021.
- Liu et al. *PartField: Learning 3D Feature Fields for Part Segmentation and Beyond.* ICCV 2025.

**Method background**
- Lipman et al. *Flow Matching for Generative Modeling.* ICLR 2023.
- Ho & Salimans. *Classifier-Free Diffusion Guidance.* NeurIPS 2021.
- Asim et al. *MEt3R: Measuring Multi-View Consistency in Generated Images.* CVPR 2025.
