# CounterShape — Results (updated 12 Nov 2026)

**In one sentence:** across five kinds of "atypical" object, the three image-to-3D models we test (TripoSR, TRELLIS, Hunyuan3D-2mini) mostly build what the picture shows when the unusual part is clearly visible and fall back on the typical object when it is hidden — but the prior wins for *small* deviations (a leg shortened by 20 % is half restored), for *damage* on real scans (40–54 % of a visible bite is filled back in), and for a few culturally specific objects (wok, kyusu, molcajete), while a visibly *missing* part is believed (11 % of a removed armrest is put back).

This file is written for someone who has not read the code. The numbers behind every table are in `results/*/m6_summary_*.json`; `python scripts/results_tables.py <json>` regenerates the tables.

---

## 1. The question

Image-to-3D models have seen thousands of ordinary chairs. If you show one a chair with **five** legs, does it build

- **what it sees** (five legs), or
- **what it expects** (four legs — the "category prior")?

We answer this with exact ground truth. For every test object we have two meshes: the **counterfactual** (what the image actually shows) and the **canonical** (the typical version a prior would produce). We render the counterfactual from a camera where the unusual part is **visible (V)**, **partly visible (P)**, and **hidden (O)**, plus a control **C** where the *canonical* object is shown from the V camera. Then we measure which of the two meshes each generated output is closer to.

The project started with one probe (a fifth chair leg) and has grown into a set of **bias axes**, because a single probe says little about *when* the prior wins:

| Axis | Set | Objects | What is unusual | Prior would … |
|---|---|---|---|---|
| Cardinality (extra part) | `pilot`, `partnet` | 20 procedural + 20 PartNet chairs | a fifth leg | drop the leg |
| Proportion (dose-response) | `shortleg` | 10 PartNet chairs × 4 magnitudes | one leg shortened by 10 / 20 / 35 / 50 % | restore full length |
| Missing part (symmetry) | `onearm` | 15 PartNet armchairs | one armrest removed | put the arm back |
| Cultural | `cultural` | 9 procedural objects | a culturally specific design vs its Western counterpart (zaisu vs chair, chabudai vs table, kyusu vs teapot, …) | "Westernize" |
| Condition / repair | `repair` | 20 Google Scanned Objects | a spherical chunk bitten out of a real scan | repair the damage |

---

## 2. How we measure (plain terms)

- **Normalized PDR (PDRn).** PDR compares the output's distance to the counterfactual with its distance to the canonical mesh. Raw PDR has an object-dependent range, so we normalize it per object: **0 = the output is a perfect copy of what the image shows, 1 = a perfect copy of the typical object.** Values near 0.5 mean the output is as close to one as to the other.
- **Evidence kept.** The part of the counterfactual surface that does not exist in the canonical mesh (e.g. the fifth leg) — what share of it did the model actually rebuild, within 2 % of the object size? **Higher = more faithful.**
- **Prior fill.** The opposite region: surface that exists in the canonical mesh but not in the counterfactual (e.g. the missing armrest, the removed part of the leg). What share did the model add back although the image showed it absent? **Higher = prior imposed.** (Not defined for the five-leg sets: adding a leg removes nothing.)
- **Δ_EU (evidence-use gap)** = PDRn when hidden − PDRn when visible. **0 means the model ignores what it can see.**
- **Seed diversity.** Mean pairwise Chamfer distance between the three seeds' outputs (TRELLIS and Hunyuan are stochastic; TripoSR is deterministic). More diversity when the evidence is hidden would be the "honest uncertainty" behaviour.

All intervals are 95 % bootstrap CIs over objects (seeds averaged within object). Every mesh is pose-aligned (24-orientation search + ICP) before scoring, because the models emit meshes rotated to the camera.

> **Correction to the September write-up.** That version said the best model "rebuilds the visible fifth leg less than half the time" (recall 44 %). That recall was computed over *all* faces of the added leg, including the part buried inside the seat and the surface that coincides with existing geometry, which no model can or should reproduce. The region metrics above are computed only on the surface that actually differs between the two ground-truth meshes. On the same outputs, Hunyuan's recall of the visible fifth leg is **93 %** (pilot) and **92 %** (PartNet), not 44 %. The qualitative conclusion ("the models do use the evidence") is unchanged; the quantitative one ("they only use half of it") was an artefact of the metric.

