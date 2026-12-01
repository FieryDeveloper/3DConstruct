# Evaluation frameworks and experimental designs for prior/bias mitigation in generative models (for CounterShape mitigations)

Verification note: every arXiv ID below was checked on 2026-11-25 by fetching its arxiv.org/abs page and matching the title. Claims marked "(abstract)" come from the fetched abstract. Claims marked "[from paper body, not re-checked]" come from my knowledge of the paper's body text, which I did not fetch in this session. Treat them as likely but unverified.

## Q1. Faithfulness vs quality trade-off; guarding against over-correction (C condition)

### Takeaway
Strong papers report the target metric next to (a) a general quality/fidelity metric on in-distribution data and (b) a "specificity" metric on inputs the method should leave alone. They also sweep the method's strength (guidance scale, LoRA weight) and show a Pareto curve instead of one tuned point. For CounterShape that means three axes per mitigation: violation recall / PDR on M_cf, Chamfer/F-score on GSO val50 (the existing M1/M2 numbers), and a false-positive rate on the canonical control C (no extra legs added, no armrest removed).

### Cited Findings
- Classifier-free guidance is framed explicitly as a trade-off between sample fidelity and diversity, controlled by one scale parameter — [Ho & Salimans, Classifier-Free Diffusion Guidance](https://arxiv.org/abs/2207.12598). GLIDE describes guidance as a way "to trade off diversity for fidelity" (abstract) — [GLIDE](https://arxiv.org/abs/2112.10741).
- Imagen reports Pareto curves of FID vs CLIP score across guidance weights rather than a single setting [from paper body, not re-checked] — [Imagen](https://arxiv.org/abs/2205.11487).
- Guidance is "clearly harmful toward the beginning of the chain (high noise levels), largely unnecessary toward the end, and only beneficial in the middle". Restricting it to an interval improved ImageNet-512 FID from 1.81 to 1.40, and the authors recommend exposing the guidance interval as a hyperparameter (abstract) — [Kynkäänniemi et al. 2024](https://arxiv.org/abs/2404.07724). This is directly relevant to "CFG schedule" mitigations: report the interval as a swept hyperparameter.
- Autoguidance names three axes of interest, quality, variation and condition alignment, and notes that CFG improves alignment and quality "at the cost of reduced variation", with these effects "inherently entangled" (abstract) — [Karras et al., Guiding a Diffusion Model with a Bad Version of Itself](https://arxiv.org/abs/2406.02507). Pattern: report a diversity metric alongside fidelity whenever guidance changes.
- CFG++ treats off-manifold behaviour at high guidance as a failure mode to fix and evaluates across guidance scales [from paper body, not re-checked] — [CFG++](https://arxiv.org/abs/2406.08070).
- Concept-erasure work formalises the over-correction problem as **generality vs specificity**. Methods "struggle to find a balance between erasing concept synonyms (generality) and maintaining unrelated concepts (specificity)" (abstract) — [MACE](https://arxiv.org/abs/2403.06135). ESD and Ablating Concepts likewise evaluate preservation of closely related, non-target concepts (abstract of the latter: "while preserving closely related concepts") — [ESD](https://arxiv.org/abs/2303.07345), [Ablating Concepts](https://arxiv.org/abs/2303.13516), [UCE](https://arxiv.org/abs/2308.14761). For CounterShape, the "closely related" set is the canonical control C and ordinary GSO/PartNet chairs.
- DreamBooth's "class-specific prior preservation loss" exists because fine-tuning on a few examples otherwise drifts the whole class (abstract) — [DreamBooth](https://arxiv.org/abs/2208.12242). A LoRA trained on synthetic violations has the same risk (every chair gets 5 legs), so a prior-preservation term and a held-out canonical evaluation are the standard guard.
- Fairness fine-tuning frames debiasing as **distributional alignment** to a user-defined target distribution, including non-uniform targets (e.g. 75% young / 25% old) (abstract) — [Shen et al., Finetuning T2I Diffusion Models for Fairness](https://arxiv.org/abs/2311.07604). Fair Diffusion and ITI-GEN also evaluate as distribution shift toward a target proportion — [Fair Diffusion](https://arxiv.org/abs/2302.10893), [ITI-GEN](https://arxiv.org/abs/2309.05569). They report image quality metrics alongside the bias metric [from paper body, not re-checked].
- HEIM evaluates T2I models on many aspects at once (alignment, quality, aesthetics, originality, reasoning, knowledge, bias, toxicity, fairness, robustness, multilinguality, efficiency) [aspect list from paper body, not re-checked] — [HEIM](https://arxiv.org/abs/2311.04287). A pattern for a multi-axis "no free lunch" table.
- Learned preference/alignment scorers commonly used as general-quality guards in 2D: [CLIPScore](https://arxiv.org/abs/2104.08718), [ImageReward](https://arxiv.org/abs/2304.05977), [HPS v2](https://arxiv.org/abs/2306.09341). Compositional benchmarks: [T2I-CompBench(++)](https://arxiv.org/abs/2307.06350) (note: arXiv now titles this ID "T2I-CompBench++"), [GenEval](https://arxiv.org/abs/2310.11513).
- Attend-and-Excite and InitNO are mitigations for "catastrophic neglect" / misalignment that intervene in attention or initial noise and are evaluated on prompt-alignment metrics [details from paper body, not re-checked] — [Attend-and-Excite](https://arxiv.org/abs/2301.13826), [InitNO](https://arxiv.org/abs/2404.04650).
- 3D in-distribution quality anchors: GSO ([Downs et al.](https://arxiv.org/abs/2204.11918)) and Toys4K ([Stojanov et al., "Using Shape to Categorize"](https://arxiv.org/abs/2101.07296)). The three models under test are [TripoSR](https://arxiv.org/abs/2403.02151), [TRELLIS](https://arxiv.org/abs/2412.01506) and [Hunyuan3D 2.0](https://arxiv.org/abs/2501.12202).
- 3D hallucination mitigation papers report outlier/structural metrics against the input [from abstracts] — [Dehallu3D](https://arxiv.org/abs/2603.01601) (targets "structural outliers (e.g., odd holes or protrusions)"); [CUPID](https://arxiv.org/abs/2510.20776) reports faithfulness as PSNR and Chamfer gains.

### Inferences
- Report each mitigation as a curve over its strength knob (guidance scale, interval [t_lo, t_hi], LoRA scale): x = general quality (CD/F-score on GSO val50, CD 0.077 TripoSR / 0.034 TRELLIS baselines), y = violation recall@τ on V. Add a third panel for the false-positive rate on C. A point that improves V but moves C or GSO is "distorting everything".
- Define an explicit **over-correction metric**: on C (canonical object, V camera) and on normal GSO/PartNet chairs, the rate at which the output gains geometry in the region where a violation would live (e.g. Chamfer from output to M_cf's difference region below a threshold, or a 5th-leg detector). This is the CounterShape analogue of MACE "specificity" and POPE-style false-positive rate.
- Add a diversity metric when guidance changes (seed-to-seed Chamfer spread), following Autoguidance's three-axis framing.

### Gaps
- I did not verify which exact quality metrics Fair Diffusion / ITI-GEN / Shen et al. report (FID vs CLIP) because I did not fetch the paper bodies.
- I found no 3D paper that reports a specificity/over-correction metric for a prior-mitigation method. This looks like an open design choice for CounterShape.

## Q2. Held-out generalization: seen vs unseen violation families

### Takeaway
Copy the "base-to-novel" and "leave-one-domain-out" designs. Train/tune a mitigation (especially a LoRA) on some violation families and evaluate on families, categories and asset sources it never saw. Report seen, unseen and a harmonic or worst-case summary. Choose the model-selection rule before testing, because the DomainBed paper shows that the conclusion depends on it.

### Cited Findings
- CoCoOp identifies that the learned prompt "is not generalizable to wider unseen classes within the same dataset, suggesting that CoOp overfits base classes" (abstract). It introduces the base-to-novel split, reporting base, novel and their harmonic mean [harmonic mean from paper body, not re-checked] — [CoCoOp](https://arxiv.org/abs/2203.05557).
- DomainBed argues that "domain generalization algorithms without a model selection strategy should be regarded as incomplete". It implements three model-selection criteria and finds that a carefully implemented ERM is state of the art (abstract) — [Gulrajani & Lopez-Paz](https://arxiv.org/abs/2007.01434). The criteria are training-domain validation, leave-one-domain-out and test-domain oracle [from paper body, not re-checked].
- Counterfactually augmented data (CAD): humans minimally edit examples to flip the label, and the evaluation includes out-of-domain test sets to check that the gain is not in-distribution only [OOD details from paper body, not re-checked] — [Kaushik et al.](https://arxiv.org/abs/1909.12434). This is the closest analogue to LoRA on synthetic violations.
- Compositional generalization benchmarks build splits whose test set contains novel combinations of seen primitives, e.g. COGS — [COGS](https://arxiv.org/abs/2010.05465); CREPE tests systematicity (unseen compounds) and productivity (increasing complexity) — [CREPE](https://arxiv.org/abs/2212.07796).
- SugarCrepe shows that earlier hard-negative benchmarks were "hackable" (abstract title: "Fixing Hackable Benchmarks"): text-only models could solve them because the negatives were implausible [mechanism from paper body, not re-checked] — [SugarCrepe](https://arxiv.org/abs/2306.14610). Lesson: synthetic violations must not be detectable from artefacts unrelated to the violation, or a LoRA learns the artefact.
- Subpopulation-shift benchmarks find that "existing algorithms only improve subgroup robustness over certain types of shifts but not others" and that current algorithms "rely on group-annotated validation data for model selection" (abstract) — [Change is Hard](https://arxiv.org/abs/2302.12254).

### Inferences
- Proposed split for CounterShape: families = {extra-leg, missing-armrest, short-leg, cultural, repair}, plus categories (chairs vs non-chair GSO). Use leave-one-family-out for the LoRA: train on k−1 families, test on the held-out one. Report seen-family, unseen-family and unseen-category results separately. Report pilot (procedural) and PartNet separately, per the project rule.
- Tune guidance scales/intervals on a dev split of objects disjoint from the test objects, using a selection rule fixed in advance (e.g. "best V recall subject to C false-positive ≤ x and GSO CD within y% of baseline"). Report the oracle (test-tuned) number only as an upper bound, as DomainBed does.
- Hold out procedural→PartNet as an asset-source shift: train the LoRA on procedural violations and test on PartNet.

### Gaps
- I did not find a 3D generation paper with a published leave-one-violation-family-out protocol.

## Q3. Hidden-view (O) evaluation: what is the right target when evidence is absent?

### Takeaway
When the anomaly is hidden, neither M_cf nor M_canon is "correct". The literature handles such cases in three ways: (1) ambiguity-aware multi-sample metrics (quality, diversity, fidelity to the observed part); (2) treating hidden-region content as "hallucination only if contradicted"; (3) abstention/calibration, where the right answer to an unanswerable input is not a confident guess. For O, the defensible criterion is: stay consistent with the visible evidence, default to the canonical prior, and do not invent the anomaly. A mitigation that raises O-condition "evidence recall" is suspicious, because it means the model adds anomalies without evidence.

### Cited Findings
- Multimodal shape completion poses completion as one-to-many to account for "the ambiguity when reasoning the missing geometry" and evaluates "both diversity and quality" (abstract) — [Wu et al., Multimodal Shape Completion](https://arxiv.org/abs/2003.07717). Its metrics are MMD (quality vs GT), TMD (total mutual difference, diversity) and UHD (unidirectional Hausdorff from the partial input to the output, fidelity to observed evidence) [metric names from paper body, not re-checked]. PVD reuses this protocol for multimodal completion [from paper body, not re-checked] — [PVD](https://arxiv.org/abs/2104.03670).
- Viewset Diffusion, "conditioned on a single view, performs 3D reconstruction accounting for the ambiguity of the task and allowing to sample multiple solutions compatible with the input" (abstract) — [Viewset Diffusion](https://arxiv.org/abs/2306.07881). Ambiguity-aware papers often report best-of-N against GT [not re-checked for this paper].
- CUPID notes that pure reconstruction "fails to account for uncertainty from self-occluded or unseen regions" [from search snippet of the paper] — [CUPID](https://arxiv.org/abs/2510.20776).
- Object hallucination metrics in captioning/VLMs: CHAIR measures objects mentioned that are not in the image and finds that hallucination errors are often "driven by language priors" (abstract) — [Rohrbach et al.](https://arxiv.org/abs/1809.02156). POPE measures false "yes" rates with polling; frequently co-occurring objects are most hallucinated (abstract) — [POPE](https://arxiv.org/abs/2305.10355). POPEv2 builds counterfactual images with objects masked, and models wrongly answer "yes" for the masked objects (abstract) — [POPEv2/Obliviate](https://arxiv.org/abs/2508.04567).
- Abstention: SQuAD 2.0 adds unanswerable questions so that systems must "know what they don't know" — [Rajpurkar et al.](https://arxiv.org/abs/1806.03822). AbstentionBench covers 20 datasets (underspecified, false-premise, unknown-answer) and finds that reasoning fine-tuning degrades abstention by 24% on average (abstract) — [AbstentionBench](https://arxiv.org/abs/2506.09038). Survey — [Know Your Limits](https://arxiv.org/abs/2407.18418). R-Tuning trains refusal on knowledge-boundary questions — [R-Tuning](https://arxiv.org/abs/2311.09677).
- Calibration: ECE / reliability diagrams — [Guo et al.](https://arxiv.org/abs/1706.04599). Semantic entropy measures uncertainty over meaning-equivalent samples, a template for "uncertainty across seeds that cluster by shape" — [Kuhn et al.](https://arxiv.org/abs/2302.09664).

### Inferences
- For O, score each output against both M_canon and M_cf, and report P(output closer to M_cf | O). Target: close to the base rate implied by the visible evidence (≈0 for a hidden 5th leg). Rising O-recall after a mitigation counts as hallucination, not success. This makes Δ_EU = PDR(O) − PDR(V) the key quantity: a good mitigation should increase it (V moves toward M_cf, O stays canonical).
- Add a UHD-style "fidelity to visible evidence" term in O (one-sided distance from visible-surface points to the output) so a mitigation cannot win O by producing generic chairs that ignore the visible parts.
- Multi-seed diversity in the hidden region (TMD-like, restricted to the difference region) is a calibration proxy: in O, a probabilistic model should place some mass on plausible variants. Whether a 3D model "should" ever produce the anomaly in O is a design decision for `docs/decisions.md`.

### Gaps
- I did not find a published 3D metric that scores calibration of hidden-region geometry against a ground-truth distribution. Human or VLM judges of plausibility would be needed for that.

## Q4. Statistical practice

### Takeaway
Use objects as the unit of analysis, report bootstrap (stratified where useful) CIs, report power, fix hyperparameter selection before touching the test set, and correct for the many method × view × family comparisons. Mixed-effects / variance-decomposition models are increasingly used for benchmark evaluation and fit CounterShape's object × seed × view × model structure.

### Cited Findings
- Agarwal et al. show that point estimates from few runs mislead, and recommend interval estimates (stratified bootstrap CIs), performance profiles and the interquartile mean as a robust aggregate, released as `rliable` (abstract) — [Statistical Precipice](https://arxiv.org/abs/2108.13264).
- Bouthillier et al. model variance from data sampling, initialization and hyperparameter choice. Each impacts results "markedly", and randomizing more sources of variation approximates the ideal estimator with a 51× compute reduction (abstract) — [Accounting for Variance in ML Benchmarks](https://arxiv.org/abs/2103.03098).
- Card et al.: underpowered comparisons are common. For example, MT test sets of 2000 sentences have about 75% power to detect 1 BLEU. They release power-analysis notebooks (abstract) — [With Little Power Comes Great Responsibility](https://arxiv.org/abs/2010.06595).
- Bayesian variance decomposition with random effects for benchmark, task, model and scaffold. Underlying-model ranking reliability (0.148 to 0.841) is much lower than fixed-system reliability (0.935 to 0.994) (abstract) — [Agent Evaluation Reliability](https://arxiv.org/abs/2610.00651). Generalizability theory / factor analysis on leaderboards — [AI Cartography](https://arxiv.org/abs/2605.25272). NIST AI 800-3 (Feb 2026, not arXiv) uses generalized linear mixed models to separate accuracy on a fixed benchmark from "generalized accuracy" on similar items [from search snippet, not fetched] — [NIST AI 800-3](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.800-3.pdf).
- Model selection must be part of the method (DomainBed, above) — [Gulrajani & Lopez-Paz](https://arxiv.org/abs/2007.01434).
- Pre-registration in ML was piloted at NeurIPS 2020 and 2021 workshops (PMLR vols 148 and 181): papers were reviewed on protocol before results existed — [NeurIPS 2020 workshop](https://neurips.cc/virtual/2020/workshop/16158), [NeurIPS 2021 workshop](https://neurips.cc/virtual/2021/workshop/21885), [PMLR v181](https://proceedings.mlr.press/v181). (Not arXiv.)

### Inferences
- Concrete protocol: (1) freeze a dev object set (e.g. 30%) for all tuning; (2) write the selection rule and the primary endpoints (V recall@0.02, C false-positive rate, GSO CD) into `docs/decisions.md` before the test run; (3) on test, report paired differences (mitigation − baseline, same object and seed) with object-level bootstrap CIs; (4) fit a mixed model `metric ~ method * view + (1|object) + (1|object:seed)`, with family as a fixed effect or random slope, as a robustness check; (5) apply Holm or Benjamini-Hochberg across the method × view × family grid (standard procedures, not arXiv papers); (6) report a power estimate from the existing pilot variance, given n≈12 to 20 objects per cell.
- Paired designs (same object, seed and camera with and without the mitigation) cut variance most cheaply. This fits Bouthillier's advice to randomize seeds while pairing.

### Gaps
- I did not find a canonical arXiv paper specifically on mixed-effects models for generative-model evaluation. The cited ones are LLM/agent leaderboards.

## Q5. Existing bias benchmarks and protocols to borrow

### Takeaway
The closest analogues are counter-commonsense benchmarks with paired prompts or images (Commonsense-T2I, VLMBias, CDH-Bench, WHOOPS!, Winoground) and worst-group evaluation from spurious-correlation work (WILDS, Group DRO). Their common design: paired minimal contrasts, scoring that needs both members right, and reporting the worst group/family, not only the average.

### Cited Findings
- VLMBias: VLMs score an average of 17.05% on counting in counterfactual images across 7 domains (e.g. a 4th stripe added to a 3-stripe Adidas-like logo). Removing backgrounds improves accuracy by 21.09 pp, and accuracy first rises with thinking tokens to about 40%, then falls (abstract) — [Vision Language Models are Biased](https://arxiv.org/abs/2505.23941). Related: [VLMs are Blind](https://arxiv.org/abs/2407.06581).
- CDH-Bench separates counting, relational and attribute anomalies and reports CF-Acc, CS-Acc, Counterfactual Accuracy Drop, Commonsense Collapse Rate and Relative Prior Dependency (abstract) — [CDH-Bench](https://arxiv.org/abs/2603.27982). Its metric set maps well onto CounterShape: CF-Acc ≈ V recall, CS-Acc ≈ C correctness, collapse rate ≈ fraction of outputs snapping to M_canon.
- Commonsense-T2I uses paired adversarial prompts that differ minimally ("lightbulb without/with electricity") with expected outputs. DALL-E 3 scores 48.92% and SDXL 24.92%, and GPT-enriched prompts do not fix it (abstract) — [Commonsense-T2I](https://arxiv.org/abs/2406.07546).
- WHOOPS!: commonsense-defying synthetic images, with tasks including explaining why an image is unusual (abstract) — [WHOOPS!](https://arxiv.org/abs/2303.07274).
- Winoground pairs two images and two captions with the same words in different orders. Its group score requires all matches to be correct [scoring from paper body, not re-checked] — [Winoground](https://arxiv.org/abs/2204.03162). COCO-Counterfactuals builds minimally edited image-text pairs automatically — [COCO-Counterfactuals](https://arxiv.org/abs/2309.14356).
- T2I social-bias protocols: [DALL-Eval](https://arxiv.org/abs/2202.04053), [Stable Bias](https://arxiv.org/abs/2303.11408), plus the distributional-alignment metrics of [Shen et al.](https://arxiv.org/abs/2311.07604) and [ITI-GEN](https://arxiv.org/abs/2309.05569).
- Worst-group evaluation: Group DRO shows that models with high average accuracy "consistently fail on atypical groups", and reports 10 to 40 pp worst-group gains with stronger regularization (abstract) — [Sagawa et al.](https://arxiv.org/abs/1911.08731). WILDS is a benchmark of in-the-wild distribution shifts — [WILDS](https://arxiv.org/abs/2012.07421). JTT improves worst-group accuracy without training group labels (abstract) — [JTT](https://arxiv.org/abs/2107.09044).
- Monocular-depth "3D Mirage": priors hallucinate 3D structure from illusory inputs. It proposes deviation and contextual-instability scores and mitigates with a parameter-efficient self-distillation (abstract) — [3D Mirage](https://arxiv.org/abs/2512.15423).

### Inferences
- Adopt a **paired score**: an object pair (M_cf at V, M_canon at C) counts as correct only if the output is closer to M_cf in V and closer to M_canon in C (Winoground-style group score). This automatically penalises over-correction.
- Report worst-family results (min over extra-leg / armrest / short-leg / cultural / repair) next to the mean, like WILDS/Group DRO worst-group accuracy.
- VLMBias's background-removal ablation suggests a cheap CounterShape diagnostic: does masking context in the input image change PDR?

### Gaps
- I found no image-to-3D counterfactual-object benchmark matching CounterShape's design. The nearest are 2D (VLMBias, CDH-Bench) or depth (3D Mirage).

## Q6. Mechanistic and diagnostic evaluations linking diagnosis to intervention

### Takeaway
The standard pattern is: localise (causal mediation or tracing, attention maps, timestep sweeps), then intervene exactly where the diagnosis points, then show that the intervention fixes the target with small collateral effects. For diffusion and flow models, "when does structure commit" is usually measured by intervening at different timesteps. The Kynkäänniemi guidance-interval result is the clearest example of a timestep diagnosis turning into a fix.

### Cited Findings
- ROME: causal tracing localises factual recall to mid-layer MLPs, then a rank-one edit at that site, evaluated on efficacy, generalization (paraphrases) and specificity (neighbouring facts unchanged) [evaluation axes from paper body, not re-checked] — [Meng et al.](https://arxiv.org/abs/2202.05262).
- Basu et al. adapt causal mediation analysis to T2I. Knowledge in the UNet is distributed across components, but the CLIP text encoder has a single causal state (the first self-attention layer at the last subject token). This diagnosis motivates Diff-QuickFix, a closed-form editor about 1000× faster than fine-tuning (abstract) — [Localizing and Editing Knowledge in T2I Models](https://arxiv.org/abs/2310.13730).
- Cross-attention attribution: DAAM produces word-level heat maps from cross-attention — [DAAM](https://arxiv.org/abs/2210.04885). Prompt-to-Prompt shows that cross-attention controls layout and edits by manipulating it — [Prompt-to-Prompt](https://arxiv.org/abs/2208.01626). Diffusion Lens reads out intermediate text-encoder layers — [Diffusion Lens](https://arxiv.org/abs/2403.05846). Self-guidance steers with internal representations of shape and location — [Diffusion Self-Guidance](https://arxiv.org/abs/2306.00986).
- Timestep structure: P2 weighting argues that coarse content is learned at high-noise steps and detail at low-noise steps [from paper body, not re-checked] — [Perception Prioritized Training](https://arxiv.org/abs/2204.00227). eDiff-I uses different expert denoisers for different noise ranges because the text dependence changes over sampling [from paper body, not re-checked] — [eDiff-I](https://arxiv.org/abs/2211.01324). Guidance helps only in the middle interval (abstract) — [Kynkäänniemi et al.](https://arxiv.org/abs/2404.07724).
- Visual contrastive decoding contrasts outputs from original vs distorted visual inputs to reduce "over-reliance on statistical bias and unimodal priors" (abstract) — [VCD](https://arxiv.org/abs/2311.16922). This is the 2D-VLM analogue of render-based or evidence-contrast guidance (conditional vs anomaly-masked image).
- POPEv2/Obliviate probes internal components, locates the training bias in the LM head, and then fine-tunes only that component (abstract) — [Analyzing and Mitigating Object Hallucination](https://arxiv.org/abs/2508.04567). This is a clean diagnosis-to-intervention template.
- Perp-Neg is a 3D-relevant negative-prompt guidance method for the Janus (multi-face) prior problem [mechanism from paper body, not re-checked] — [Perp-Neg](https://arxiv.org/abs/2304.04968).

### Inferences
- CounterShape timestep diagnostic: for TRELLIS (sparse-structure stage, then latent stage) and Hunyuan3D, swap the conditioning image from the V render to the C render (or to an anomaly-masked render) starting at step k, and plot PDR / violation recall vs k. The step where the output stops responding is the "commit point". Then restrict the CFG/evidence guidance to the window before it, following Kynkäänniemi, and report whether the fix lands in that window.
- Attention attribution: measure the attention mass from 3D latent tokens in the difference region to image patches covering the anomaly, in V vs C. Low mass predicts low recall. An intervention that increases this mass (Attend-and-Excite style) should then raise recall. Report the correlation between diagnosis and effect across objects, not only the average.
- Use ROME's three-way evaluation (efficacy / generalization / specificity) as the template for any localized edit or LoRA.

### Gaps
- I found no published causal-tracing or timestep-commitment analysis for TRELLIS, TripoSR or Hunyuan3D specifically.
- My guesses at arXiv IDs for several other papers I considered (e.g. pre-registration papers) did not resolve to the intended papers, so I left those papers out.
