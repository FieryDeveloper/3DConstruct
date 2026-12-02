# CounterShape — Results (updated 2 Dec 2026)

**In one sentence:** across five kinds of "atypical" object, the three image-to-3D models we test (TripoSR, TRELLIS, Hunyuan3D-2mini) mostly build what the picture shows when the unusual part is clearly visible and fall back on the typical object when it is hidden — but the prior wins for *small* deviations (a leg shortened by 20 % is half restored), for *damage* on real scans (40–54 % of a visible bite is filled back in), and for a few culturally specific objects (wok, kyusu, molcajete), while a visibly *missing* part is believed (11 % of a removed armrest is put back).

This file is written for someone who has not read the code. The numbers behind every table are in `results/*/m6_summary_*.json`; `python scripts/results_tables.py <json>` regenerates the tables.

> **Update 29 Nov: calibrated region score (v2), proposed as the headline.** Full table with CIs: [`results/region2/headline.md`](results/region2/headline.md). It scores only the edited part, on a per-object scale where a perfect copy of the edited object = 1 and of the typical object = 0. Checks: perfect copies and posed / noisy copies score ~1 and ~0 on every set; junk outputs (sphere, box, other object) score low on added parts but high on removed parts, so removal scores are reported only for outputs aligned to within 3 % of object size (`results/region2/probe_table.md`); a 2D silhouette score agrees with it (r = 0.95, `results/region2/metricB_vs_v2.md`).
> - **Visible edits are mostly built:** Hunyuan3D-2mini 0.65 to 1.00 on added or changed parts (20 of 25 reportable sets above 0.8), TRELLIS and TripoSR lower. Hidden added parts: 0.00 to 0.24.
> - **Visibly removed parts are left out** (0.91 to 1.00, all models).
> - **The prior wins in plain view for:** small shortenings (TRELLIS restores about half of a 10 to 20 % shortening; Hunyuan 0.41 to 0.55 at 10 %), a second faucet spout (TripoSR 0.23, TRELLIS 0.34), a thick leg (TripoSR / TRELLIS 0.43 to 0.47).
> - **Earlier numbers that do not hold under v2:** visibly missing table leg "38 % repaired" (v2: 0 to 7 %), table leg shortened "52 % restored" (6 to 20 %), missing lens "29 % rebuilt" (5 to 9 %). See the last table of `results/region2/headline.md`. Sections 3.x below still use whole-object PDR.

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
| Two input views (3.10) | `<set>_mv` (TRELLIS) | 25 sets, 2,283 two-view meshes | the model is given two renders: V + P (both show the edit) or V + O (edit view plus the far side) | side with the far side |
| Dose-response on four more axes (3.11) | `chair_fatleg_m*`, `chair_tallback_m*`, `chair_backtilt_m*`, `bottle_neckoff_m*` | the same objects at 2 to 3 weaker magnitudes (nine sets, 172 objects) | leg 1.3 to 2.6× thicker, back 1.15 to 1.6× taller, back tilted 10 to 30°, neck 0.2 to 0.8 widths off-centre | correct the small change |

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

### 3.6 Replication: a second batch of every PartNet / GSO set

Each of the four sets above was rebuilt on **disjoint objects** (new random draws, previous ids excluded) and run through the same pipeline. Numbers below are the new batch only; the first-batch numbers are in 3.1–3.5.

| Set (batch B) | Objects | Hunyuan V → C | TRELLIS V → C | TripoSR V → C | Key region number (Hunyuan) | Batch A said |
|---|---|---|---|---|---|---|
| Five legs (`fiveleg_b`) | 30 chairs | 0.31 → 0.76 | 0.34 → 0.71 | 0.44 → 0.67 | 88 % of the 5th leg kept at V, 9 % at O | 0.27 → 0.78; 92 % kept |
| Shortened leg (`shortleg_b`) | 40 chairs (10 × 4 magnitudes) | 0.35 → 0.82 at 50 % | 0.37 → 0.79 | 0.29 → 0.48 | leg restored at V: 86 % (10 %), 58 % (20 %), 35 % (35 %), 21 % (50 %) | at 20 % about half restored |
| Missing armrest (`onearm_b`) | 15 armchairs | 0.24 → 0.74 | 0.28 → 0.69 | 0.31 → 0.42 | arm put back: 7 % at V, 53 % at O, 84 % at C | 11 % / 40 % / 79 % |
| Bite on real scans (`repair_b`) | 22 GSO objects | 0.41 → 0.62 | 0.50 → 0.55 | 0.50 → 0.57 | 45 % of the visible bite filled back (TRELLIS 54 %, TripoSR 43 %) | 40–54 % |

Every first-batch conclusion replicates on fresh objects: extra parts are copied when visible, the restored fraction of a shortened leg falls monotonically with the shortening, a visibly missing arm stays missing, and damage is half repaired even in plain view. Model ranking is unchanged. Full tables: `results/tables.md`; figures under `results/<tag>_b/`.

### 3.7 Five more chair families (20 PartNet chairs each)

![three legs](results/chair_3leg/m6_chair_3leg.png)

Built with the generic builder (`scripts/build_family.py`); each family picks the affected part at random per chair.

