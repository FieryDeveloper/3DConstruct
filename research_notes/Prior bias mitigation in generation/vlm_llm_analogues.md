# VLM / LLM "prior overrides evidence" mitigations as analogues for image-conditioned 3D generators

Scope: methods from VLM hallucination and LLM knowledge-conflict work, plus diffusion guidance and concept-erasure work, that could transfer to TripoSR / TRELLIS / Hunyuan3D 2.x on atypical objects (5-leg chair, missing armrest).

Verification legend:
- **[V]**: arXiv abstract page (and sometimes the HTML full text) was fetched this session (2026-11-25). Title, authors and the quoted numbers come from that page.
- **[S]**: the arXiv ID came up in a search result this session, but the page was not opened.
- **[M]**: arXiv ID and content are from model memory and were not checked this session. **Treat as unverified.** Check the link before citing.

"TF" = training-free (inference only). "FT" = needs training or fine-tuning.

Background for the 3D mappings below. These are general model facts, not checked against this repo's code this session:
- TRELLIS is a two-stage rectified-flow model: a sparse-structure flow, then a structured-latent (SLAT) flow. Both stages condition on DINOv2 image tokens through cross-attention and both use classifier-free guidance (CFG) with a null condition. Hunyuan3D 2.x is a flow DiT that also conditions on image tokens.
- So any "contrast against a second branch" method fits into the existing CFG slot. Only the content of the negative or unconditional branch changes.

---

## 1. Contrastive decoding against a prior branch (VCD, CAD, ICD, M3ID, CRG, distorted image, visual amplification)

### Takeaway
Every method in this family uses the same recipe: run the model twice, once with the full evidence and once with degraded or absent evidence, then extrapolate away from the second run. In flow or diffusion models this is exactly CFG with a chosen negative condition, so it costs one extra forward pass per step and no training. The caveat matters a lot: a 2025-2026 critique argues that most of VCD-style POPE gains come from the plausibility-truncation step, not from the contrast itself. A 3D version therefore needs its own controls.

