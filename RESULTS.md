# CounterShape — Results So Far (pilot, 29 Sep 2026)

**In one sentence:** we built the full measurement pipeline and ran the first experiment on a pilot set of 20 five-legged chairs. All three 3D generators we tested *do* look at the image (they are not just retrieving a "typical chair"), but even when the fifth leg is clearly visible, the best model rebuilds it less than half the time.

> **Status of the data:** these chairs are **procedurally generated** stand-ins, used because PartNet access was still pending. PartNet access has now been granted and the download is running, so the next step is to repeat the same experiment on real PartNet chairs.

---

## 1. The question, briefly

Image-to-3D models (TRELLIS, Hunyuan3D, TripoSR) have seen thousands of four-legged chairs. If you show them a photo of a chair with **five** legs, do they:

- **build what they see** (five legs), or
- **build what they expect** (four legs, the "category prior")?

We answer this with exact ground truth: for every test object we have the **counterfactual mesh** (5 legs, what the image shows) and the **canonical mesh** (4 legs, what the prior would produce). We then measure which of the two the model's output is closer to.

---

## 2. What we ran

All runs were on the UNC cluster (node gpu1, RTX 6000 Ada 48 GB GPUs), about **7 GPU-hours** in total.

| Step | What it does | Result |
|---|---|---|
| **M0** Smoke test | Render 10 scanned objects (Google Scanned Objects, GSO), run TripoSR | ✅ 10/10 valid meshes |
| **M1** Metric pipeline | Chamfer distance + F-score, with pose alignment so different models' output orientations don't corrupt the numbers | ✅ Alignment unit test passes; TripoSR baseline measured |
| **M2** TRELLIS baseline | Run TRELLIS on the same 50 GSO objects | ✅ TRELLIS clearly better than TripoSR, as expected |
| **M3** Production renderer | Port of TRELLIS's own Blender render script (so our images look like the models' training images), plus a per-pixel "which face is visible" map | ✅ Renderer correct; no domain gap (details below) |
| **M4** Counterfactual builder | Build 20 chairs, add a fifth leg, check every result is physically valid | ✅ 20/20 pass all checks |
| **M5** Camera search | For each chair find a view where the 5th leg is **visible (V)**, **partly visible (P)**, and **hidden (O)** | ✅ 20/20 have all three views |
| **M6** First experiment | 3 models × 20 chairs × 4 conditions × 3 random seeds = 560 generated meshes, scored | ✅ Done — results in §4 |

Models tested: **TripoSR** (fast feed-forward), **TRELLIS** (native 3D, sparse voxels), **Hunyuan3D-2mini** (native 3D, different architecture).

---

## 3. Sanity checks — can we trust the measuring stick?

Before measuring anything interesting, we checked that the pipeline gives sensible numbers on ordinary objects.

**Reconstruction quality on 50 ordinary scanned objects** (lower Chamfer = better; higher F-score = better):

| Model | Chamfer ↓ | F-score @1% ↑ | F-score @5% ↑ |
|---|---|---|---|
| TripoSR | 0.077 | 0.25 | 0.80 |
| TRELLIS | **0.034** | **0.58** | **0.96** |

- TRELLIS is about **2.3× more accurate** than TripoSR, matching the published ranking. Our metrics behave as they should.
- **Pose alignment is essential.** Without it, TripoSR's error looks twice as large (0.16 instead of 0.077), because the model outputs its mesh rotated to the camera's point of view.

**Our renderer vs. the models' training renderer.** Our Blender renders line up with our geometric visibility maps at 99.96% pixel overlap, so "is the leg visible from this camera" is computed exactly. TRELLIS performs just as well on our renders as on simple test renders: the difference is not statistically significant, and it comes from 3 of 50 objects. At 1024 px, TRELLIS's own training resolution, it does **24% better**.

---

## 4. The main result (M6)

### The measurements, in plain terms

- **PDR (Prior Dominance Ratio)** says whether the output is closer to the 5-leg truth or to the 4-leg prior. On these chairs it runs from **0.35** (output is exactly the 5-leg chair) to **0.64** (output is exactly the normal 4-leg chair). **Lower = more faithful to the image.**
- **Fifth-leg recall** is the share of the fifth leg's surface that the model actually rebuilt (within 2% of the object's size). **Higher = more faithful.** This is the easiest number to read: 0.4 means "about 40% of the extra leg was reproduced".
- **Δ_EU (evidence-use gap)** = PDR when the leg is hidden − PDR when it is visible. If it's near **0**, the model ignores what's in the image. **The bigger it is, the more the model responds to what it can see.**

### Conditions

- **V**: the fifth leg is clearly visible (≥ 80% unobstructed)
- **P**: partly visible (30–60%)
- **O**: hidden behind other parts (≤ 5%)
- **C**: control, where we show the *normal* 4-leg chair from the same camera as V

### Results

![M6 results](results_figures/m6_pdr.png)

| Model | PDR V | PDR O | PDR C | Δ_EU (95% CI) | 5th-leg recall: V → O |
|---|---|---|---|---|---|
| TripoSR | 0.45 | 0.52 | 0.53 | +0.07 (+0.05 to +0.09) | 23% → 9% |
| TRELLIS | 0.39 | 0.56 | 0.56 | +0.16 (+0.14 to +0.18) | 40% → 10% |
| Hunyuan3D-2mini | 0.38 | 0.57 | 0.58 | **+0.19** (+0.17 to +0.21) | **44%** → 8% |