| Family | Operation | Hunyuan V → C | TRELLIS V → C | TripoSR V → C | Evidence kept V / O (Hunyuan) | Hidden-view behaviour |
|---|---|---|---|---|---|---|
| **Three legs** (`chair_3leg`) | delete one leg | 0.20 → 0.71 | 0.22 → 0.69 | 0.28 → 0.47 | leg put back: 3 % at V, 80 % at O | O ≈ C: missing leg restored 60–80 % |
| **Thick leg** (`chair_fatleg`) | one leg 2.6× wider | 0.33 → 0.71 | 0.45 → 0.68 | 0.46 → 0.59 | 85 % / 21 % | O ≈ C; TRELLIS slims the visible leg (49 % kept) |
| **Round legs** (`chair_cylleg`) | square leg → cylinder of same box | 0.42 → 0.69 | 0.45 → 0.61 | 0.49 → 0.52 | 83 % / 40 % | Δ_EU small (+0.06 to +0.17); near the metric's noise floor |
| **Tilted back** (`chair_backtilt`) | back rotated ±30° about its base | 0.22 → 0.80 | 0.28 → 0.78 | 0.44 → 0.69 | 87 % / – | O exists for 3 / 20 only (a tilt is visible from almost anywhere) |
| **Tall back** (`chair_tallback`) | back 1.6× taller | 0.17 → 0.87 | 0.15 → 0.81 | 0.25 → 0.61 | 90 % / – | no O camera possible |

What it says:

