# How 3D-generation benchmarks and prior-bias / counting papers score outputs

Scope note: items marked **[verified]** were checked this session against the arXiv abstract or HTML page. Items marked **[prior knowledge, not re-fetched]** come from the researcher's background knowledge. They are probably correct, but check them before citing. Several 2026 papers were found only through search and abstract pages; their full texts were not read.

## Q1. 3D generation benchmarks: what they score, and whether they test structural fidelity, part counts or atypical shapes

### Takeaway
None of the surveyed 3D-generation benchmarks tests whether a model reproduces a small atypical structure from the input, or counts parts. They score holistic preference: geometry plausibility, detail, texture and prompt or image alignment. They use human pairwise votes, MLLM judges, or learned regressors trained on those votes. Hi3DEval comes closest, because it segments parts and scores each one, but it scores part *quality*, not part *count* or fidelity to the input. Image-to-3D papers (TripoSR, TRELLIS, InstantMesh, etc.) report global reconstruction metrics on GSO, OmniObject3D and Toys4K: Chamfer, F-score, PSNR/LPIPS on renders, and CLIP/FD/ULIP/Uni3D. Those metrics are not sensitive to a single missing or extra leg.

### Cited Findings
- **GPTEval3D (Wu et al., 2024).** GPT-4V compares two text-to-3D assets on user-defined criteria, and the pairwise wins are turned into per-model Elo ratings. A GPT-4V prompt generator creates the evaluation prompts. The abstract claims strong agreement with human preference across criteria. The abstract page gives no agreement numbers. Text-to-3D only. [verified] — [arXiv:2401.04092](https://arxiv.org/abs/2401.04092)
- **3DGen-Bench / 3DGen-Arena / 3DGen-Score (Zhang et al., 2025).**
  - Human-preference dataset for both text-to-3D and image-to-3D: 1,020 prompts, 5 dimensions, 22 models, 11,220 assets, 13.8k votes.
  - Votes are pairwise in an arena. Assets are shown as 360° videos of normal maps, textureless geometry and textured renders.
  - 3DGen-Score is a CLIP-based model trained to predict the pairwise human preference. 3DGen-Eval is a separate MLLM-based evaluator.
  - No part-count dimension. [verified via search summary of arXiv page] — [arXiv:2503.21745](https://arxiv.org/abs/2503.21745)
- **3D Arena (Ebert, 2025).** An open pairwise-vote platform, reporting about 123k votes against 3DGen-Bench's 13.8k. It disputes 3DGen-Bench's claim to be the first 3D arena. [verified via search snippet] — [arXiv:2506.18787](https://arxiv.org/abs/2506.18787)
- **Hi3DEval (Zhang, Zhuo et al., NeurIPS 2025 D&B).**
  - **Dimensions.** Object level: Geometry Plausibility, Geometry Details, Texture Quality, Geometry-Texture Coherency, Prompt Alignment. Part level: Geometry Plausibility and Geometry Details per part. Material level: 4 dimensions.
  - **Part segmentation.** Unsupervised, with PartField. GPT proposes the number of parts per prompt and humans check it. This number is used for segmentation and is not a scored count.
  - **Labels.** Produced by the M²AP multi-agent MLLM pipeline: GPT-4.1, Claude 3.7, Grok-3, Gemini 2.5 Pro and o3/o4-mini, given multi-view images or rotating video, with a reflection step and a physical-plausibility check. L1 distance to human scores is 0.257 for the full pipeline, against 0.568 for the best single agent.
  - **Learned scorer.** Pairwise accuracy is 0.726–0.774 on text-to-3D, against at most 0.690 for GPTEval3D, and 0.703–0.753 on image-to-3D.
  - **Coverage.** 21 image-to-3D and 9 text-to-3D models. [verified] — [arXiv:2508.05609](https://arxiv.org/abs/2508.05609), [project](https://zyh482.github.io/Hi3DEval)
- **MATE-3D / HyperScore (Zhang et al., ICCV 2025).**
  - 1,280 textured meshes from 8 prompt categories.
  - 21 human raters per mesh on 4 dimensions (semantic alignment, geometry, texture, overall), 107,520 annotations in total.
  - HyperScore is a hypernetwork-based regressor with one mapping per dimension.
  - Text-to-3D only. No counting or structure dimension. [verified via search summary] — [arXiv:2412.11170](https://arxiv.org/abs/2412.11170), [project](https://mate-3d.github.io/)
- **Eval3D (Duggal et al., CVPR 2025).**
  - Scores geometric, semantic, structural, text-3D alignment and aesthetic dimensions. It measures consistency between foundation models and tools across views, at pixel level, and gives spatial feedback on artifacts.
  - Benchmark: 160 text prompts plus 20 image-text pairs for image-to-3D, densely human-annotated, across 6 generators.
  - The codebase assumes Threestudio outputs and calls its metrics imperfect.
  - "Structural" here means multi-view consistency and Janus-style artifacts, not part counts. That reading is an inference from the summary; the full paper was not read. [verified abstract] — [arXiv:2504.18509](https://arxiv.org/abs/2504.18509), [code](https://github.com/eval3d/eval3d-codebase)
- **T3Bench (He et al., 2023).** Text-to-3D benchmark. It scores quality with multi-view ImageReward and alignment with captioning (BLIP) followed by LLM scoring of the caption. [prior knowledge, not re-fetched] — [arXiv:2310.02977](https://arxiv.org/abs/2310.02977)
- **Image-to-3D model papers** [prior knowledge, not re-fetched]. These typically report Chamfer and F-score on GSO and OmniObject3D, plus PSNR/SSIM/LPIPS on novel-view renders:
  - TripoSR — [arXiv:2403.02151](https://arxiv.org/abs/2403.02151)
  - LRM — [arXiv:2311.04400](https://arxiv.org/abs/2311.04400)
  - InstantMesh — [arXiv:2404.07191](https://arxiv.org/abs/2404.07191)
  - SF3D — [arXiv:2408.00653](https://arxiv.org/abs/2408.00653)
  - SPAR3D — [arXiv:2501.04689](https://arxiv.org/abs/2501.04689)
- **TRELLIS** evaluates on Toys4K. A third-party table reports TRELLIS (image-conditioned mesh) at CLIP 89.09, FD_DINOv2 171.44, ULIP 39.97 and Uni3D 35.61. CLIP and FD_DINOv2 are computed on renders; ULIP and Uni3D are point-cloud alignment scores. [verified via a third-party table in arXiv:2603.21295; TRELLIS's own protocol and user study not re-fetched] — [TRELLIS arXiv:2412.01506](https://arxiv.org/abs/2412.01506), [arXiv:2603.21295](https://arxiv.org/abs/2603.21295)
- **Hunyuan3D 2.0** claims wins on geometry, condition alignment, texture and human preference. ULIP/Uni3D-style numbers were not confirmed this session. — [arXiv:2501.12202](https://arxiv.org/abs/2501.12202)
- **Datasets:** GSO — [arXiv:2204.11918](https://arxiv.org/abs/2204.11918). OmniObject3D — [arXiv:2301.07525](https://arxiv.org/abs/2301.07525) [IDs from prior knowledge].
- A targeted search found **no** image-to-3D benchmark built around atypical or out-of-distribution shapes and category-prior regression. The nearest neighbours:
  - OOD splits by unseen category, for point-cloud surface reconstruction — [arXiv:2301.13656](https://arxiv.org/abs/2301.13656)
  - An occlusion-aware single-image benchmark — [arXiv:2506.21544](https://arxiv.org/abs/2506.21544)

### Inferences
- Every surveyed 3D benchmark scores at a level where a fifth chair leg, which is a small fraction of surface area, barely moves the score. Pairwise preference judges would likely prefer a clean four-legged chair, which is the prior, over a faithful five-legged one, unless asked explicitly about fidelity to the input.
- Hi3DEval's part-level pipeline (PartField segmentation plus per-part MLLM scoring) is the closest reusable component for a part-count or part-presence check. It would need a "does part X exist / how many" question added.
- Our setup has a counterfactual mesh with a known deviation, and a measured violation recall@τ. That puts it closer to a controlled diagnostic than any of these preference benchmarks. This gap could be stated as novelty, but other researchers' areas were not checked.

### Gaps
- Exact human-agreement statistics for GPTEval3D, 3DGen-Score and MATE-3D/HyperScore. Only the abstracts were read.
- T3Bench, TripoSR, InstantMesh, SF3D, SPAR3D and LRM evaluation details were not re-fetched this session.
- No benchmark was found that varies part count in the input image for image-to-3D.

## Q2. Counting and compositional evaluation in text-to-image (and 3D analogues)

### Takeaway
Counting in T2I is scored with an object detector (GenEval, T2I-CompBench++), with VQA/MLLM questions, or with humans. Detector counting works for whole COCO-class objects. GenEval's own paper says it cannot verify sub-object structure such as fingers. A November 2026 audit shows that for **sub-structure counts** (leaflets, drawer fronts, sockets, turbine blades) the choice of verifier changes the benchmark outcome and can reorder generators against humans. That is the case most like counting chair legs. No 3D counting benchmark was found.

### Cited Findings
- **GenEval (Ghosh et al., NeurIPS 2023).**
  - Detector: Mask2Former (Swin-S, COCO, MMDetection). Default confidence threshold is 0.3; for counting it is raised to 0.9.
  - Pass rule for counting: the detected count must equal the prompted count (2–4).
  - Agreement with annotators is 83% overall, against 88% between annotators and 80% for thresholded CLIPScore. For counting, Cohen's κ rose from 0.37 to 0.65 after threshold tuning.
  - Stated failure cases: merged boxes for overlapping same-class objects, OOD styles such as clip art, and the COCO class limit. The paper says it "cannot verify finer details such as the number of fingers on a hand." [verified] — [arXiv:2310.11513](https://arxiv.org/abs/2310.11513)
- **T2I-CompBench++ (Huang et al.).** 8,000 prompts in 4 groups, including "generative numeracy". Numeracy and 3D spatial relations are scored with a detection-based metric, plus MLLM analysis (GPT-4V, ShareGPT4V). That the detector is UniDet is prior knowledge and was not confirmed on the abstract page. [verified abstract] — [arXiv:2307.06350](https://arxiv.org/abs/2307.06350)
- **GenEval's detector loses human alignment on recent models.** A later "GenEval 2" paper reports that GenEval's model-based scoring is drifting from human judgments and that the benchmark is saturated. The COCO detector is "no longer reliable" for recent T2I models. [search snippet only; PDF too large to fetch; arXiv ID 2512.16853 from search result, unverified] — [arXiv:2512.16853](https://arxiv.org/abs/2512.16853)
- **T2ICountBench (2025).** Counts 1–15 with human evaluation. All state-of-the-art diffusion models fail, accuracy falls as the count grows, and prompt refinement does not help. The first author differs between arXiv versions, so check before citing. [verified via search] — [arXiv:2503.06884](https://arxiv.org/abs/2503.06884)
- **Evaluating Numerical Reasoning in T2I models (GeckoNum).** [title verified via search; details not read] — [arXiv:2406.14774](https://arxiv.org/abs/2406.14774)
- **NumBench (2026).** 640k prompts, counts 1–100. [search snippet only] — [arXiv:2608.28206](https://arxiv.org/abs/2608.28206)
- **"Verifier Choice is a Benchmark Design Variable" (Li et al., NeurIPS 2026 E&D).**
  - Setup: 7 objects, 6,240 images from Qwen-Image-2512 and FLUX.2-dev, plus Z-Image.
  - What is counted: whole objects (phones, chairs, traffic lights) and **substructures** (clover leaflets, dresser drawer fronts, power-strip sockets, turbine blades).
  - Verifiers compared: open MLLMs under count-only, reject-aware, zero-shot and few-shot protocols; TIFA-like queries; a detector; GPT-5.5 and Claude Opus 4.7.
  - Finding: aggregate scores can match while per-image verdicts disagree. Every verifier shrinks the human-measured gap between generators by 7.5–25.0 pp. Z-Image is ranked differently from humans under all 4 protocols.
  - Frontier models: GPT-5.5 reaches only 59.92% valid-count fidelity on clover; Claude Opus 4.7 agreement on the same slice is κ = 0.432.
  - Proposal: report a factorized "verifier reliability profile". [verified abstract] — [arXiv:2611.15433](https://arxiv.org/abs/2611.15433)
- **DPG-Bench (from ELLA).** Dense prompts scored with VQA questions generated from the prompt. [prior knowledge, not re-fetched] — [arXiv:2403.05135](https://arxiv.org/abs/2403.05135)

### Inferences
- Chair legs are a **substructure count**, which is the regime where the 2026 audit finds verifiers least reliable. If we add a count-based score, report its agreement with human counts on a held-out slice, following the audit's recommendation. Do not treat it as ground truth.
- Our setting has an advantage T2I lacks: the ground-truth mesh (M_cf) is known. Geometric checks against the known deviation region, such as our violation recall, avoid the verifier problem entirely. This supports keeping a geometric primary metric and using any VLM or detector count as secondary.

### Gaps
- No 3D analogue of GenEval or T2I-CompBench counting was found.
- UniDet for T2I-CompBench++ numeracy, and the GenEval 2 arXiv ID, are unverified.

## Q3. VLM prior bias and generative models overriding atypical inputs

### Takeaway
VLMBias (Vo et al., ICLR 2026) is the canonical result: on counterfactual images such as an animal with one extra leg, frontier VLMs answer the prior count almost always. Mean counting accuracy is 17.05% across 7 domains and about 2% on animal legs, and about 76% of answers match the prior. "VLMs are blind" shows a related low-level failure on counting and overlap tasks. On the generation side, CF-World (2026) shows that T2I models do worse when rules contradict real-world priors. No paper was found that measures image-to-3D models regressing to a category prior on a counterfactual input, which is our question.

### Cited Findings
- **VLMBias, "Vision Language Models are Biased" (Vo, Nguyen, Taesiri, Dang, Nguyen, Kim; arXiv May 2025, ICLR 2026).**
  - **Scoring.** Each image gets 2 counting questions and 1 Yes/No question. Answers must be in curly brackets, e.g. "{9}", and are scored by exact match to the counterfactual ground truth.
  - **Bias metric.** A second metric is the rate of answers that match the prior. The mean is 75.70%.
  - **Dataset.** 1,392 images across animals (273), logos (207), flags (120), chess (144), boards (84), illusions (396) and grids (168). Counterfactuals are made with image editors and code.
  - **Animal legs.** Gemini-2.5 Pro 0.00%, Sonnet-3.7 0.00%, GPT-4.1 9.52%, o3 0.92%, o4-mini 0.18% (mean 2.12%). Birds 1.01%, mammals 2.50%.
  - **Mitigations.** Asking the model to double-check or to rely only on the image gives only marginal gains, and few-shot counterfactual examples do not help. Adding the subject's name as text in the image lowers accuracy further.
  - **Humans.** Time-limited humans scored about 45–96%.
  - The paper uses no 3D renders. [verified, HTML first 100k chars] — [arXiv:2505.23941](https://arxiv.org/abs/2505.23941)
- **"VLMs are blind" (Rahmanzadehgervi, Bolton, Taesiri, Nguyen, 2024).**
  - BlindTest has 7 simple tasks, among them counting line intersections and counting circles in an Olympic-style logo.
  - 4 VLMs average 58.07%; the best, Claude 3.5 Sonnet, reaches 77.84%, against 100% expected for humans.
  - Errors concentrate where shapes overlap or sit close together. Linear probes suggest the vision encoder holds the information but the language model fails to read it out. [verified] — [arXiv:2407.06581](https://arxiv.org/abs/2407.06581)
- **CF-World, "Are Text-to-Image Models Inductivist Turkeys?" (Lei et al., 2026, NeurIPS 2026 poster).**
  - Each scenario has 3 levels: factual, explicit counterfactual and implicit counterfactual. Every model scores lower on counterfactual prompts.
  - Scoring uses CF-Eval, a VLM pipeline, with auxiliary metrics Prior Resistance Rate and Reasoning Retention Rate.
  - No agreement numbers against humans appear on the abstract page. [verified abstract] — [arXiv:2606.24548](https://arxiv.org/abs/2606.24548)
- **Counterfactual multi-entity T2I.** SDXL drops concepts as the number of entities grows. [search snippet] — [arXiv:2505.14341](https://arxiv.org/abs/2505.14341)

### Inferences
- If a VLM judge is used to count chair legs on renders of our outputs, VLMBias predicts it will lean towards "4". That would hide exactly the failure we measure, and could even make regression to the prior look like success: a 4-legged output judged as "4" would agree with the judge's own prior. A VLM judge here needs validation on counterfactual ground truth, such as renders of M_cf against M_canon, before it is used.
- The VLM and the generators may share a prior. Both are trained on web-scale images of typical chairs, so their errors are correlated, not independent.

### Gaps
- No image-to-3D or 3D-reconstruction paper was found that tests counterfactual part counts. A direct search for "five-legged" in T2I also found no dedicated paper.

## Q4. Reliability of VLM-as-judge for fine 3D structure on renders

### Takeaway
A 2026 cluster of papers treats the VLM judge as a full pipeline: model, views, input channels and prompt. They find that model choice dominates agreement with humans, that the best VLM still trails trained human labellers, and that judges show position bias and miss geometry defects that are not visually salient. Counting evidence from Q2 and Q3 suggests extra-part detection on renders will be unreliable without calibration.

### Cited Findings
- **3D-DefectBench (Zhao et al., July 2026).**
  - 9 binary defect types across geometry, texture and prompt adherence. A factorial study of 84 pipelines varies the VLM, camera protocol, visual input and prompt schema.
  - Model choice is the dominant factor. Six RGB views do about as well as denser views or added depth/normal channels. The best of 12 VLMs still trails trained humans.
  - Binary judges recover most defects that humans flag as severe.
  - The abstract gives no numbers for missing or extra parts specifically. [verified abstract] — [arXiv:2607.10826](https://arxiv.org/abs/2607.10826)
- **Cross-model VLM-judge protocol for single-image 3D (Asaria, Salomone, Gandhi, June 2026).**
  - Setup: 24-view render rig, two judge families, and a position-bias fix that queries both orders and keeps only consistent verdicts. Inter-judge κ = 0.66.
  - Evaluated on GSO with two feed-forward generators under a face-drop degradation.
  - Cheap proxies: render-space CLIP similarity is at chance. Geometry-validity proxies are above chance only for visually salient defects.
  - Note that a search snippet said "0.83 agreement" while the abstract says κ = 0.66; the abstract figure is the one to use. [verified abstract] — [arXiv:2606.18451](https://arxiv.org/abs/2606.18451)
- **"Judging to Improve", a de-biased VLM-as-3D-judge for single-image 3D (2026).** Reported failure modes:
  - Gaussian-splat renders can hide geometry defects.
  - Too many images make the judge answer by position.
  - Reference-free judging can reward clean-looking but wrong outputs.

  [search snippet only] — [arXiv:2606.20364](https://arxiv.org/abs/2606.20364)
- **Fine-tuned Qwen-2.5-VL-7B for 3D mesh evaluation.** It outperforms pre-trained VLMs, and visual-encoder quality matters a lot. [search snippet only] — [arXiv:2606.10142](https://arxiv.org/abs/2606.10142)
- **Counting reliability on substructures:** GPT-5.5 reaches 59.92%, and Claude Opus 4.7 κ = 0.432 on the hard slice (see Q2). — [arXiv:2611.15433](https://arxiv.org/abs/2611.15433)
- **Hi3DEval:** its multi-agent ensemble with reflection more than halves the error of the best single MLLM against human scores (L1 0.257 vs 0.568). — [arXiv:2508.05609](https://arxiv.org/abs/2508.05609)

### Inferences
- "Reference-free judging rewards clean-looking but wrong outputs" is precisely the risk for our prior-regression question. Any judge should be **reference-based**: show the input image, or M_cf renders, next to the output. It should be asked a targeted question such as "how many legs" or "is the armrest present on the left", not general quality.
- Recommended safeguards, which are not yet validated for our data:
  - order-swap consistency
  - multiple judge families
  - six or more fixed RGB views of the untextured mesh
  - calibration on known M_cf vs M_canon renders, reporting accuracy and the rate of prior-matching answers, as VLMBias does

### Gaps
- No published accuracy numbers were found for VLMs counting legs or parts on **3D renders** specifically.
- Full texts of the 2026 judge papers were not read, so their per-defect-type numbers are unknown.

## Q5. Human-study designs for shape fidelity, and their costs

### Takeaway
The 3D benchmarks rely mostly on **pairwise preference** (arena votes, 2AFC between two models) or **absolute ratings** from many raters. None uses a "which output is closer to this input" task with a known counterfactual, or a direct part-counting task, as far as was checked. Explicit dollar costs were not found.

### Cited Findings
- **Pairwise arena votes:** 3DGen-Arena collected 13.8k votes, shown as 360° videos of normal maps, untextured geometry and textures — [arXiv:2503.21745](https://arxiv.org/abs/2503.21745). 3D Arena collected about 123k votes — [arXiv:2506.18787](https://arxiv.org/abs/2506.18787).
- **Absolute ratings:** MATE-3D used 21 raters per mesh on 4 dimensions, 107,520 ratings for 1,280 meshes. — [arXiv:2412.11170](https://arxiv.org/abs/2412.11170)
- **Pairwise comparisons for judge validation:** GPTEval3D validated GPT-4V pairwise judgments against human pairwise preferences. — [arXiv:2401.04092](https://arxiv.org/abs/2401.04092)
- **Agreement figures for binary count checks:** GenEval reports binary correct/incorrect human annotation per image, with 88% inter-annotator agreement. That is a useful ceiling for count-style checks. — [arXiv:2310.11513](https://arxiv.org/abs/2310.11513)
- **Human baseline for counterfactual counting:** VLMBias reports time-limited human accuracy of about 45–96% on counterfactual counting, so even humans miss some counts under time pressure. — [arXiv:2505.23941](https://arxiv.org/abs/2505.23941)
- **Expert labels:** 3D-DefectBench uses trained human labellers with expert-agreement ("gold") and noisier "silver" labels. Agreement drops sharply on silver labels for texture. — [arXiv:2607.10826](https://arxiv.org/abs/2607.10826)

### Inferences
- For our question, the cleanest human protocol is a **direct count or presence task**: "how many legs does this chair have?" on fixed untextured renders, scored against the input's count. A **reference 2AFC** would also work: show the input image and ask which of two outputs matches it, or show one output and ask whether it is closer to render A (M_cf) or render B (M_canon). Both map directly onto PDR.
- Our sets are small: about 20 objects per cell, a few seeds, 4 views. A full human count study would be roughly 20 × 4 × 3 ≈ hundreds of images. That makes a complete human audit feasible, and it can also calibrate any VLM judge, as the 2026 verifier-audit paper recommends. This is an estimate, not a sourced cost.

### Gaps
- No sourced per-judgment cost figures (crowd or expert) for 3D human studies were found.
- No published inter-rater agreement for counting parts on 3D renders was found.