### Cited Findings
- **VCD (Visual Contrastive Decoding)**, Leng et al., arXiv 2311.16922 [V]. TF.
  - Formula: p = softmax[(1+α)·logit(y|v,x) − α·logit(y|v′,x)], where v′ is the image with diffusion-style Gaussian noise added (γ=0.1, T≈999 steps for POPE, T=500 for MME/LLaVA-Bench), with α=1 by default.
  - An "adaptive plausibility constraint" keeps only tokens with p ≥ β·max p (β=0.1).
  - Reported gains are "up to +5.8 accuracy and +7.4 F1" on POPE. On MSCOCO-Random, LLaVA-1.5 F1 went from 81.33 to 87.16, Qwen-VL from 82.67 to 87.81, and InstructBLIP from 80.41 to 83.68.
  - Source: [arXiv abs](https://arxiv.org/abs/2311.16922), [HTML](https://arxiv.org/html/2311.16922)
- **CAD (Context-Aware Decoding)**, Shi et al. 2023, arXiv 2305.14739 [V]. TF.
  - It "amplifies the difference between the output probabilities when a model is used with and without context."
  - Reported "14.3% gain for LLaMA in factuality metrics" on summarization. The abstract says it is especially effective when context contradicts prior knowledge.
  - Source: [arXiv](https://arxiv.org/abs/2305.14739)
- **ICD (Instruction Contrastive Decoding)**, Wang, Pan, Ding, Biemann, Findings of ACL 2024, arXiv 2403.18715 [V]. TF.
  - Contrasts the output under a standard instruction with the output under a "disturbance instruction" that worsens hallucination, then subtracts the hallucinated concepts.
  - Evaluated on POPE, MME and LLaVA-Bench. The abstract gives no numbers.
  - Source: [arXiv](https://arxiv.org/abs/2403.18715)
- **M3ID**, Favero et al., CVPR 2024, arXiv 2403.14003 [V]. TF, with an optional label-free DPO variant.
  - Finds that the model's reliance on the image decays as more tokens are generated, and that this decay tracks hallucination. M3ID favours tokens with high mutual information with the image.
  - LLaVA-13B results: hallucinated caption objects fell 25% (M3ID) and 28% (M3ID+DPO). POPE accuracy rose 21% and 24%.
  - Source: [arXiv](https://arxiv.org/abs/2403.14003)
- **CRG (Contrastive Region Guidance)**, Wan, Cho, Stengel-Eskin, Bansal, arXiv 2403.02325 [V]. TF.
  - Contrasts outputs with and without a visual prompt (region). The paper analyses masking the region as one way to build the contrast branch.
  - Gains: up to 11.1% absolute on ViP-Bench, about 10% on What'sUp, 11.5% and 7.5% on SugarCrepe splits, up to 8.4 AUROC on SeeTRUE, and an average 3.2% on RefCOCO/Flickr30K re-ranking.
  - Source: [arXiv](https://arxiv.org/abs/2403.02325)
- **PAI**, Liu, Zheng, Chen, arXiv 2407.21771 (ECCV 2024 per my memory [M]; the abs page lists no venue) [V].
  - Combines a contrastive part, subtracting logits of the text-only input, with attention amplification (see Section 2).
  - Names the failure "text inertia": the output is the same with or without the image. The abstract gives no numbers.
  - Source: [arXiv](https://arxiv.org/abs/2407.21771)
- **Critique: "The Mirage of Performance Gains: Why Contrastive Decoding Fails to Mitigate Object Hallucinations in MLLMs?"**, Yin, Si, Wang, arXiv 2504.10020 (v4, June 2026) [V].
  - Claims the POPE gains "are largely driven by two misleading factors": crude one-directional shifts of the output distribution, and the adaptive plausibility constraint, which reduces sampling to near-greedy.
  - The authors build "spurious improvement" methods that match the gains.
  - Source: [arXiv](https://arxiv.org/abs/2504.10020)
- Related caution, seen in a search snippet only [S]: a paper reports that just changing the sampling temperature moves POPE-MSCOCO F1 from about 76 to about 84.04. Source: [arXiv 2403.05262](https://arxiv.org/html/2403.05262v1)
- Related caution [S]: "Delve into Visual Contrastive Decoding" finds that gains vary across benchmarks and LVLMs depending on the contrast sample used. Source: [arXiv 2412.06775](https://arxiv.org/pdf/2412.06775v1)
- Related caution [S]: Self-Introspective Decoding (SID) notes that contrastive-decoding methods rely on the plausibility constraint to filter low-probability tokens. Source: [arXiv 2408.02032](https://arxiv.org/pdf/2408.02032)
- **Other contrastive variants. All [M], unverified:**
  - Image-Biased Decoding (IBD): [arXiv 2402.18476](https://arxiv.org/abs/2402.18476)
  - DoLa, contrast between layers in LLMs: [arXiv 2309.03883](https://arxiv.org/abs/2309.03883)
  - MARINE, CFG-style guidance from an extra vision encoder for LVLMs: [arXiv 2402.08680](https://arxiv.org/abs/2402.08680)
  - Prompt Highlighter, token-level CFG on highlighted input parts: [arXiv 2312.04302](https://arxiv.org/abs/2312.04302)
  - AdaCAD, adaptive CAD weight from the size of the conflict: [arXiv 2409.07394](https://arxiv.org/abs/2409.07394)
  - COIECD, entropy-constrained adaptive contrastive decoding for knowledge conflicts: [arXiv 2402.11893](https://arxiv.org/abs/2402.11893)
- **Diffusion-side counterparts of the "prior branch":**
  - **Autoguidance** ("Guiding a Diffusion Model with a Bad Version of Itself"), Karras et al., NeurIPS 2024, arXiv 2406.02507 [V]. Guides with a smaller, less-trained copy of the model instead of the unconditional model. This separates quality from variation. ImageNet FID 1.01 at 64² and 1.25 at 512². Source: [arXiv](https://arxiv.org/abs/2406.02507)
  - **Perp-Neg**, Armandpour et al., arXiv 2304.04968 [V]. TF. Negative-prompt guidance projected perpendicular to the positive direction, which fixes problems when the positive and negative prompts overlap. Used to steer away from canonical views and to reduce the Janus (multi-head) problem in DreamFusion text-to-3D. Source: [arXiv](https://arxiv.org/abs/2304.04968)
  - CFG itself: Ho and Salimans, [arXiv 2207.12598](https://arxiv.org/abs/2207.12598) [M]
  - Perturbed-Attention Guidance (PAG): [arXiv 2403.17377](https://arxiv.org/abs/2403.17377) [M]
  - Adaptive Projected Guidance (APG), which reduces CFG over-saturation by projection: [arXiv 2410.02416](https://arxiv.org/abs/2410.02416) [M]

### Inferences

**Direct 3D mapping, "evidence-contrastive guidance" (ECG).**
- Formula: v̂ = v(x_t | c_full) + w·[v(x_t | c_full) − v(x_t | c_neg)], applied at each flow step of TRELLIS (stage 1 sparse structure, and optionally stage 2 SLAT) or Hunyuan3D. Here c are DINOv2 token sets. This is a CFG variant: swap TRELLIS's null condition for c_neg, or add it as a third term alongside the null branch.
- Candidate negative branches, from least to most information-specific:
  - (a) **Noised or blurred input image**: the direct VCD analogue. Category gist survives while fine geometry (the 5th leg) is weakened, so the difference v(full) − v(blur) is concentrated on detail.
  - (b) **Region-masked image**: the CRG analogue. Requires a mask over the anomaly. Getting that mask from a segmenter or a VLM is allowed. Getting it from the GT anomaly location is an oracle and must be labelled as such.
  - (c) **Canonical-category image**: a retrieved typical 4-leg chair, or the image with the anomaly inpainted out. This is a Perp-Neg-style "prior" negative. Use Perp-Neg's perpendicular projection, because the full and canonical conditions overlap heavily, and plain subtraction would also push away from chair-ness itself.
  - (d) **Autoguidance-style degraded model**: an early checkpoint, or a model with image cross-attention scaled down. This is closest to "guide against the prior" with no hand-made negative image.
- **Controls the Mirage critique implies.** Any 3D gain must be compared against:
  - plain CFG-scale sweeps (raising w alone),
  - a contrast branch that carries no evidence information (for example a random different image or pure noise),
  - fixed-seed sampling-temperature or step-count changes.
  Otherwise a "PDR gain" may just be sharper or less diverse sampling. Also report the C control (canonical object, V camera): ECG should not hallucinate anomalies on canonical inputs.
- **M3ID's "image reliance decays over generation"** suggests a timestep schedule in flow models: apply the extra guidance only at early, coarse timesteps, where topology such as leg count is decided. This links to the planned "timestep PDR" stub (M7+).

### Gaps
- Per-benchmark numbers for PAI, ICD and OPERA were not on the abs pages. The full papers were not read.
- I found no paper applying VCD- or CAD-style evidence contrast to image-to-3D generators. Absence is unconfirmed because no dedicated search was run.
- The Mirage paper's exact quantitative breakdown was not fetched.

---

## 2. Attention intervention and activation steering (PAI, OPERA, ClearSight/VAF, VTI, RepE, ITI)

### Takeaway
A second family boosts the weight of image tokens inside attention, or adds a precomputed "evidence direction" to hidden states. Both are training-free and cost nothing extra per step, unlike contrastive decoding's second pass. ClearSight explicitly argues against contrastive decoding because it hurts coherence and doubles compute. For TRELLIS and Hunyuan the natural target is the scale of the image cross-attention, applied in middle blocks or at early timesteps.

### Cited Findings
- **PAI**, arXiv 2407.21771 [V]. TF. Adaptively amplifies the attention weights on image tokens, plus the text-only logit contrast described in Section 1. Targets "text inertia." Source: [arXiv](https://arxiv.org/abs/2407.21771)
- **OPERA**, Huang et al., CVPR 2024, arXiv 2311.17911 [V]. TF.
  - Hallucination tracks "summary tokens" that soak up attention, so image tokens get neglected.
  - Fix: an over-trust penalty on logits during beam search, plus a retrospection rollback. Needs no data, external knowledge or training.
  - Source: [arXiv](https://arxiv.org/abs/2311.17911)
- **ClearSight / Visual Amplification Fusion (VAF)**, Yin, Si, Wang, arXiv 2503.13107 (CVPR 2025 per my memory [M]; the abs page lists no venue) [V]. TF.
  - Boosts attention to visual signals "within the model's middle layers," where modality fusion mainly happens.
  - Criticises contrastive decoding: blunt suppression of the language prior hurts coherence and accuracy, and the contrastive inputs slow inference.
  - Claims no slowdown in inference.
  - Source: [arXiv](https://arxiv.org/abs/2503.13107)
- **VTI (Visual and Textual Intervention)**, Liu, Ye, Xing, Zou, arXiv 2410.15778 (ICLR 2025 per my memory [M]) [V]. TF, test-time.
  - Steers latent representations to "stabilize vision features." Described as task-agnostic.
  - The abs page did not describe how the directions are built. From memory [M]: the directions come from the difference in features between clean and perturbed images, and are applied to both the vision encoder and the text decoder. Verify before relying on this.
  - Source: [arXiv](https://arxiv.org/abs/2410.15778)
- **Steering and representation-engineering background. All [M], unverified:**
  - Representation Engineering, Zou et al. 2023: [arXiv 2310.01405](https://arxiv.org/abs/2310.01405)
  - Inference-Time Intervention (ITI), Li et al. 2023: [arXiv 2306.03341](https://arxiv.org/abs/2306.03341)
  - Activation Addition (ActAdd), Turner et al.: [arXiv 2308.10248](https://arxiv.org/abs/2308.10248)
  - VISTA, visual information steering in LVLMs: [arXiv 2502.03628](https://arxiv.org/abs/2502.03628)
  - Visual attention sink / attention redistribution, "See What You Are Told": [arXiv 2503.03321](https://arxiv.org/abs/2503.03321)
  - Attend-and-Excite, attention-based guidance in text-to-image diffusion: [arXiv 2301.13826](https://arxiv.org/abs/2301.13826)
- **LLM knowledge conflict, mechanistic side. All [M], unverified:**
  - Pruning specific attention heads to resolve memory-vs-context conflicts, "Cutting Off the Head Ends the Conflict": [arXiv 2402.18154](https://arxiv.org/abs/2402.18154)
  - Residual-stream analysis of knowledge conflicts: [arXiv 2410.16090](https://arxiv.org/abs/2410.16090)
  - SpARE, sparse-autoencoder steering for knowledge selection: [arXiv 2410.15999](https://arxiv.org/abs/2410.15999)

### Inferences
- **Image cross-attention amplification.** Multiply the cross-attention output from DINOv2 tokens by λ>1 in mid DiT blocks (the VAF analogue). Or add a logit bias on image tokens before the softmax (the PAI analogue). Sweep λ by block depth and by timestep. This costs no extra forward pass.
- **Spatially targeted amplification.** Upweight only the DINOv2 patch tokens covering the anomaly region, chosen by attention rollout or a segmenter. This combines PAI and CRG.
- **Steering vector (the VTI analogue).** Compute mean hidden-state differences inside the flow transformer between conditions c(image) and c(blurred image) across many generic images, not the test objects. Then add α·direction at inference. A second option is a "prior direction": mean(canonical chairs) − mean(atypical chairs) from a held-out training split, which is then subtracted.
- **Risk.** Over-amplification may copy 2D texture artefacts into geometry, or break symmetry in canonical objects. Track the C control and the M1/M2 Chamfer on gso_val50 as a general-capability check, mirroring ClearSight's coherence concern.

### Gaps
- Numeric results for PAI, OPERA, ClearSight and VTI were not on the abs pages fetched.
- How each method's effect on "prior bias", as distinct from object hallucination in general, is measured was not checked.

---

## 3. VLMBias (Vo et al., "Vision Language Models are Biased") and other counterfactual VLM mitigations

### Takeaway
VLMBias is the closest 2D analogue to this project: it asks models to count legs on 5-legged animals and similar counterfactual images. Prompt-level fixes barely help:
- double-check prompt: +2.70 points mean
- "rely only on image" prompt: +1.87 points
- locate-then-count: no significant gain
- few-shot examples: mixed
- putting the subject's name in the image: hurts by 4.49 points

Removing the image background (the context cue) roughly doubles accuracy, +21.09 points. This is strong evidence that context or global cues drive the prior, and it suggests a 3D test: generate from an anomaly crop or a background-removed input. 3D pipelines already remove the background, so the remaining analogue would be cropping or masking the category-defining global shape.

### Cited Findings
All findings below are from Vo, Nguyen, Taesiri, Dang, Nguyen, Kim, arXiv 2505.23941 (v4, April 2026) [V]. The abs page lists no venue. Sources: [arXiv](https://arxiv.org/abs/2505.23941), [HTML](https://arxiv.org/html/2505.23941)

**Benchmark**
- Counterfactual images of well-known subjects:
  - 91 animals with one extra leg (273 images)
  - logos (207)
  - flags with an added or removed star or stripe (120)
  - chess and xiangqi with a piece removed or replaced (144)
  - game boards with an added or removed row or column (84)
  - optical illusions (396)
  - patterned grids (168)
- Models tested: Gemini-2.5 Pro, Sonnet-3.7, GPT-4.1, o3, o4-mini.

**Baseline**
- Mean counting accuracy 17.05% on counterfactual images, versus 100% on unmodified images. Mean bias rate 75.70%.
- Animals were the worst domain at 2.12%.

**Mitigations (Table 9, mean accuracy)**

| Condition | Mean accuracy | Change vs baseline |
|---|---|---|
| Baseline | 17.05 | |
| "Debiased" prompt ("Do not assume from prior knowledge and answer only based on what is visible in the image") | 18.92 | +1.87 |
| Double-Check follow-up | 19.75 | +2.70 |
| Subject name written in the image ("adversarial") | 12.56 | −4.49 |

**Other interventions**
- **Background removal (Table 4):** mean accuracy 17.05 to 38.14 (+21.09), bias rate 75.70 to 35.12. Example: GPT-4.1 went from 13.88 to 39.65.
- **Few-shot counterfactual demonstrations, animals (Table 11):** GPT-4.1 rose from 9.52 to 25.27, and to 60.81 with strong labels plus a hint. o4-mini only rose from 0.18 to 8.30, because it distrusted the given labels.
- **Thinking tokens:** accuracy peaks around 40% and then drops with "overthinking."
- **o4-mini with tools:** 23.18 to 25.08 (+1.9). Tools were used only 29.66% of the time.
- **Locate-then-count prompting:** "does not significantly improve counting accuracy." No numbers were read.
- **Subject name in the text prompt:** decreased accuracy further (A.21).
- **Side-by-side comparison with the original:** did not help (A.22).
- **Counting-specialised models:** Molmo-72B and Moondream-2B averaged 36.02%.

**Related, all [M], unverified:**
- "VLMs are Blind" (same group), low-level visual tasks: [arXiv 2407.06581](https://arxiv.org/abs/2407.06581)
- Set-of-Mark visual prompting, which marks regions to improve grounding and counting: [arXiv 2310.11441](https://arxiv.org/abs/2310.11441)
- CRG (Section 1) is the verified "visual prompt plus contrast" method.

### Inferences
- **Instruction-only fixes barely work.** The 3D analogue of "double-check" would be test-time self-verification: render the output, compare it with the input image using DINOv2 or silhouette agreement, and resample or guide. That is outside a pure single-pass generator, but it is training-free and needs no GT object.
- **Context drives the bias.** The background result suggests the prior is triggered by global category cues. For 3D: test whether conditioning on a tighter crop, or on part-level views, lowers PDR. Also test whether amplifying local patch tokens (Section 2) beats global ones.
- **Naming the category hurts in VLMs.** Avoid adding category text or labels to any 3D pipeline (for example a text-conditioned branch). This supports using the canonical-category prompt only as a *negative*, never a positive.

### Gaps
- The exact numbers for locate-then-count (A.20) and side-by-side (A.22) were not read; the fetch stopped before them.
- I found no 3D-generation paper that runs a VLMBias-style counterfactual benchmark.

---

## 4. LLM knowledge-conflict mitigation (context-faithful prompting, CAD, Context-DPO, KAFT, benchmarks)

### Takeaway
The LLM literature uses three tools: training-free decoding (CAD and its adaptive variants), prompting (opinion-based and counterfactual demonstrations), and light fine-tuning on counterfactual contexts (KAFT, Context-DPO, mDPO for VLMs). The fine-tuning recipe transfers well to a LoRA budget: train on synthetic counterfactual pairs (atypical image → atypical shape) so that following the evidence is rewarded. The key design trick, from mDPO, is to make the preference **conditional on the image**, so the model cannot win by its prior alone.

### Cited Findings
- **Entity-Based Knowledge Conflicts**, Longpre et al., EMNLP 2021, arXiv 2109.05052 [V].
  - Builds substitution-based conflicts in which the context contradicts learned facts. Models over-rely on parametric knowledge.
  - A simple mitigation, training with substituted contexts, cuts hallucination and improves out-of-distribution generalisation by 4–7%.
  - Coins "evaluate model tendency to hallucinate rather than read."
  - Source: [arXiv](https://arxiv.org/abs/2109.05052)
- **Context-faithful Prompting**, Zhou, Zhang, Poon, Chen, EMNLP 2023 Findings, arXiv 2303.11315 [V]. TF. Opinion-based prompts plus counterfactual demonstrations give "significant improvement." The abs page gives no numbers. Source: [arXiv](https://arxiv.org/abs/2303.11315)
- **CAD**, arXiv 2305.14739 [V]. See Section 1. Source: [arXiv](https://arxiv.org/abs/2305.14739)
- **KAFT (Knowledge-Aware FineTuning)**, Li et al., "Large Language Models with Controllable Working Memory," arXiv 2211.05110 [V]. FT.
  - Adds counterfactual contexts and irrelevant contexts to supervised fine-tuning data.
  - Finds poor controllability in T5 and PaLM that "do[es] not scale with increasing model size." KAFT improves controllability and robustness.
  - Source: [arXiv](https://arxiv.org/abs/2211.05110)
- **Context-DPO**, Bi et al., arXiv 2412.15280 [V]. FT (DPO).
  - Preference pairs are faithful versus stubborn responses on ConFiQA, which has counterfactual RAG contexts.
  - Reports "35% to 280% improvements" in context-faithfulness while preserving generation ability.
  - Source: [arXiv](https://arxiv.org/abs/2412.15280)
- **mDPO**, Wang et al., EMNLP 2024, arXiv 2406.11839 [V]. FT.
  - Names an "unconditional preference problem": multimodal DPO can ignore the image.
  - Adds an image-preference term (chosen response with the true image vs with a corrupted image) and a reward anchor.
  - Source: [arXiv](https://arxiv.org/abs/2406.11839)
- **ConflictBank**, Su et al., arXiv 2408.12076 [V].
  - 7,453,853 claim-evidence pairs and 553,117 QA pairs.
  - Conflict causes: misinformation, temporal, semantic.
  - Twelve LLM instances tested. The abs page gives no numbers.
  - Source: [arXiv](https://arxiv.org/abs/2408.12076)
- **Other items, all [M], unverified:**
  - Knowledge conflicts survey, Xu et al. 2024: [arXiv 2403.08319](https://arxiv.org/abs/2403.08319)
  - "Adaptive Chameleon or Stubborn Sloth," Xie et al. 2023: [arXiv 2305.13300](https://arxiv.org/abs/2305.13300). LLMs accept coherent counter-memory but show confirmation bias.
  - FaithEval: [arXiv 2410.03727](https://arxiv.org/abs/2410.03727)
  - AdaCAD: [arXiv 2409.07394](https://arxiv.org/abs/2409.07394)
  - COIECD: [arXiv 2402.11893](https://arxiv.org/abs/2402.11893)

### Inferences
- **KAFT/Longpre-style LoRA for 3D.** Build synthetic counterfactual training pairs with the existing builders (`build_*`, PartNet part edits: extra legs, removed arms, short legs). Render each image and train a LoRA with the flow-matching loss toward the edited mesh. Mix in canonical pairs as the analogue of "irrelevant context," so the model does not learn to always add anomalies.
  - The GT shape is used only at training time on a disjoint object set. At test time no GT is given, so the "no GT" constraint holds.
  - Hold out categories or edit types to measure generalisation, not memorisation.
- **mDPO / Context-DPO for flow models.** Use Diffusion-DPO-style training (Diffusion-DPO, [arXiv 2311.12908](https://arxiv.org/abs/2311.12908) [M]). Winner: the shape that matches the anomaly. Loser: the canonical shape for the same image. Add the mDPO conditional term: the same winner under a corrupted or canonical image should be dispreferred. This directly penalises ignoring the image.
- **"Context reliance" measurement.** Mirror the substitution protocol: same object identity, with and without the counterfactual edit, at a matched camera. The project's V/P/O/C design is already this, and Δ_EU is a context-reliance score.

### Gaps
- Numbers for Context-faithful Prompting, KAFT and ConflictBank were not on the abs pages.
- I found no work applying DPO with counterfactual conditioning to image-to-3D. Not searched specifically.

---

## 5. Concept erasure and steering in diffusion (ESD, UCE, SLD, and others) to weaken the canonical-category mode

### Takeaway
Erasure methods can push a generator away from a named concept. Repurposing them to suppress "4-leg chair" is risky, because the concept to erase overlaps almost entirely with the target (a chair). This is the overlap case Perp-Neg was designed for. Inference-time, condition-dependent versions (SLD-style guidance, Perp-Neg) are safer than permanent weight edits (ESD, UCE).

### Cited Findings
- **ESD**, Gandikota et al., arXiv 2303.07345 [V]. FT. Erases a concept permanently from the weights, using negative guidance as the teacher and only the concept name. Works on par with SLD for nudity removal and was tested on erasing artist styles. Source: [arXiv](https://arxiv.org/abs/2303.07345)
- **UCE**, Gandikota, Orgad, Belinkov, Materzyńska, Bau, WACV 2024, arXiv 2308.14761 [V]. TF in the sense of a closed-form edit, but it changes weights. Edits the text-to-image projections for debiasing, style erasure and moderation, and scales to many concurrent edits. Source: [arXiv](https://arxiv.org/abs/2308.14761)
- **SLD (Safe Latent Diffusion)**, Schramowski et al., CVPR 2023, arXiv 2211.05105 [V]. TF. An extra guidance term suppresses inappropriate content during sampling. Introduced the I2P benchmark. Reports no noticeable loss of image quality or text alignment. Source: [arXiv](https://arxiv.org/abs/2211.05105)
- **Perp-Neg**, arXiv 2304.04968 [V]. See Section 1. Directly addresses overlapping positive and negative concepts, and was applied to 3D (Janus). Source: [arXiv](https://arxiv.org/abs/2304.04968)
- **Other items, all [M], unverified:**
  - Concept Ablation, Kumari et al.: [arXiv 2303.13516](https://arxiv.org/abs/2303.13516)
  - Concept Sliders, LoRA directions for continuous attribute control: [arXiv 2311.12092](https://arxiv.org/abs/2311.12092)

### Inferences
- **Concept Sliders style LoRA.** Train a low-rank slider along "canonical → atypical" (for example leg count) on the image-condition pathway. Use it at inference with a strength chosen without GT, for example by image-render agreement. This fits the LoRA budget.
- **SLD/Perp-Neg-style guidance away from a canonical exemplar.** Condition on retrieved canonical-chair DINOv2 tokens. This is reversible and per-sample.
- **Risks:**
  - Erasing "typical chair" may make generated canonical chairs worse (the C control) or cause anomaly hallucination, meaning false positives.
  - ESD and UCE are permanent and global.
  - The erasure literature mostly works on text-conditioned models. TRELLIS image-to-3D has no text concept handle, so the "concept" has to be defined in DINOv2 feature space.
  - Erasure robustness and collateral damage were not checked this session. See Gaps.

### Gaps
- The collateral damage of ESD and UCE on related concepts was not verified this session, because the abs pages did not discuss it.
- I found no work applying concept erasure to 3D generators.

---

## 6. Evaluation frameworks to mirror (POPE, CHAIR, counterfactual benchmarks, faithfulness vs capability)

### Takeaway
The VLM and LLM papers pair three kinds of measurement:
- a targeted faithfulness probe: POPE yes/no object probes, the CHAIR caption object-hallucination rate, counterfactual QA such as ConFiQA or substitution sets
- a general-capability check: MME, LLaVA-Bench, fluency
- after the Mirage critique, decoding-confound controls

The project's PDR / violation-recall on V/P/O/C plus gso_val50 Chamfer already maps onto this structure. What is missing is the confound controls and a false-positive probe.

### Cited Findings
- VCD reports POPE in three settings (random, popular, adversarial) on MSCOCO, A-OKVQA and GQA, and also MME and LLaVA-Bench for general ability — [arXiv 2311.16922](https://arxiv.org/html/2311.16922) [V]
- ICD evaluates on POPE, MME and LLaVA-Bench — [arXiv 2403.18715](https://arxiv.org/abs/2403.18715) [V]
- M3ID reports caption hallucinated-object rate (CHAIR-style) and POPE — [arXiv 2403.14003](https://arxiv.org/abs/2403.14003) [V]
- Gains from the plausibility constraint and from temperature can masquerade as hallucination fixes — [arXiv 2504.10020](https://arxiv.org/abs/2504.10020) [V]; [arXiv 2403.05262](https://arxiv.org/html/2403.05262v1) [S]
- VLMBias reports both accuracy and a "bias rate" (the share of answers equal to the prior-expected answer), and checks unmodified images (100%) as a control — [arXiv 2505.23941](https://arxiv.org/html/2505.23941) [V]
- Context-DPO reports faithfulness alongside preserved generation ability — [arXiv 2412.15280](https://arxiv.org/abs/2412.15280) [V]
- Benchmark papers, all [M], unverified:
  - POPE: [arXiv 2305.10355](https://arxiv.org/abs/2305.10355)
  - CHAIR (Rohrbach et al. 2018): [arXiv 1809.02156](https://arxiv.org/abs/1809.02156)
  - AMBER: [arXiv 2311.07397](https://arxiv.org/abs/2311.07397)
  - HallusionBench: [arXiv 2310.14566](https://arxiv.org/abs/2310.14566)

### Inferences
- **Mirror the VLMBias "bias rate" in 3D.** Report the share of outputs closer to M_canon than to M_cf. This is more readable than raw PDR, which moves in a narrow band (0.35 vs 0.64 reference points).
- **Mirror POPE's random / popular / adversarial split.** Vary how common the anomaly is: rare edits vs plausible ones. This maps to the shortleg dose sweep.
- **Mirror the general-capability check.** Re-run gso_val50 Chamfer and F-score under each intervention (published references: M1 0.077, M2 0.034). Also run the C control to measure false-positive anomalies.
- **Mirror the Mirage controls.** Include a CFG-scale-only sweep, a random-image negative branch and a sampler-steps change at matched compute.

### Gaps
- Benchmark-paper IDs for POPE, CHAIR, AMBER and HallusionBench were not fetched this session ([M]).