95% confidence intervals are over the 20 chairs. Every Δ_EU interval is well above zero.

### What it means

1. **The models do use the image.** When the fifth leg is visible, all three shift toward the 5-leg answer; when it is hidden, they don't. This rules out the most extreme version of the hypothesis, that the models simply retrieve a stereotyped chair and ignore the picture.
2. **When the evidence is missing, they fall back on the prior, which is correct.** Output with the leg hidden (O) is statistically the same as output when shown an ordinary chair (C). Guessing "four legs" when you can't see the fifth is the right call, so O sets the "100% prior" reference level.
3. **But they under-use evidence they clearly have.** Even with the leg in plain view, the best model reproduces only **~40–44%** of it, and PDR stays well above the "perfectly faithful" 0.35. This is the effect the project is built to study: **the prior wins part of the time even when the evidence is visible** (hypothesis H2).
4. **Architecture matters.** The two native-3D models (TRELLIS, Hunyuan) respond to evidence about **2.5× more** than TripoSR. Better models aren't just more accurate; they listen to the image more.
5. **Partial visibility behaves like full visibility here.** P ≈ V for every model: seeing about half the leg is enough to trigger whatever reconstruction the model is going to attempt.

### How this compares with what we expected

The proposal predicted Δ_EU would be **small** for all models, i.e. that they largely ignore the image. The pilot says the opposite: the models do respond, **just not fully**. The story moves from "models ignore evidence" to **"models use evidence, but only partly; how much, when, and why?"** That question is still interesting, and easier to defend, because we can now measure a real gap.

---

## 5. Honest caveats

- **Pilot data.** Procedural chairs are cleaner and simpler than real ones: box/cylinder legs, flat colours. Real PartNet chairs have more varied shapes, which may make the prior stronger or weaker. **These numbers must be re-measured on PartNet before going in the paper.**
- **One violation type.** We only tested "add a fifth leg" (cardinality). Other types (asymmetry, odd proportions, relocated parts) may behave very differently.
- **One size of change.** We haven't yet varied how big the violation is, which is needed for the dose-response curve.
- **Small sample.** 20 objects: enough for clear signs and tight intervals here, too few for per-category claims.
- **Two definitional changes from the original plan**, both recorded in `docs/decisions.md`:
  - "Visible fraction" now means *how much of the leg is blocked by the rest of the chair*. The original measure can never exceed ~50% for any solid part, so no view could ever count as "visible".
  - Pose alignment adds a fine-tuning step (ICP) after the 24-orientation search, because models output meshes rotated to the camera view.

---

## 6. How the full experiment improves on this pilot

| Pilot (now) | Full experiment (next) | Why it matters |
|---|---|---|
| 20 procedural chairs | **Real PartNet objects** (access granted, downloading) | Real shapes, real part structure; the result counts for the paper |
| 1 category (chair) | **~15 categories** (table, mug, lamp, faucet, scissors, …) | Shows whether the effect is general or chair-specific |
| 1 violation family (cardinality) | **6 families**: cardinality, topology, symmetry, proportion, substitution, attachment | Table 2: which kinds of "weirdness" the prior overrides most |
| 1 violation size | **3 magnitudes per family** | Figure 1: is there a threshold where the prior takes over? |
| 3 models | **7+ models** across all three paradigms (native 3D, multi-view, feed-forward) | Table 1: is under-use universal or architecture-specific? |
| 512 px renders | Also **1024 px** (TRELLIS training resolution) | Rules out "the input was too blurry" as an explanation |
| No perceptibility check | **VLM gates**: a vision model confirms the violation is visible in V and the object still looks like a chair | Guards against "the evidence wasn't really in the image" |
| Only whole-object and leg-recall metrics | **Visible vs hidden region error**, part counts, symmetry imposition | Separates "couldn't see it" from "saw it and overrode it" (H1/H2) |
| 3 seeds, diversity not yet analysed | **Seed diversity under occlusion** | H4: are models overconfident when they should be uncertain? |
| Final outputs only | **Timestep-wise PDR** inside the generation process | H3: *when* during generation the prior wins, which tells us where to intervene |
| Measurement only | **Interventions I1–I3**: guidance re-weighting, silhouette guidance, LoRA fine-tune | Second half of the paper: can we fix the under-use? |

---

## 7. Immediate next steps

1. **Finish the PartNet download** (~108 GB, running now) and extract the needed categories.
2. **Re-run M4 → M6 on real PartNet five-legged chairs.** The code is the same; only the object source changes.
3. Add the **1024 px** repeat and the **seed-diversity** analysis (H4), which is free from the existing outputs.
4. Extend to more violation families and categories.

---

## Where things are

- **Local (this folder):** `RESULTS.md`, `results_figures/` (contact sheet of the 20 chairs, visible-vs-hidden examples, main result plot)
- **Server (gpu1):** `/playpen/guam/countershape`, a git repo with all code, commits `4a324ed` and `c6b28b2`
  - `docs/decisions.md`: every design choice, with reasoning and the full numeric tables
  - `docs/compute_log.md`: GPU time per step
  - `docs/blockers.md`: data-access history

### Figures

**The 20 pilot chairs** (left of each pair: 5 legs; right: normal 4 legs):
![contact sheet](results_figures/m4_contact_sheet.png)

**Visible vs hidden conditions**: left column shows the fifth leg (V), right column hides it (O):
![V vs O](results_figures/m5_visible_vs_occluded.png)