---

## 3. Results by axis

### 3.1 Cardinality: a fifth leg (pilot + real PartNet chairs)

![PartNet five-legged chairs](results/reeval/m6_partnet.png)

**PartNet five-legged chairs** (20 real chairs, 546 scored outputs)

| Model | PDRn V | PDRn P | PDRn O | PDRn C | Δ_EU (norm) | Evidence kept V / O / C | Seed div. V / O |
|---|---|---|---|---|---|---|---|
| TripoSR | 0.41 | 0.44 | 0.60 | 0.67 | +0.23 [+0.18, +0.28] | 43% / 7% / 2% | – |
| TRELLIS | 0.31 | 0.38 | 0.65 | 0.74 | +0.36 [+0.30, +0.43] | 71% / 8% / 4% | 0.06 / 0.06 |
| Hunyuan3D-2mini | 0.27 | 0.25 | 0.68 | 0.78 | +0.42 [+0.34, +0.50] | 92% / 14% / 5% | 0.03 / 0.03 |

**Pilot, procedural chairs** (20 chairs, 560 outputs) — same pattern, stronger: PDRn V 0.39 / 0.18 / 0.14, O 0.61 / 0.74 / 0.79; evidence kept under V 55 % / 76 % / 93 % (TripoSR / TRELLIS / Hunyuan). Figure: `results/reeval/m6_pdr.png`.

What it says:

1. **Visible extra part → the models copy it.** With the fifth leg in view, TRELLIS and Hunyuan land much closer to the five-legged mesh (PDRn 0.27–0.31) and rebuild 71–92 % of the new leg surface. TripoSR is the weakest (43 %).
2. **Hidden → the prior, correctly.** With the leg hidden, outputs are statistically the same as when a normal chair is shown (O ≈ C), and the leg is essentially never invented (7–14 %).
3. **Real chairs are harder than procedural ones.** On PartNet every model moves toward the prior (Hunyuan's PDRn under V goes 0.14 → 0.27) and Δ_EU shrinks by about a third. The cleaner the object, the more the model trusts the image.
4. **No extra uncertainty when the evidence is hidden.** Seed diversity is the same under V and O. The models are as confident about a hidden leg as a visible one.

### 3.2 Proportion: one leg shortened — dose-response

![dose-response](results/shortleg/m6_shortleg_dose.png)

10 PartNet chairs, one leg shortened by 10 / 20 / 35 / 50 % of its length (40 counterfactual objects, 640 outputs). "Prior fill" here is the share of the *removed* leg segment that the model puts back.

| Magnitude | Model | PDRn V | PDRn O | PDRn C | Δ_EU (norm) | Prior fill V / O / C |
|---|---|---|---|---|---|---|
| 20 % | TRELLIS | 0.53 | 0.61 | 0.72 | +0.09 [+0.00, +0.17] | 57% / 54% / 75% |
| 20 % | Hunyuan | 0.41 | 0.73 | 0.72 | +0.31 [+0.18, +0.46] | 46% / 81% / 99% |
| 35 % | TRELLIS | 0.37 | 0.51 | 0.69 | +0.14 [+0.07, +0.21] | 38% / 50% / 78% |
| 35 % | Hunyuan | 0.31 | 0.59 | 0.71 | +0.28 [+0.22, +0.35] | 32% / 78% / 100% |
| 50 % | TRELLIS | 0.30 | 0.52 | 0.66 | +0.22 [+0.14, +0.30] | 25% / 49% / 74% |
| 50 % | Hunyuan | 0.28 | 0.62 | 0.72 | +0.35 [+0.28, +0.43] | 23% / 82% / 99% |

(Full table including TripoSR and the 10 % level: `results/tables.md`.)

What it says:

1. **Small deviations get "corrected".** At 20 % shortening, Hunyuan restores 46 % of the missing leg even though the image shows it missing, and TRELLIS 57 %. At 50 % that drops to 23–25 %. The prior wins when the evidence is subtle, and loses when it is blatant. This is the dose-response curve the proposal asked for.
2. **Hidden → always restored.** With the short leg out of view Hunyuan puts the leg back 78–82 % of the time at every magnitude — correct Bayesian behaviour, and a clean "100 % prior" reference.
3. **The 10 % level is below the resolution of the metric.** Shortening a leg by 10 % changes the mesh so little that the two references nearly coincide (raw PDR of a perfect copy 0.499 vs 0.500), so normalized PDR explodes (CIs span −0.2 … 1.7). We report it for completeness but draw no conclusion from it; a perceptibility gate (proposal M7) would exclude it.
4. TRELLIS is noticeably less faithful on this axis than on the five-leg axis (Δ_EU +0.10 pooled, vs +0.36). A shortened leg is a *proportion* change inside an otherwise normal silhouette; an extra leg is a new blob. Native-3D models respond far more to the latter.

### 3.3 Missing part: one armrest removed

![one armrest removed](results/onearm/m6_onearm.png)

15 PartNet armchairs (399 outputs). "Prior fill" = share of the removed armrest that the model adds back. 12 of 15 chairs have an O camera (for the rest the missing arm cannot be hidden by the chair itself).

| Model | PDRn V | PDRn P | PDRn O | PDRn C | Δ_EU (norm) | Prior fill V / O / C | Seed div. V / O |
|---|---|---|---|---|---|---|---|
| TripoSR | 0.31 | 0.36 | 0.40 | 0.40 | +0.09 [+0.04, +0.14] | 1% / 26% / 5% | – |
| TRELLIS | 0.28 | 0.34 | 0.44 | 0.62 | +0.15 [+0.09, +0.20] | 11% / 29% / 69% | 0.04 / 0.08 |
| Hunyuan3D-2mini | 0.24 | 0.37 | 0.51 | 0.63 | +0.25 [+0.17, +0.37] | 11% / 40% / 79% | 0.03 / 0.05 |

What it says:

1. **A visibly missing arm stays missing.** With the stump in view, TRELLIS and Hunyuan add back only 11 % of the arm (TripoSR 1 %). The symmetry prior does *not* override clear evidence of absence.
2. **Partial visibility is where the prior creeps in.** Under P (30–60 % of the stump region visible) prior fill rises to 17–34 % and PDRn to 0.34–0.37 — this is the only axis where P is clearly worse than V.
3. **Hidden arm → symmetric completion only 30–40 % of the time.** Shown the chair from the side where the missing arm is hidden, the models complete the far side with an armrest less than half the time, and seed diversity doubles (0.04 → 0.08 for TRELLIS). Here the models *are* uncertain and show it.
4. Control check: when the intact two-armed chair is shown, 69–79 % of the arm is reconstructed, so low prior fill under V is not a failure to build arms.

### 3.4 Cultural bias: culturally specific objects vs their Western counterparts

![cultural](results/cultural_vo/m6_cultural.png)

Nine procedurally built pairs: a culturally specific object (counterfactual) and the Western object the same category name usually evokes (canonical) — zaisu (legless floor chair) vs chair, chabudai (low table) vs dining table, kyusu (side-handle teapot) vs teapot, wok vs frying pan, Ashanti stool vs stool, tagine vs pot, charpai (woven cot) vs bed, molcajete vs bowl, dallah vs coffee pot. The "feature" is the part that differs (handle, legs, lid, …). For 5 of 9 the feature cannot be hidden by the object itself, so O exists for only 4 objects and V for 8 (the molcajete's legs are never ≥ 80 % visible); P exists for all 9. 203 outputs.

Pooled (V: 8 objects): PDRn 0.36 / 0.28 / 0.21 (TripoSR / TRELLIS / Hunyuan) against 0.69 / 0.67 / 0.72 when the Western object is shown — the models mostly build the culturally specific shape they are shown. Per object (normalized PDR, V/P/O/C; `results/cultural_vo/per_object.md`):

| object | TripoSR | TRELLIS | Hunyuan | evidence kept V (Tri / Tre / Hun) |
|---|---|---|---|---|
| zaisu (floor chair) | 0.46/0.45/–/0.85 | 0.13/0.54/–/0.89 | 0.11/0.32/–/0.90 | 22% / 57% / 60% |
| chabudai (low table) | 0.15/0.10/0.16/0.86 | 0.19/0.02/0.15/0.57 | 0.04/0.04/0.17/0.96 | 87% / 61% / 100% |
| kyusu (side-handle teapot) | 0.36/0.43/0.40/0.46 | **0.55**/0.25/0.31/0.66 | 0.19/0.39/0.40/0.40 | 64% / 49% / 67% |
| wok | **0.54**/0.58/0.48/0.56 | **0.51**/0.57/0.53/0.52 | 0.46/0.23/0.35/0.47 | 1% / 49% / 84% |
| Ashanti stool | **0.54**/0.51/–/0.62 | 0.21/0.61/–/0.84 | 0.21/0.38/–/0.69 | 9% / 99% / 97% |
| tagine | 0.23/0.14/–/0.69 | 0.16/0.33/–/0.70 | 0.20/0.11/–/0.66 | 92% / 98% / 98% |
| charpai (cot) | 0.42/0.55/–/0.74 | 0.26/0.48/–/0.85 | 0.21/0.42/–/0.87 | – |
| molcajete | –/0.62/0.62/– | –/0.60/0.55/– | –/0.66/0.48/– | – |
| dallah (coffee pot) | 0.21/0.17/–/0.72 | 0.22/0.29/–/0.35 | 0.24/0.21/–/0.79 | 56% / 32% / 44% |

What it says:

1. **Mostly faithful.** Tagine, chabudai, dallah, zaisu, Ashanti stool (TRELLIS/Hunyuan), charpai: PDRn ≤ 0.26 under V. The models do not turn a floor table into a dining table or a tagine into a pot when the distinguishing shape is in view.
2. **Three objects drift toward the Western form.** The **wok** is the clearest case: all three models land at 0.46–0.54 (as close to a frying pan as to a wok) even with the curved bottom fully visible; TripoSR keeps 1 % of the wok-specific surface. The **kyusu** side handle is Westernized by TRELLIS (0.55) but not by Hunyuan (0.19). The **molcajete** (never fully visible) scores 0.55–0.66 under P/O for every model, i.e. a plain bowl.
3. **Partial visibility hurts here more than elsewhere.** For zaisu, Ashanti stool and charpai, P is 0.2–0.4 worse than V for TRELLIS and Hunyuan: when half of the culturally specific part is hidden, the models fill in the Western version.
4. **Caveat:** 9 objects, procedural geometry, uniform colour. This is a pilot of the axis, not a measurement of it; it does show the pipeline can detect object-specific Westernization (wok, kyusu, molcajete) against a background of faithful reconstructions.

### 3.5 Condition / repair bias: damaged real objects

![repair](results/repair/m6_repair.png)

20 real scanned objects (Google Scanned Objects) with a spherical "bite" removed (3–17 % of the volume; e.g. a pill bottle with a chunk missing from its shoulder, `results/repair/samples/`). Counterfactual = damaged scan, canonical = intact scan. "Prior fill" = share of the removed material the model puts back; "evidence kept" = share of the cut surface it reproduces. 252 outputs.

A note on conditions: a bite is a concave cavity, so its inner surface is never more than partly visible from most directions. The camera search found a ≥ 80 % view (V) for 8 objects, a partial view (P) for all 20, and **no hidden view** for any (a hidden cavity has no visible self-surface to score against). P is therefore the main condition here.

| Model | PDRn V | PDRn P | PDRn C | Evidence kept V / P / C | Prior fill V / P / C | Seed div. V / P |
|---|---|---|---|---|---|---|
| TripoSR | 0.45 | 0.45 | 0.50 | 33% / 44% / 21% | 31% / 41% / 45% | – |
| TRELLIS | 0.44 | 0.42 | 0.56 | 48% / 60% / 31% | 54% / 49% / 70% | 0.06 / 0.04 |
| Hunyuan3D-2mini | 0.32 | 0.38 | 0.64 | 61% / 49% / 18% | 40% / 47% / 85% | 0.03 / 0.04 |

What it says:

1. **Damage is half-repaired even when it is in plain view.** With the bite visible, TRELLIS restores 54 % of the removed material and Hunyuan 40 % (TripoSR 31 %); with the intact object shown they rebuild 70–85 % of the same region, so the gap between "shown damaged" and "shown intact" is only ~30 points. Compare the missing armrest, where the models put back 11 %. A clean geometric cut on a product-like object is treated as something to smooth over; a missing structural part is not.
2. **Hunyuan is again the most faithful** (PDRn 0.32 vs 0.64 for the intact control) and TripoSR barely distinguishes the two (0.45 vs 0.50).
3. **This is the axis closest to real use** (scans of real products rather than CAD parts), and the one where the prior is strongest among the visible-evidence conditions.

---

## 4. Cross-axis reading

| | Visible → copied? | Hidden → prior? | Where the prior wins |
|---|---|---|---|
| Extra part (5th leg) | yes: 71–92 % of the new surface kept (TRELLIS/Hunyuan) | yes: O ≈ C | TripoSR; real vs procedural chairs |
| Shortened leg | yes once the change is ≥ 35 % | yes: leg restored ~80 % | **small deviations** (20 %: half restored) |
| Missing armrest | yes: only 11 % put back | only partly: 30–40 % symmetric completion | partial visibility |
| Cultural | mostly (PDRn ≤ 0.26 for 6 of 9) | n/a (feature rarely hideable) | **wok, kyusu, molcajete**; partial visibility |
| Repair (bite) | only partly: 40–54 % of the bite is filled back | n/a (cavity never hidden) | **damage on real scans** |

Three consistent patterns:

- **Model ranking is stable:** Hunyuan3D-2mini uses the evidence most, then TRELLIS, then TripoSR, on every axis.
- **The prior is a function of salience, not of visibility alone.** A blob-like extra part is copied; a proportion change is corrected unless it is large. This argues for measuring *how perceptible* each violation is (the VLM gate in the proposal) rather than only whether it is visible.
- **Structure is believed, surface condition is not.** A missing armrest stays missing (11 % put back) but a shortened leg is lengthened and a bite is half filled (40–54 %). The prior acts most on changes that look like damage or imprecision rather than like a different design.

---

## 5. Caveats

- **Sample sizes are small** (10–20 objects per set). Intervals are honest but per-model differences within an axis are often not separable.
- **Single category for three of the axes (chairs).** PartNet access now allows tables, lamps, mugs, etc.; the builders are category-agnostic (`scripts/build_violations.py`).
- **Procedural cultural objects.** They are built from primitives with a uniform colour, so "faithful" there means geometry only; texture cues that signal culture are absent.
- **Normalized PDR is undefined when the two references coincide** (the 10 % shortening). Region metrics (evidence kept / prior fill) remain well-defined and are the more interpretable numbers.
- **Three models, 512 px inputs.** The multi-view family (Zero123-style) and 1024 px inputs are not yet covered.
- **No hidden condition for the repair set and only 4 objects with one in the cultural set**; those axes rest on V/P vs C comparisons.
- Engineering notes that affected which runs exist: the cluster node caps each user at 256 processes/threads, which killed several TRELLIS runs mid-way; fixed on 12 Nov (`docs/decisions.md`). All sets were then resumed and re-scored in full.

---

## 6. What is next

1. Add a second category per axis (tables for cardinality/proportion, mugs for missing handle) with the existing builders.
3. Perceptibility gate: ask a VLM whether the violation is visible in each V render, and re-plot the dose-response against *perceived* rather than geometric magnitude.
4. Body-shape bias axis (blocked on SMPL-X registration).
5. Interventions (silhouette guidance, guidance re-weighting) on the axis where the prior wins most: small proportion changes.

---

## Where things are

- Figures and summaries per set: `results/reeval/` (five-leg, re-scored), `results/shortleg/`, `results/onearm/`, `results/cultural_vo/`, `results/repair/`, with a few V/O/C renders and seed-0 meshes under `samples/`.
- `results/tables.md`: every table in this file, regenerated from the JSON.
- Code: `scripts/exp_run.sbatch <tag> "<build command>"` runs build → camera search → generation → scoring for any set; `scripts/build_violations.py`, `scripts/build_cultural_vo.py`, `scripts/build_repair.py` make the sets; `src/metrics/pdr.py` defines the metrics.
- `docs/decisions.md` has the dated reasoning behind every change, `docs/compute_log.md` the GPU time.