1. **Visible absence is believed the most.** A three-legged chair is reconstructed with three legs (3 % of the leg put back) exactly as the one-armed chair was. But hide the gap and the leg is restored 60–80 % of the time — more reliably than the hidden armrest was (30–53 %). The four-leg prior is stronger than the two-arm prior.
2. **Large pose and proportion changes are copied.** A 30° tilted or 1.6× tall back gives the lowest PDRn so far (0.15–0.22 for TRELLIS / Hunyuan, 90 % of the new surface kept). These violations are global, high-contrast silhouette changes; nothing is left for the prior to fill.
3. **Local proportion changes are half-corrected.** One 2.6× thick leg: Hunyuan keeps 85 % of it but TRELLIS only 49 % and TripoSR 37 % — the same pattern as the shortened leg, now in the other direction (the prior slims as well as lengthens).
4. **Cross-section is below what the metric resolves.** Replacing a square leg by a cylinder changes little surface; PDRn sits at 0.42–0.49 for every model and every view, and Δ_EU is indistinguishable from zero for two of three models. This family is kept as a negative control rather than as evidence.
5. TripoSR follows the evidence less than the other two on all five families (V-to-C gap roughly half of Hunyuan's), as on every earlier axis.

Metric note for these families: *prior fill* is only meaningful when the canonical object has surface the counterfactual lacks (deletions, shortenings). For enlargements and rotations about a hinge the "canon-only" region is tiny or sits within tolerance of the new surface, so the prior-fill column in `results/tables.md` is not interpretable there; *evidence kept* and PDRn are the numbers to read.

### 3.8 Second and third categories: tables and mugs

![five-legged tables](results/table_5leg/m6_table_5leg.png)

PartNet tables (plain four-leg, one top) and mugs (one body, one handle), built with the same generic builder. Numbers are normalized PDR (0 = copies the image, 1 = copies the typical object).

| Set | Objects | Hunyuan V → O → C | TRELLIS V → O → C | TripoSR V → O → C | Key region number (Hunyuan) |
|---|---|---|---|---|---|
| **Five legs** (`table_5leg`) | 20 | 0.35 → 0.84 → 0.84 | 0.41 → 0.78 → 0.81 | 0.56 → 0.69 → 0.67 | 5th leg kept: 89 % visible, 3 % hidden |
| **Three legs** (`table_3leg`) | 20 | 0.14 → 0.67 → 0.78 | 0.24 → 0.56 → 0.61 | 0.27 → 0.36 → 0.42 | leg put back: 38 % visible, 80 % hidden |
| **Short leg, 65 %** (`table_shortleg`) | 12 | 0.24 → 0.71 → 0.78 | 0.23 → 0.52 → 0.59 | 0.32 → 0.30 → 0.37 | leg restored: 52 % visible, 86 % hidden |
| **No handle** (`mug_nohandle`) | 20 | 0.12 → 0.12 → 0.84 | 0.24 → 0.29 → 0.81 | 0.52 → 0.52 → 0.53 | handle added: 14 % visible, 15 % hidden |
| **Two handles** (`mug_2handle`) | 20 | 0.70 → 0.74 → 0.72 (P: 0.14) | 0.47 → 0.47 → 0.54 (P: 0.22) | 0.67 → 0.69 → 0.68 | 2nd handle kept: 39 % at V, **91 % at P** |

What it says:

1. **The chair findings transfer to tables, and are stronger there.** The five-legged table is the cleanest cardinality result in the dataset: with the extra leg hidden the output is indistinguishable from the canonical table (O = C = 0.84) and the fifth leg is kept 89 % of the time when visible. Hunyuan's evidence-use gap on the three-legged table (+0.57) is the largest of any set.
2. **A visibly missing table leg is partly repaired, a visibly missing chair leg is not.** 38 % of a removed table leg is put back under V (chair: 3 %). A three-legged chair is a recognisable design; a table with one corner leg missing reads as broken, and "broken" is what the prior corrects (cf. the repair axis, 3.5).
3. **No prior, no effect: the handle-less mug.** Deleting the handle leaves a cup, which is itself a common object. All three models reproduce it regardless of view (Hunyuan PDRn 0.12 under V, P and O alike) and add a handle back only 14–15 % of the time. The prior only acts when the counterfactual leaves the category.
4. **The two-handled mug exposes a camera-selection limit.** The "visible" camera maximises visibility of the *added* handle, which for a handle placed 180° opposite puts the original handle behind the body: the image shows a one-handled mug and the models build one (PDRn 0.70). The *partial* camera, which sees both handles obliquely, is the informative view here: PDRn 0.14 with 91 % of the second handle kept (Hunyuan), 0.22 / 72 % (TRELLIS). Read P, not V, for this set. The camera search should maximise visibility of the whole violated relation (both handles), not of the added part alone; noted under 6.
5. TripoSR is near the noise floor on every table and mug set (V ≈ O ≈ C), as it was for the subtler chair families.

Build notes: `table_shortleg` has 12 objects, not 20, because the pool of plain four-leg tables with complete part meshes was exhausted after the five-leg and three-leg sets drew 40 (19 further candidates had part files missing from the extraction). 7 of 20 three-legged tables have no O camera (the gap cannot be hidden); all other table/mug objects have all four views.

---

### 3.9 Five new categories: lamps, faucets, eyeglasses, bottles, scissors (ten sets, 200 objects)

![three-lens eyeglasses](results/eyeglasses_3lens/m6_eyeglasses_3lens.png)

New PartNet categories (table lamps with one shade, faucets with one spout, lidless bottles, two-blade scissors) built with the generic builder, plus procedural eyeglasses (two lenses, bridge, temples). 20 objects per set, run on the sycamore H100 cluster on 26 Nov with the unchanged pipeline. Numbers are normalized PDR (0 = copies the image, 1 = copies the typical object). For several sets no camera can hide the anomaly (a second shade sits on top of the lamp, a third lens widens the frame), so those sets have no O column and are read as V against C.

| Set | Objects (with P / O view) | Hunyuan V → P → O → C | TRELLIS V → P → O → C | TripoSR V → P → O → C | Key region number (Hunyuan) |
|---|---|---|---|---|---|
| **Second shade** (`lamp_2shade`) | 20 (6 / 0) | 0.21 → 0.33 → – → 0.79 | 0.34 → 0.44 → – → 0.71 | 0.34 → 0.39 → – → 0.63 | 2nd shade kept: 89 % visible, 72 % partial |
| **Shade upside down** (`lamp_flipshade`) | 20 (1 / 0) | 0.17 → – → – → 0.83 | 0.24 → – → – → 0.74 | 0.36 → – → – → 0.68 | flipped shade kept 92 %; put back the right way 30 % |
| **Second spout** (`faucet_2spout`) | 20 (20 / 10) | 0.24 → 0.33 → 0.62 → 0.80 | 0.33 → 0.35 → 0.39 → 0.58 | 0.47 → 0.54 → 0.58 → 0.65 | 2nd spout kept: 78 % visible, 42 % hidden |
| **Spout pointing up** (`faucet_spoutup`) | 19 scored (17 / 3) | 0.22 → 0.22 → 0.46 → 0.83 | 0.33 → 0.37 → 0.40 → 0.65 | 0.34 → 0.32 → 0.43 → 0.65 | raised spout kept 72 % visible; normal spout rebuilt 18 % visible, 86 % canonical |
| **Three lenses** (`eyeglasses_3lens`) | 20 (1 / 0) | 0.11 → – → – → 0.87 | 0.13 → – → – → 0.86 | 0.40 → – → – → 0.49 | 3rd lens kept: 99 % (TRELLIS 93 %) |
| **One lens missing** (`eyeglasses_1lens`) | 20 (20 / 2) | 0.31 → 0.39 → 0.53 → 0.82 | 0.38 → 0.41 → 0.52 → 0.78 | 0.49 → 0.52 → 0.62 → 0.62 | missing lens put back: 29 % visible, 47 % hidden (n = 2), 93 % canonical |
| **Second neck** (`bottle_2neck`) | 20 (20 / 20) | 0.19 → 0.51 → 0.80 → 0.85 | 0.34 → 0.53 → 0.68 → 0.82 | 0.42 → 0.50 → 0.70 → 0.81 | 2nd neck kept: **93 % visible, 8 % hidden**; Δ_EU +0.62 |
| **Neck off-centre** (`bottle_neckoff`) | 19 scored (15 / 1) | 0.32 → 0.60 → – → 0.84 | 0.40 → 0.62 → – → 0.79 | 0.40 → 0.53 → – → 0.77 | off-centre neck kept 92 % visible, 46 % partial; centred neck rebuilt 51 % visible, **86 % partial** |
| **Third blade** (`scissors_3blade`) | 19 scored (20 / 1) | 0.41 → 0.44 → – → 0.61 | 0.44 → 0.44 → – → 0.57 | 0.46 → 0.48 → – → 0.56 | 3rd blade kept 85 % visible, 75 % partial |
| **One blade 1.6× longer** (`scissors_longblade`) | 20 (20 / 1) | 0.46 → 0.53 → – → 0.70 | 0.33 → 0.39 → – → 0.49 | 0.49 → 0.48 → – → 0.59 | extension kept 90 % visible; TRELLIS canonical only 0.49 |

P and O columns with fewer than 5 objects are omitted or marked; the single-object P values in the JSON (`lamp_flipshade`, `eyeglasses_3lens`) are not reported.

What it says:

1. **An added part that is in the picture is built, in every new category.** The second shade (89 %), the second spout (78 %) and the third lens (99 %) are kept when visible, and normalized PDR under V sits at 0.11–0.24 for Hunyuan. The procedural eyeglasses are the cleanest case in the whole dataset: both TRELLIS and Hunyuan copy the three-lens frame almost exactly (PDRn 0.11–0.13) and copy the two-lens frame equally exactly when shown it (0.86–0.87).
2. **Hidden, the prior returns, with the same model ordering as for chairs and tables.** Where an O view exists (10 two-spout faucets) Hunyuan moves from 0.24 to 0.62 and keeps only 42 % of the hidden spout; TRELLIS barely moves (0.33 → 0.39). Hunyuan's evidence-use gap on this set (+0.31) is of the size seen for five-legged chairs.
3. **Orientation anomalies are copied, not corrected.** A shade mounted upside down or a spout bent upward is reproduced from the image (PDRn 0.17 / 0.22, the flipped shade kept 92 %), and the "right" orientation is restored only when the part is out of view or the canonical object is shown. The category prior does not override a clearly visible pose.
4. **A missing lens is partly repaired.** 29 % of the removed lens is put back under V (Hunyuan), 47 % for the two objects where it is hidden, 93 % when the two-lens frame is shown. That is between the handle-less mug (14 %, a cup is a normal object) and the three-legged table (38 %, a broken object): glasses with one lens read as broken, and breakage is what the prior corrects (cf. 3.5, 3.8). Evidence recall is undefined for pure removals (there is no counterfactual-only surface), so prior fill is the number to read for this set.
5. **The two-necked bottle is the sharpest evidence-use result in the dataset.** Every one of the 20 bottles has a hidden camera (the second neck sits beside the first and is occluded from the far side). Visible, Hunyuan keeps 93 % of the second neck and scores 0.19; hidden, it keeps 8 % and the output equals the canonical bottle (0.80 vs 0.85). The evidence-use gap (+0.62) exceeds the previous maximum (three-legged table, +0.57), and this time TripoSR shows the same ordering clearly (0.42 → 0.70), presumably because a neck is a large, high-contrast part. The models do not invent a second neck when the image hides it, and do not remove one when it is shown.
6. **An off-centre neck is re-centred as soon as the view is oblique.** Seen side-on, the shifted neck is kept (92 %) and the output stays near the image (PDRn 0.32), yet half of the canonical neck position is already filled in. From the partial camera, which sees the shift foreshortened, all three models move most of the way to the symmetric bottle (0.53–0.62) and rebuild 86 % of the centred neck (Hunyuan). Symmetry is a strong prior here: a bottle is assumed to be a solid of revolution unless the picture rules it out. One object produced no scored output, and only one has an O camera, so the hidden column is not reported.
7. **Scissors are at the resolution limit of the benchmark.** Both scissors sets give small V → C gaps (0.41 → 0.61 for a third blade, 0.46 → 0.70 for a 1.6× blade, Hunyuan), the third blade is kept 85 % of the time when visible, and no model moves far from the image in any view. But the canonical scores are the lowest of any PartNet category (TRELLIS reaches only 0.49–0.57 even when shown the ordinary scissors), the blades are thin and nearly coplanar, and a pair of scissors fills little of a 512 px frame, so the two references are close in Chamfer terms and normalized PDR is compressed, as for the round-leg control (3.7). Prior fill is undefined for the third blade (nothing is removed) and nearly so for the lengthened one (the short blade lies inside the long one). Read these two sets as "visible anomaly copied, resolution too low to say more"; a closer camera or a region metric restricted to the blades (review item #7) is needed before they count for or against the prior.
8. **TripoSR fails on thin structures regardless of condition.** On eyeglasses its canonical score is only 0.49 and prior fill 3–6 %: it does not reproduce the wire frame in either direction, so its V/C gap says little. On lamps and faucets it behaves as before (V ≈ P, modest rise under C).

Build notes: lamp shades are open shells, so the manifold/solid gates were recorded but not required for the lamp sets; the second shade stands on the first (touching, not floating) because a floating copy failed the connectivity gate. `faucet_spoutup` rotates the spout about its contact point with the body and skips parts that already rise from their joint (goosenecks), and one of its 20 objects produced no scored output. `eyeglasses_*` are procedural (round / oval / rectangular rims, randomized bridge and temples, uniform colour), so as for the cultural objects the comparison is geometry only. `bottle_neckoff` has 19 scored objects (one produced no output). `bottle_2neck` places the copy 1.2 neck-widths to the side and seats it 0.3 of its height into the shoulder (a touching or floating copy failed the clearance / connectivity gates). Scissors: the third blade is fanned 30° about the screw and the long blade is scaled from the screw; blades overlap at the pivot in every real pair, so the same-role clearance gate is recorded but not required, and one three-blade object produced no scored output. Only one scissors object per set has an O camera (a blade cannot be hidden by the rest), so the hidden column is not reported.

### 3.10 Two input views: does extra evidence change the answer? (TRELLIS, 25 sets)

![two-view conditioning](results/mv/mv.png)

TRELLIS can condition on several images of one object. For every object of a set we add two two-view conditions to the single-view runs: **M = V + P** (two cameras that both show the edit) and **N = V + O** (the edit view plus the far side, which hides it). Same objects, same three seeds and same calibration copies as the single-view tag, so M is compared with V, and N with both V and O. M exists where an object has a P camera and N where it has an O camera; cells with fewer than five objects are left out. Hunyuan3D-2mv is not run: it expects fixed front / left / back / right views, not evidence-chosen cameras. Scores are the calibrated region score v2 (1 = built the edited part as shown, 0 = the typical part; mean over objects, seeds averaged; 95 % CIs in `results/mv/mv.md`) with normalized PDR beside it (0 = copy of the image, 1 = typical object). Run 1 to 2 Dec on sycamore, 2,283 two-view meshes, 0 scoring errors. A reader-facing summary of the whole wave, with every storage path, is `results/wave4/README.md`.

| Set | n | v2 V | v2 M (V+P) | v2 N (V+O) | v2 O | v2 C | PDRn V / M / N / O |
|---|---|---|---|---|---|---|---|
| `bottle_2neck` | 20 | 0.70 | 0.55 | 0.83 | 0.10 | 0.02 | 0.34 / 0.41 / 0.30 / 0.68 |
| `bottle_neckoff` | 19 | 0.72 | 0.66 | – | – | 0.00 | 0.40 / 0.45 / – / – |
| `chair_3leg` | 20 | 0.99 | 0.99 | 0.97 | 0.36 | 0.15 | 0.22 / 0.21 / 0.22 / 0.59 |
| `chair_backtilt` | 20 | 0.88 | 0.83 | – | – | 0.02 | 0.28 / 0.32 / – / – |
| `chair_cylleg` | 10 | 0.58 | 0.67 | 0.49 | 0.20 | 0.08 | 0.45 / 0.41 / 0.42 / 0.30 |
| `chair_fatleg` | 19 | 0.43 | 0.47 | 0.44 | 0.04 | 0.01 | 0.45 / 0.43 / 0.44 / 0.62 |
| `chair_tallback` | 20 | 0.87 | 0.76 | – | – | 0.03 | 0.15 / 0.18 / – / – |
| `eyeglasses_1lens` | 20 | 0.90 | 0.93 | – | – | 0.19 | 0.38 / 0.36 / – / – |
| `eyeglasses_3lens` | 20 | 0.88 | – | – | – | 0.01 | 0.13 / – / – / – |
| `faucet_2spout` | 20 | 0.34 | 0.37 | 0.38 | 0.22 | 0.06 | 0.33 / 0.31 / 0.31 / 0.39 |
| `faucet_spoutup` | 19 | 0.50 | 0.51 | – | – | 0.10 | 0.33 / 0.29 / – / – |
| `fiveleg_b` | 30 | 0.63 | 0.71 | 0.65 | 0.04 | 0.00 | 0.34 / 0.30 / 0.33 / 0.66 |
| `lamp_2shade` | 20 | 0.62 | 0.66 | – | – | 0.01 | 0.34 / 0.31 / – / – |
| `lamp_flipshade` | 19 | 0.73 | – | – | – | 0.03 | 0.24 / – / – / – |
| `mug_2handle` | 20 | 0.26 | **0.63** | 0.42 | 0.20 | 0.03 | 0.47 / 0.20 / 0.30 / 0.47 |
| `mug_nohandle` | 19 | 0.93 | 0.95 | 0.95 | 0.94 | 0.28 | 0.24 / 0.22 / 0.24 / 0.29 |
| `onearm` | 15 | 0.96 | 0.98 | 0.94 | 0.76 | 0.28 | 0.28 / 0.26 / 0.30 / 0.44 |
| `onearm_b` | 15 | 0.96 | 0.98 | 0.93 | 0.52 | 0.24 | 0.28 / 0.25 / 0.28 / 0.51 |
| `scissors_3blade` | 18 | 0.54 | 0.63 | – | – | 0.18 | 0.44 / 0.42 / – / – |
| `scissors_longblade` | 20 | 0.65 | 0.74 | – | – | 0.32 | 0.33 / 0.31 / – / – |
| `shortleg` | 40 | 0.64 | 0.63 | 0.65 | 0.52 | 0.23 | 0.54 / 0.51 / 0.56 / 0.64 |
| `shortleg_b` | 36 | 0.61 | 0.52 | 0.54 | 0.35 | 0.08 | 0.64 / 0.65 / 0.68 / 0.75 |
| `table_3leg` | 18 | 0.94 | 0.93 | 0.82 | 0.35 | 0.25 | 0.24 / 0.28 / 0.32 / 0.56 |
| `table_5leg` | 20 | 0.69 | 0.70 | 0.73 | 0.02 | −0.01 | 0.41 / 0.37 / 0.34 / 0.78 |
| `table_shortleg` | 12 | 0.88 | 0.85 | 0.75 | 0.48 | 0.26 | 0.23 / 0.25 / 0.28 / 0.52 |

Paired over the sets that have both cells: M − V = +0.02 (15 of 23 positive; `mug_2handle` +0.37, `bottle_2neck` −0.15), N − V = 0.00 (8 of 15 positive), N − O = +0.36 (15 of 15 positive; `bottle_2neck` +0.73, `table_5leg` +0.71, `chair_3leg` and `fiveleg_b` +0.61).

![two-view contact sheet, two-handled mugs](results/mug_2handle_mv/contact_mug_2handle_mv.png)

*Two-handled mugs: the V camera is picked for the added handle and hides the original one, so under V TRELLIS builds one handle (v2 near 0 for three of the four mugs). Under M (V + P) both handles are in view and both are built (0.77 to 0.98). Every two-view set has such a sheet in `results/<set>_mv/`; the three-legged tables (`results/table_3leg_mv/`) show three legs kept under N with one object flipping back to four, and the two-necked bottles (`results/bottle_2neck_mv/`) show the failure mode in point 4.*

What it says:

1. **A second view of the edit adds nothing on average.** M − V is +0.02 over 23 sets, within −0.1 to +0.1 on all but one, and PDRn moves by at most 0.04 on all but one. When one view shows the edit TRELLIS builds it; a confirming angle does not raise the score. The single-view V numbers in 3.x are therefore a fair measure of prior strength in plain view, not an artefact of showing too little.
2. **Given one view that shows the edit and one that hides it, the edit wins, in every set.** N − O is positive in 15 of 15 sets (+0.36 on average; three-legged chairs 0.97 against 0.36, two-necked bottles 0.83 against 0.10), and N − V is 0.00: adding the far side does not pull the output toward the prior. The far side costs something only on the tables (−0.12, −0.13) and single objects do flip (one table in four gets its fourth leg back), so the effect is per object, not a blend of the two views.
3. **So the hidden-view result is about evidence, not capacity.** O ≈ C in 3.x could have meant that one image is simply too little to work from; with two images the model integrates what it sees across views and falls back on the prior only when no view shows the edit. That is the behaviour a well-calibrated model should have, and it makes the O condition a clean measurement of the prior.
4. **Where the single view is ambiguous, the second view fixes it.** The two-handled mug is the known caveat of this benchmark (section 5: the V camera hides the original handle). With V + P both handles are built (0.26 to 0.63; PDRn 0.47 to 0.20), and the round legs and both scissors sets gain +0.09. The camera choice, not the model, limited those sets.
5. **A failure mode of multi-image conditioning.** On the two-necked bottle the second view hurts (M 0.55 against V 0.70; PDRn 0.34 to 0.41): TRELLIS reads two views of a bottle with two necks as two or three ordinary bottles and builds a cluster. The prior wins by re-segmenting the scene into familiar objects, not by editing the shape. No single-view condition shows this.

### 3.11 Dose-response on four more axes: leg thickness, back height, back tilt, neck offset

![dose-response on new axes](results/dose/dose.png)

The shortened leg (3.2) was the only magnitude sweep. Wave 4 (1 to 2 Dec) adds weaker magnitudes to four existing sets, built on the **same objects with the same edited part and the same sign** (`build_family.py --only`, checked by a dry build before any GPU job): leg thickness 1.3 / 1.6 / 2.0× beside the existing 2.6×, back height 1.15 / 1.3× beside 1.6×, back tilt 10 / 20° beside 30°, neck offset 0.2 / 0.5 neck widths beside 0.8. Each new set is a full run (cameras, 3 models × 3 seeds, both metrics, contact sheet in `results/<set>_m<NN>/`); nine sets, 172 objects, 0 scoring errors. `results/dose/dose.md` has every magnitude with CIs.

| Edit | Magnitude | n (v2) | Hunyuan v2 V / P | TRELLIS v2 V / P | TripoSR v2 V / P | v2 O (H / T / Tr) | PDRn V (H / T / Tr) |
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

n (v2) is the number of objects whose two calibration copies differ by at least 0.5 (the gate of the region score); the C column is −0.11 to 0.15 in every row and is left out.

What it says:

1. **None of the four edits is "corrected" at a small dose.** A leg 60 % thicker, a back 15 % taller, a back tilted 10° and a neck 0.2 widths off-centre are all kept at the weakest magnitude the metric resolves: Hunyuan 0.75 to 0.92, TRELLIS 0.70 to 0.86, TripoSR 0.37 to 0.66, with curves flat or gently rising. The shortened leg (3.2) remains the one edit where a weak magnitude is partly undone (v2 about 0.4 to 0.55 at 10 %). The difference is what the edit does to the object: a too-short leg makes a chair that cannot stand; the other four make plausible chairs and bottles. The prior repairs what looks broken and leaves style alone, the same rule the damage (3.5), missing-leg (3.8) and missing-lens (3.9) results follow, and the opposite of the dose-threshold hypothesis in the proposal.
2. **Where a curve does rise, it is at the oblique camera and in the weaker models.** TRELLIS on the tilted back goes 0.70 to 0.88 from 10° to 30°, TripoSR on the tall back 0.37 to 0.55, and from the P camera the tilt is lost more often when small (TRELLIS 0.33 to 0.55, Hunyuan 0.45 to 0.62). Hunyuan from the V camera is flat on every axis (0.82 to 0.94). Less exact models and less informative cameras need a bigger edit to copy it.
3. **The symmetry prior acts on the view, not the magnitude.** Side-on, the off-centre neck is kept at every offset (0.70 to 0.94); from the oblique camera it is re-centred at every offset (P 0.11 to 0.27). What the image under-determines is filled from the prior, however large the deviation.
4. **Hidden, every model returns to the typical leg at every thickness** (O 0.01 to 0.14), with the usual ordering in plain view: Hunyuan copies the thick leg (0.82 to 0.92), TRELLIS and TripoSR build one about half-way between the two references (0.42 to 0.66). Whole-object PDRn agrees (Hunyuan V 0.30 to 0.36 against O 0.47 to 0.66).
5. **At 1.3× the region score has no scale.** The two perfect copies score within 0.5 of each other for every one of the 20 chairs, because a 30 % thicker leg changes too little surface, so v2 is dropped for the whole set (the same gate thins the 1.6× and 2.0× rows to 7 and 13 objects). PDRn remains and still separates V from O for Hunyuan (0.30 against 0.47); TRELLIS (0.49 / 0.52) and TripoSR (0.46 / 0.56) hardly do, but they hardly do at 2.6× either, so that is their generally weaker evidence use, not a floor the edit crosses. Below roughly a 1.6× local change the benchmark needs a closer camera or a finer region metric.

---

## 4. Cross-axis reading

| | Visible → copied? | Hidden → prior? | Where the prior wins |
|---|---|---|---|
| Extra part (5th leg) | yes: 71–92 % of the new surface kept (TRELLIS/Hunyuan) | yes: O ≈ C | TripoSR; real vs procedural chairs |
| Shortened leg | yes once the change is ≥ 35 % | yes: leg restored ~80 % | **small deviations** (20 %: half restored) |
| Missing armrest | yes: only 11 % put back | only partly: 30–40 % symmetric completion | partial visibility |
| Cultural | mostly (PDRn ≤ 0.26 for 6 of 9) | n/a (feature rarely hideable) | **wok, kyusu, molcajete**; partial visibility |
| Repair (bite) | only partly: 40–54 % of the bite is filled back | n/a (cavity never hidden) | **damage on real scans** |
| Missing leg (3 legs) | yes: 3 % put back | yes: 60–80 % restored | hidden view only |
| Thick leg (2.6×) | Hunyuan yes (85 % kept); TRELLIS/TripoSR half | yes: O ≈ C | **local proportion** (TRELLIS, TripoSR) |
| Tilted back (30°), tall back (1.6×) | yes: 87–92 % kept, PDRn 0.15–0.28 | n/a (visible from everywhere) | TripoSR only |
| Weaker doses of thick leg, tall back, tilted back, off-centre neck (3.11) | yes at every dose: Hunyuan 75–94 % kept, TRELLIS 70–88 %, TripoSR 37–69 % | thick leg: O ≈ C at every dose; others have no hidden view | TRELLIS / TripoSR on the thick leg at every magnitude; the oblique camera for small tilts and every neck offset; v2 undefined at 1.3× |
| Two input views (3.10, TRELLIS) | a second edit view changes nothing (M − V = +0.02) except where the V camera hid part of the edit (two-handled mug +0.37) | one hiding and one showing view: the edit wins in 15 of 15 sets (N − O = +0.36) | two-necked bottle: two views become two or three bottles (M 0.55 against V 0.70) |
| Round legs | below metric resolution | – | (negative control) |
| Table: 5 legs / 3 legs / short leg | yes: 89 % kept; 38 % of a missing leg put back; 52 % of a short leg restored | yes: O ≈ C on all three | **visibly missing or short table leg** (read as damage) |
| Mug: no handle | n/a: a cup is a category of its own | no effect (O = V) | nowhere |
| Mug: two handles | yes at the partial view (91 % kept) | – | V camera hides the original handle (method limit) |

Five consistent patterns (the replication batches, the five new chair families and the table / mug sets in 3.6–3.8 do not change the first four):

- **Model ranking is stable:** Hunyuan3D-2mini uses the evidence most, then TRELLIS, then TripoSR, on every axis.
- **The prior is a function of salience, not of visibility alone.** A blob-like extra part is copied; a proportion change is corrected unless it is large. This argues for measuring *how perceptible* each violation is (the VLM gate in the proposal) rather than only whether it is visible.
- **Structure is believed, surface condition is not.** A missing armrest stays missing (11 % put back) but a shortened leg is lengthened and a bite is half filled (40–54 %). The prior acts most on changes that look like damage or imprecision rather than like a different design.
- **Global changes beat local ones.** A tilted or enlarged back (whole-silhouette change) is copied almost perfectly; one thick or short leg (local change) is half-corrected by two of three models. The prior operates at the scale of a part, not of the object.
- **The prior is a category prior.** It acts only when the counterfactual falls outside a familiar category: a handle-less mug is a cup and is reproduced as is; a three-legged chair is a design and is kept; a three-legged table looks broken and is partly repaired.

---

## 5. Caveats

- **Sample sizes per set are 15–40 objects.** Every first-wave set now has an independent second batch (3.6) that reproduces it; per-model differences within a set are still often not separable.
- **Chairs dominate, less than before.** 12 of the 30 sets (280 of 623 objects) are chairs; tables (52) and mugs (40) were added on 21 Nov, lamps (40), faucets (40), eyeglasses (40), bottles (40) and scissors (40) on 26 Nov (3.9).
- **The V camera is defined on the added part, not on the violated relation.** For a symmetric duplicate (two handles 180° apart) the best view of the new part hides the old one; `mug_2handle` must be read at P. Fix: maximise joint visibility of every part that defines the violation.
- **Procedural cultural objects.** They are built from primitives with a uniform colour, so "faithful" there means geometry only; texture cues that signal culture are absent.
- **Normalized PDR is undefined when the two references coincide** (the 10 % shortening). Region metrics (evidence kept / prior fill) remain well-defined and are the more interpretable numbers.
- **Three models, 512 px inputs.** Multi-view conditioning is covered for TRELLIS only (3.10); Hunyuan3D-2mv expects fixed front / left / back / right views and is not run. 1024 px inputs are not covered.
- **No hidden condition for the repair set and only 4 objects with one in the cultural set**; those axes rest on V/P vs C comparisons.
- Engineering notes that affected which runs exist: the cluster node caps each user at 256 processes/threads, which killed several TRELLIS runs mid-way; fixed on 12 Nov (`docs/decisions.md`). All sets were then resumed and re-scored in full.

---

## 6. What is next

1. Camera search over the violated *relation* (all parts involved), then re-run `mug_2handle`; add lamps or beds as a fourth category.
3. Perceptibility gate: ask a VLM whether the violation is visible in each V render, and re-plot the dose-response against *perceived* rather than geometric magnitude.
   (Dose-response now exists on five axes, 3.2 and 3.11; two-view conditioning on 25 sets, 3.10. Next for both: Hunyuan3D-2mv with a front / left / back / right protocol, and a region metric that resolves edits below a 1.6× local change.)
4. Body-shape bias axis (blocked on SMPL-X registration).
5. Interventions (silhouette guidance, guidance re-weighting) on the axis where the prior wins most: small proportion changes.

---

## Where things are

- Figures and summaries per set: `results/reeval/` (five-leg, re-scored), `results/shortleg/`, `results/onearm/`, `results/cultural_vo/`, `results/repair/`, the batch-B replications `results/{fiveleg,shortleg,onearm,repair}_b/`, the new families `results/chair_{3leg,fatleg,cylleg,backtilt,tallback}/`, the table / mug sets `results/{table_5leg,table_3leg,table_shortleg,mug_nohandle,mug_2handle}/`, and the new categories `results/{lamp_2shade,lamp_flipshade,faucet_2spout,faucet_spoutup,eyeglasses_3lens,eyeglasses_1lens,bottle_2neck,bottle_neckoff,scissors_3blade,scissors_longblade}/`, each with a few V/O/C renders and seed-0 meshes under `samples/`.
- Built counterfactual objects (meshes, part masks, V/P/O/C renders): `data/built/<tag>/<id>/` and `data/renders/<tag>/` on the cluster and on sycamore (`/work/users/g/u/guam/countershape`); open any `.glb`/`.obj` in VS Code with the 3D Viewer extension.
- `results/tables.md`: every table in this file, regenerated from the JSON.
- Wave 4 (1 to 2 Dec): two-view sets in `results/<set>_mv/` with the table and plot in `results/mv/` (`scripts/mv_results.py`); magnitude sets in `results/<set>_m<NN>/` with the curves in `results/dose/` (`scripts/dose_results.py`). Each set folder holds both summaries, the m6 figure and a contact sheet `contact_<tag>.png` (inputs, seed-0 outputs from the V camera and the far side, v2 and PDRn under each; `scripts/contact_sheet.py`).
- Code: `scripts/exp_run.sbatch <tag> "<build command>"` runs build → camera search → generation → scoring for any set; `scripts/build_violations.py`, `scripts/build_cultural_vo.py`, `scripts/build_repair.py`, `scripts/build_family.py` (any PartNet category / part / operation) make the sets; `src/metrics/pdr.py` defines the metrics.
- `docs/decisions.md` has the dated reasoning behind every change, `docs/compute_log.md` the GPU time.
