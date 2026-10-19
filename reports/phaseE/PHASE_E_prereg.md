# Phase E pre-registration. APPROVED 2026-10-18 with the amendments recorded in Section 0; FROZEN at the commit recorded in `reports/phaseE/FROZEN_VERSION.md`. Nothing in this document has been run.

Scope: the comparison of frozen and fine-tuned foundation-model (FM) representations against task-specific methods on COG-BCI, STEW and ds003838, under `PROTOCOL.md` (Sections 1-18) and
execution plan v2 (`PLAN.md`) Section 8. Frozen once committed; later changes are dated amendments, not edits. The earlier draft is commit `fae3c9f`. Items marked `Interpretation` are judgment calls that I approved as written (decisions 1, 4, 5) or amended (2, 3) in Section 0.
Nothing here uses Gate 3P results to choose a setting; where Gate 3P numbers appear (Section 7 minimum detectable differences, Section 9 compute) they are used only as planning inputs, as stated.

## 0. Amendment record (my decision, 2026-10-18; applied before freezing)
1. F2 split by construct: F2a (C3, MATB graded), F2b (C4, within-task load contrast), F2c (D1 and D2, harmonized extreme).
2. Section 8 added: predictions for every family (F1, F2a-F2c, F3, F4, F5, and F6).
3. F6 added: fine-tuned label efficiency (LoRA, plus full fine-tuning if the budget allows) on the P3 k grid for COG-BCI targets C2, C3, D1; pretrained and random-init arms, 5 seeds, with population reference, exchanged adapters and target-only controls; compute estimate in Section 11; if the cost exceeds the plan, reduce k to {0, 10, 50}, do not drop F6.
4. Negative controls extended to the classical views, every A1 method (Euclidean alignment, re-centering, CORAL, DANN) and EEGNet; in cross-dataset cells the flips are balanced within each dataset separately; criterion |mean - 0.5| <= 0.03 with >= 20 repetitions approved; the expected crossing count is stated in Section 6.
5. Decision 2: REVE flatten stays primary; the pretrained attention-pooling token is added as a sensitivity analysis, after an adapter unit test (E0) confirms that it uses the released pooling weights and is deterministic.
6. Decision 3: EEGNet is added in three modes (ERM at A0, CORAL at A1, DANN at A1, with lambda chosen within the 4-setting budget); EEGNeX and EEG Conformer are not added. **The MSDG-FT-inspired arm is dropped: with Neuro2021 removed (`PROTOCOL.md` Sec. 16) the primary cells have a single source dataset, so there is no multi-source setting.**
7. Decisions 4 and 5 approved as written.
8. Cross-dataset tuning: validation subjects come from the source dataset only (Section 7).
9. Limitation added: the measured montage cost on ds003838 (Section 9).
10. Run order E0, E1, E1b, E2, classical/alignment/ERM/EEGNet, then **stop and report before E3**; E3 (fine-tuning, LoRA, F6) needs my go-ahead because of its GPU cost (Section 10).
11. Optional exploratory ds003838 check (Section 12) and the escalation triggers (Section 10).

## 1. Datasets, cells and constructs
Epochs: 2 s, 14 Emotiv channels, 128 Hz, 0.5-45 Hz, front end per `PROTOCOL.md` Sec. 15 (float32 memory-mapped store `data/epoch_store/`). Subject-disjoint everywhere.

| Cell | Direction / protocol | Construct (label every table with it) | Subjects |
|---|---|---|---|
| **C1 (primary)** | COG-BCI -> STEW | harmonized "extreme" (rest vs demanding), `PROTOCOL.md` Sec. 14: COG-BCI low = `RS_Beg_EO`, high = MATB-difficult + 2-back; STEW rest vs SIMKAP | train 29, test 34 |
| **C2 (primary)** | STEW -> COG-BCI | same harmonized label | train 34, test 29 |
| C3 | COG-BCI MATB 3-class, within-dataset (P1) | within-task graded (Sec. 11: MATB is the primary COG-BCI task) | 29 |
| C4 | ds003838 within-dataset (P1) | within-task load contrast (memory vs listening; Sec. 14 amendment). The project's recording-fingerprint-free test: both classes share one recording | 65 |
| D1, D2 (supporting) | COG-BCI extreme and STEW rest-vs-SIMKAP within-dataset (P1) | harmonized extreme | 29, 34 |
| S1-S4 (secondary) | ds003838 <-> COG-BCI and ds003838 <-> STEW cross-dataset, 4 directed pairs | **construct mismatch** (memory-vs-listening mapped to low/high); reported as secondary, labeled "construct-mismatched", **never pooled** into C1-C4 or any family of primary comparisons | as above |

Not run: COG-BCI n-back (secondary per Sec. 11, not requested), Neuro2021 (dropped, Sec. 16).

## 2. Target-data access levels (declared per method; a column in every results table)
- **A0: no target data.** The method sees only source-dataset training subjects (cross-dataset) or the training subjects of the LOSO fold (within-dataset). Normalization statistics come from training data only.
- **A1: unlabeled target data.** Target-subject epochs, without labels, are used (re-centering, Euclidean alignment, CORAL/DANN target-domain batches). The alignment unit is the **target subject, containing all classes** (`PROTOCOL.md` Sec. 10); never one recording (in COG-BCI and STEW one recording is one class).
- **A2: k labeled target samples (P3).** Section 5.
**Cross-dataset tuning:** validation subjects (for choosing C, lambda, learning rate) come from the **source dataset only**; target-dataset subjects are never used to choose a setting at any access level (A2 uses only the k support samples as training data, never for selection).
**Rule:** results at different access levels are never compared with each other without an explicit label stating the levels; no table or sentence ranks an A0 method against an A1/A2 method. Every statistical family (Section 7) contains one access level only.

## 3. Methods
| Method | Access levels | Tuned (Rule 6 budget) | Notes |
|---|---|---|---|
| FM frozen encoder + linear probe: LaBraM, CBraMod, BIOT, REVE-Base | A0, A1 (alignment before the encoder), A2 | probe C only | **primary**; pooling and normalization per Section 4; adapter `scripts/fm_adapter.py` (GPU, fp32) |
| **Random-init control for every FM, in every cell** | same level as the pretrained arm | same | same architecture, same pipeline, same budget; init seed = run seed |
| FM LoRA (rank 4, alpha 8) and full fine-tuning | A0, A2 | learning rate | **run only under the GPU condition below** |
| Spectral view (70-d relative log band-power, RBF-SVM) | A0, A1, A2 | C | faithful arm settings |
| Riemannian view (tangent space + logistic regression) | A0, A1 (re-centering, Section 5), A2 | C | re-centering is a probe-only ablation (Sec. 7.2 item 4 of the plan) |
| CSP view (6 components, LDA) | A0, A2 | none (as in Gate 2P) | |
| Euclidean alignment (He and Wu 2020) applied before any of the above | A1 | none | per-subject unit |
| Class-conditional mean alignment (Mubaroq's recipe) | **A2 only** (needs target labels); in P3 and P4 | none | never reported as zero-shot |
| ERM (pooled, no adaptation) | A0 | as the base method | the DG reference; benchmarks find it hard to beat |
| EEGNet (braindecode `EEGNet`, F1 = 8, D = 2, F2 = 16, kernel 32, dropout 0.25; about 1.3k parameters, Mubaroq's 3.8k net is not matched) | ERM at A0; **CORAL at A1; DANN at A1** (the vehicle for both) | learning rate for ERM; lambda for CORAL/DANN; each within the 4-setting budget | the supervised-net baseline; EEGNeX and EEG Conformer are not included |
All methods in execution plan v2 (`PLAN.md`) Section 8 are included except EEGNeX, EEG Conformer and the MSDG-FT-inspired arm (dropped, Section 0 item 6).

**Fine-tuning condition (stated in advance):** fine-tuning and LoRA run **only if, on the day of the run, the GPU is verified**: `nvidia-smi` lists the device, a torch CUDA allocation succeeds, and the CPU-vs-GPU embedding test (`scripts/fm_adapter_test.py::test_gpu_matches_cpu`, tolerance 1e-3 relative) passes. If not verified, fine-tuning is **skipped and reported as not run, not run on CPU**. The GPU was verified on 2026-10-18 (RTX 4060 Laptop, torch 2.14, CUDA 13.0; REVE GPU/CPU max relative difference 4.9e-7).
Frozen probes are primary; fine-tuning results are always reported separately and never merged under a "linear probe" label.

## 4. One primary setting per model, fixed by rule (not by Gate 3P results)
**Rule (Interpretation):** the primary pooling is the pooling of the model's documented downstream classification head in the implementation used (braindecode 1.8.1, released weights); the primary normalization is the native scheme of `PROTOCOL.md` Sec. 17. The alternative pooling and the shared per-epoch z-score are **sensitivity** analyses, reported for every model. Gate 3P numbers played no part in this table.

| Model | Primary pooling (documented head) | Primary normalization (Sec. 17) | Sensitivity |
|---|---|---|---|
| LaBraM | mean over patch tokens (original fine-tuning head; the braindecode docstring states `use_mean_pooling=True`, although its constructor default is `False`: noted, the original head is followed) | volts x 1e4 (0.1 mV) | flatten; per-epoch z-score |
| CBraMod | flatten of the patch tokens (its documented task head: flatten summary tokens, then linear) | volts x 1e4 (uV/100) | mean; per-epoch z-score |
| BIOT | mean over all tokens (the encoder's own output) | per-channel, per-epoch 95th-percentile | flatten; per-epoch z-score |
| REVE-Base | flatten of the tokens (braindecode default `attention_pooling=False`: flatten, LayerNorm, linear) | train-fold channel z-score, clip 15 SD | mean; per-epoch z-score |
**REVE attention-pooling sensitivity (decision 2):** the pretrained attention-pooling token (`cls_query_token` in the released weights) is added as an extra sensitivity analysis (softmax(q K^T / sqrt(512)) weighted sum of the last-layer tokens, as in braindecode's `_attention_pooling`), run only after the E0 unit test passes. Flatten remains primary.

## 5. Protocols
- **P1 within-dataset LOSO, A0.** Cells C3, C4, D1, D2. Training subjects capped at 100 stratified epochs each (Sec. 8), held-out subject uncapped.
- **P2 cross-dataset, source only, A0**, plus the A1 variants (Euclidean alignment per subject; Riemannian re-centering as a probe-only ablation; CORAL and DANN on EEGNet). Cells C1, C2 (primary) and S1-S4 (secondary). The target is scored per subject. REVE's train-fold z-score statistics come from the source training sample.
- **P3 cross-dataset (or within-dataset) plus k labeled target samples, A2.**
  - **k grid (labeled epochs per class):** k in {0, 5, 10, 20, 50} (k = 0 is the population reference). Class-balanced; a 3-class cell uses k per class.
  - **Support and query come from different sessions, which is possible for COG-BCI targets only** (3 sessions). Primary split: support = chronological prefix (the first k epochs per class, in recording order) pooled over the held-out subject's sessions 1-2; query = all epochs of session 3. Secondary: support = session 1 prefix, query = session 2 (rest has 30 epochs per session, so k = 50 is not available there and is omitted).
  - Every P3 result is reported next to (a) the **population reference** (k = 0), (b) **exchanged adapters** (another subject's support set, or adapter, applied to this subject) and (c) a **target-only model** (same architecture, random init, trained only on the same k samples).
  - **P3 on STEW and ds003838 is labeled "leaky by design"** (one session each: support and query share a recording; `PROTOCOL.md` Sec. 4); it is not used as supporting evidence for calibration benefit, only the population-reference and exchanged-adapter controls are.
  - **P3 for frozen probes (E2, family F4)** on the COG-BCI targets C2, C3, D1; **P3 for fine-tuned models (E3, family F6)** on the same three cells, see below.
- **F6 fine-tuned label efficiency (E3, needs my go-ahead).** LoRA (rank 4, alpha 8) on the P3 k grid for the COG-BCI targets C2, C3 and D1, with full fine-tuning added only if the budget in Section 11 allows. Arms: pretrained and random-init for each of the four FMs; **5 seeds**; controls: population reference (k = 0), exchanged adapters, target-only. A base model is trained once on the source subjects (C2: all STEW subjects; C3 and D1: the other 28 COG-BCI subjects per held-out subject); the LoRA adapter is then trained on the k support samples of the held-out subject (query = session 3). **If the cost exceeds the plan, k is reduced to {0, 10, 50} for all remaining runs, F6 is not dropped.**
- **P4 pooled training, A2 for the target part:** source subjects + the target dataset's training subjects, tested on held-out target subjects, always against a target-only model. 100-epoch cap per subject, 3 independent subsamples, plus a full-data sensitivity run (Sec. 8).
- P5 (forgetting measure): not run.

## 6. Negative controls (replace the Gate 3P control, which was left unchanged there)
- **Balanced flips.** For the binary cells (C1, C2, D1, D2): in each repetition exactly floor(n/2) of the n subjects (chosen at random) have their two class labels swapped for all their epochs, applied to training and test labels. **In cross-dataset cells the flips are balanced within each dataset separately** (half of the source subjects and half of the target subjects). For the 3-class cell C3 and for C4 (one recording holds both classes), labels are permuted **within each subject** at the recording or block level, preserving class counts (as T4 did), so every repetition is internally balanced.
- **At least 20 repetitions per cell**, for the pretrained arm under the primary setting (embeddings cached; only the probe, or for the networks the fit, is repeated).
- **Criterion (approved): |mean of the repetition means - 0.5| <= 0.03.**
- **Coverage (extended):** every unit that is reported has a control: the four FMs (frozen), the three classical views, EEGNet ERM, and **every A1 method** (Euclidean alignment + Riemannian, Euclidean alignment + CSP, Euclidean alignment + each FM probe, re-centering + Riemannian, CORAL-EEGNet, DANN-EEGNet). Controls run in the same stage as their method.
- **Units counted:** C1 and C2: 17 each (4 FMs + 3 classical + EEGNet ERM + 2 EA classical + 4 EA+FM + re-centering + CORAL + DANN) = 34; C3, C4, D1, D2: 8 each (4 FMs + 3 classical + EEGNet ERM) = 32; secondary S1-S4: 8 each = 32 (A0 only). **98 cells in the family** (66 primary or supporting).
- **Expected number of crossings, stated in advance:** under independent flips the single-repetition SD of the subject-mean AUC was 0.033-0.051 in Gate 3P (STEW, n = 34); balanced flips remove the part driven by imbalance (correlation +0.4 to +0.7 with imbalance). Taking the worst case SD 0.051 and 20 repetitions, the SD of the repetition mean is 0.0114, so |mean - 0.5| > 0.03 is a 2.6-SD event (about 0.9% per cell, about 0.9 crossings over 98 cells); with SD 0.035 it is about 0.1. **Expected crossings across the family: at most 1. Observing 2 or more is an escalation trigger** (Section 10). Crossings are reported by cell with the per-cell repetition SD, never tuned away.

## 7. Statistics
- **Metrics:** per-held-out-subject ROC-AUC (macro one-vs-rest for C3) primary; balanced accuracy secondary; macro-F1 on the natural distribution reported, not primary (`PROTOCOL.md` Sec. 7 amendment). Report the AUC-versus-thresholded-metric gap and a threshold-recalibration analysis for cross-dataset cells.
- **Minimum detectable difference (replaces the Sec. 7 stand-in).** For every comparison, MDE = (t_{alpha/2} + t_beta) x SD_d / sqrt(n), with SD_d the SD of **that comparison's real paired per-subject differences** (alpha 0.05 two-sided, power 0.80, df = n - 1), reported next to the comparison. Planning values from the real paired per-subject differences in Gate 3P (frozen probes, primary settings of Section 4, seed-averaged AUC; `reports/phaseD/paired_mde_from_gate3p.json`):

| Task (n) | Pretrained - random-init MDE | FM - FM MDE | FM - classical spectral MDE | Largest |
|---|---|---|---|---|
| T1 COG-BCI MATB (29) | 0.009-0.027 | 0.019-0.031 | 0.044-0.055 | 0.055 (stand-in was 0.0552) |
| T2 STEW (34) | 0.035-0.077 | 0.040-0.074 | 0.040-0.064 | 0.077 (stand-in 0.0928) |
| T3 COG-BCI extreme (29) | 0.020-0.048 | 0.027-0.057 | 0.040-0.052 | 0.057 (stand-in 0.0552) |
| T4 ds003838 (65) | 0.005-0.011 | 0.009-0.014 | n/a (per-subject classical AUCs not stored) | 0.014 (stand-in 0.0161) |
  These are planning values for A0 within-dataset probes; cross-dataset cells and other access levels are recomputed from their own paired differences. **A difference below the MDE of its comparison is reported as "indistinguishable", and that is a result, not a failure to report.** Methods are ranked only where a difference exceeds the MDE of that comparison.
- **Seeds:** 3 for frozen probes (accepted deviation recorded in the Gate 3P verdict), **5 for fine-tuning** (cap draw, probe or head, LoRA/fine-tune initialization, random-init weights).
- **Tuning parity (Rule 6).** Every tunable method gets the same budget: **4 settings**, selected on a subject-disjoint validation split (20% of the training subjects, fixed seed; **cross-dataset cells: validation subjects from the source dataset only**), never on test data, with the search space, seeds and selection rule recorded per method; the chosen setting is then refit on all training subjects. Search spaces (Interpretation, approved): probes and SVM/LR classical views C in {0.01, 0.1, 1, 10}; fine-tuning and LoRA learning rate in {1e-5, 5e-5, 2e-4, 1e-3} (ranges from Kommineni et al.); EEGNet ERM learning rate in {3e-4, 1e-3, 3e-3, 1e-2}; EEGNet CORAL and DANN lambda in {0.1, 0.3, 1, 3} (with the ERM learning rate fixed at the value chosen for ERM in the same cell); alignment, re-centering and CSP are untuned. Sensitivity analyses (alternative pooling, per-epoch z-score, REVE attention pooling) reuse the setting chosen for the primary configuration and are not re-tuned. Where a method has no tunable parameter this is stated, not padded.
- **BH-FDR** (Holm as sensitivity) over the declared families; paired Wilcoxon signed-rank across subjects; Cohen's d_z. A family contains one access level and one construct.
  - **F1** (A0, cells C1 and C2): FM primary pretrained vs its random-init control (4 FMs x 2 cells = 8); each FM vs the classical view chosen by the validation-selection rule (8); each FM vs EEGNet ERM (8); FM vs FM pairs (6 x 2 = 12). **36 comparisons.**
  - **F2a** (A0, C3 MATB graded): the same four comparison types, 4 + 4 + 4 + 6 = **18**.
  - **F2b** (A0, C4 within-task load contrast): **18**.
  - **F2c** (A0, D1 and D2 harmonized extreme): 2 x 18 = **36**.
  - **F3** (A1, cells C1 and C2): alignment vs no alignment: EA + Riemannian, EA + CSP, re-centering + Riemannian, EA + each FM probe (4), CORAL-EEGNet vs EEGNet ERM, DANN-EEGNet vs EEGNet ERM = 9 per cell, **18**.
  - **F4** (A2, frozen label efficiency, COG-BCI targets C2, C3, D1): per cell, AUC(k = 20) - AUC(0) and AUC(k = 50) - AUC(0) for each FM pretrained and random-init (16) and personal vs exchanged support at k = 20 and 50 for each FM (8) = 24 per cell, **72**.
  - **F5** (fine-tuned vs frozen, A0, only if E3 runs; cells C1, C2, C3): each FM, pretrained and random-init, LoRA and full = 16 per cell, **48**.
  - **F6** (A2, fine-tuned label efficiency, only if E3 runs; cells C2, C3, D1): per cell, AUC(k = 50) - AUC(0) for each FM and init (8), personal vs exchanged adapter at k = 50 (4), pretrained at k = 10 vs random-init at k = 50 (4) = 16 per cell, **48**.
  - **S-family** (secondary, construct-mismatched): reported descriptively with FDR inside its own family, never merged.
- **Efficiency ratios** (PE, SE; Kommineni et al.): differences with confidence intervals are primary; ratios only where the denominator is clearly above chance.

## 8. Predictions (fixed before any Phase E result)
Gate 3P numbers informed these predictions but did not change any setting. For every family, a difference below the MDE of its comparison is reported as **"indistinguishable"**, and that is a result. "Support" and "against" refer to the project's question: do pretrained EEG-FM representations match or exceed task-specific methods, with less target supervision?
- **F1 (A0, C1 and C2, harmonized extreme, cross-dataset).** Expected: cross-dataset AUCs below the within-dataset ones (roughly 0.55-0.80), REVE and LaBraM above their random-init controls, BIOT and CBraMod (flatten) at or below theirs, and no FM above the best classical view or EEGNet by more than the MDE (Gate 3P within-dataset: REVE about equal to the spectral view on STEW, above it on the COG-BCI extreme task). *Support:* REVE exceeds the best classical view and EEGNet by more than the MDE in both directions at q < 0.05. *Against:* the best classical view or EEGNet exceeds every FM by more than the MDE, or no FM differs from them by more than the MDE ("indistinguishable").
- **F2a (A0, C3 MATB graded).** Expected: REVE about equal to the Riemannian and CSP views (Gate 3P: 0.704 vs 0.730 and 0.713), above the spectral view; LaBraM about equal to the spectral view; BIOT and CBraMod below. *Support:* REVE above Riemannian and CSP by more than the MDE. *Against:* Riemannian or CSP above REVE by more than the MDE, or indistinguishable.
- **F2b (A0, C4 within-task load contrast).** Floor-effect task (Gate 3P: all methods 0.52-0.59). Expected: REVE highest and above LaBraM, BIOT and CBraMod by more than the MDE (0.014); pretrained above random-init for REVE and LaBraM; none above the spectral view by a practically large amount. *Support:* REVE above the spectral view by more than the MDE. *Against:* indistinguishable from the spectral view or EEGNet. No ranking among methods whose differences are below the MDE.
- **F2c (A0, D1 and D2, harmonized extreme within-dataset).** Expected: D2 (STEW) FMs about equal to the spectral view and EEGNet (all about 0.85-0.90, time-on-task confound possible); D1 (COG-BCI extreme) REVE above the spectral view (Gate 3P +0.05, about the MDE). *Support:* REVE above the best classical view on D1 by more than the MDE. *Against:* indistinguishable on both.
- **F3 (A1 alignment).** Expected: Euclidean alignment and re-centering do **not** help the harmonized label across datasets and may reduce AUC for covariance-based views and for FMs, because the workload signal sits in covariance magnitude and subject-level alignment removes it (Mubaroq: re-centering collapsed COG-BCI workload decoding); CORAL and DANN on EEGNet about equal to EEGNet ERM. *Support for alignment:* AUC gain above the MDE in both directions. *Against:* no gain or a loss larger than the MDE.
- **F4 (A2, frozen label efficiency, COG-BCI targets).** Expected: AUC rises with k with diminishing returns for both pretrained and random-init probes; personal support beats exchanged support only at the larger k, and by less than the MDE at k <= 10 (few-label calibration gains were found unreliable and confounded with a stronger population model in the literature). *Support for label efficiency:* pretrained at small k reaches the AUC the random-init arm needs a larger k for, and personal > exchanged by more than the MDE. *Against:* exchanged adapters match personal ones, or random-init gains as much as pretrained.
- **F5 (fine-tuned vs frozen, A0, if E3 runs).** Expected: full fine-tuning and LoRA exceed the frozen probe for LaBraM and CBraMod by more than the MDE (the literature reports probes far below fine-tuning for LaBraM), about equal for REVE, and the pretrained-minus-random-init gap shrinks under fine-tuning. *Support:* fine-tuned > frozen by more than the MDE for at least two FMs. *Against:* indistinguishable, or a pretraining benefit that vanishes under fine-tuning (random-init fine-tuned equals pretrained).
- **F6 (A2, fine-tuned label efficiency, if E3 runs).** Expected: LoRA with k labeled samples improves on k = 0 for every FM, the pretrained arm is ahead of random-init at small k and the gap narrows by k = 50, and personal adapters beat exchanged ones by more than the MDE only at k = 50. *Support:* pretrained at k = 10 is at least as good as random-init at k = 50 (less target supervision for the same AUC). *Against:* random-init at k = 50 exceeds pretrained at k = 10 by more than the MDE.

## 9. Stated limitations (carried into every writeup)
- **Time-on-task confound in STEW** (rest always first; high class = the last 3 minutes of an 18-minute fixed-order task; all male); it cannot be tested within STEW. The COG-BCI time-on-session control did not show it driving the extreme classifier (End_EO minus Beg_EO "high" rate +0.010, p = 0.80) but showed a weak time-in-session signal (AUC 0.587). **Only 34 STEW subjects** survive the 30% retention rule (Mubaroq et al.: 47).
- **The 14-channel set has no midline electrode** (no Fz/FCz region), and **every FM sees a 0.5-45 Hz front end**: upsampling to 200 Hz does not restore content above 45 Hz, and 2 s epochs are shorter than the models' pretraining inputs. **Measured montage cost on ds003838 (exploratory, `DS003838_EXPLORATORY_montage.md`): spectral AUC 0.568 on the 14 channels vs 0.597 on the full 63-channel montage, +0.029 (bootstrap 95% CI +0.022 to +0.037, 53 of 65 subjects).** It does not isolate midline coverage.
- **BIOT's channel-embedding mismatch:** its released embeddings were trained on bipolar montages and none matches our single-electrode channels; Gate 3P found no pretraining benefit in 7 of 8 BIOT cells, consistent with this.
- Gate 3P exceptions carried forward: CBraMod 4.92M parameters (paper 4.0M, B13); 3 seeds for frozen probes.
- STEW and COG-BCI differ in cleaning method (ICLabel vs EOG-proxy, `PROTOCOL.md` Sec. 15 confound); the EOG-proxy-on-COG-BCI sensitivity arm is pre-registered there and is **not primary**.
- COG-BCI class = recording; Neuro2021 is a COG-BCI duplicate and was dropped, so the primary cross-dataset cells have a single source dataset.

## 10. Run order, stage gates and escalation
- **E0 checks (all must pass; any failure is escalated, nothing proceeds past a failed E0 check):**
  1. **STEW amplitudes are in microvolts.** Compare the per-channel amplitude SD after 0.5-45 Hz filtering between COG-BCI and STEW and report the table. *Pass:* the median per-channel SD ratio STEW/COG-BCI lies in [1/3, 3] (both near the roughly 10 uV EEG scale); outside it is a failure.
  2. **REVE attention-pooling unit test.** *Pass:* the pooling query equals the released `cls_query_token` tensor exactly; two forward passes give identical output (max difference 0); the pooled embedding differs from the mean-pooled one; CPU and GPU agree within 1e-3 relative.
  3. **EEGNet smoke test with its negative control** on D2 (STEW rest vs SIMKAP, LOSO): *pass:* true-label mean AUC >= 0.70, balanced-flip control (5 repetitions) mean within 0.5 +/- 0.05 (looser than the final 0.03 because only 5 repetitions are run), parameter count reported.
  4. **A1 methods on synthetic data:** alignment units must contain all classes (a unit lacking a class raises an error; a full unit does not); Euclidean alignment makes the mean covariance of each aligned unit the identity; re-centering moves each unit's mean covariance to the identity; CORAL loss is zero for identical feature covariances; the DANN gradient-reversal layer flips the sign of the gradient. *Pass:* all assertions hold.
- **E1** frozen probes, all cells, both poolings, both schemes, 3 seeds, pretrained and random-init. **E1b** negative controls for the E1 units. **E2** P3 label efficiency for frozen probes (family F4). **Then** the classical views, alignment methods (A1), ERM and EEGNet ERM/CORAL/DANN, each with its controls and the REVE attention-pooling sensitivity.
- **Stop and report before E3** (fine-tuning, LoRA and the F6 label-efficiency runs). E3 needs my go-ahead because of its GPU cost, and only runs if the GPU condition in Section 3 holds.
- **Escalate (stop and report) on:** (a) more negative-control crossings than the expected count in Section 6 (2 or more across the family); (b) any E0 check failing; (c) a run time more than 2x its estimate in Section 11; (d) any result that requires a change to frozen text.

## 11. Compute plan (estimates from measured throughput; nothing run; basis for the 2x escalation rule)
Measured: embedding per epoch CPU / GPU fp32: LaBraM 1.48 / 0.25 ms, CBraMod 1.08 / 0.18, BIOT 1.05 / 0.23, REVE 10.3 / 0.77. Gate 3P (3 seeds, pretrained + random-init, two poolings, two schemes, four tasks) took 43.2 h CPU wall-clock in total (REVE 30.4 h, of which T4 alone 15.1 h; LaBraM 2.2 h, CBraMod 3.3 h, BIOT 7.3 h); with embedding on the GPU the probes dominate, so probes use a GPU logistic regression **only if validated** (it must reproduce the sklearn AUCs within 0.002 on a pilot of real folds; otherwise the sklearn probes stay on CPU on 2 workers and the E1 estimate becomes about 40 h).

| Stage | Estimate (wall-clock) | 2x trigger | Basis |
|---|---|---|---|
| E0 checks | 2 h | 4 h | small tests, one EEGNet smoke run |
| E1 frozen probes (P1 cells + P2 cells + S cells; 4 FMs x pretrained/random x 3 seeds x primary + 2 sensitivity variants, 4-setting tuning) | 8 h with the validated GPU probe | 16 h | about 5.2M REVE epoch-forwards (about 1.1 h GPU) + about 26k probe fits |
| E1b negative controls (>= 20 balanced repetitions per cell for the E1 units) | 3 h | 6 h | cached embeddings, probe-only |
| E2 P3 label efficiency, frozen (C2, C3, D1; k grid; 3 seeds; controls) | 6 h | 12 h | 3 FMs x 2 inits x 5 k x 29 subjects probe fits |
| Classical views, alignment (A1), ERM, EEGNet ERM/CORAL/DANN, with controls | 12 h | 24 h | EEGNet fits about 4 s each on GPU; controls 20 repetitions x 157 folds |
| **Total through E2 and the classical/A1/EEGNet block** | **about 31 h** | | |
| E3 fine-tuning/LoRA, cells C1, C2, C3, 5 seeds, pretrained + random-init, 4-setting tuning | about 50 GPU-h | 100 GPU-h | REVE about 130 s per fit, others about 35 s |
| **F6 fine-tuned label efficiency** (LoRA, C2, C3, D1; k in {0,5,10,20,50}; 5 seeds; pretrained + random-init; adapters 10 s (REVE) / 3 s (others); target-only control) | **about 56 GPU-h** for the full grid; **about 38 GPU-h with k in {0,10,50}**; full fine-tuning would roughly double either | 112 / 76 GPU-h | per (model, init, seed): 29 D1 base fits + 348 adaptations + 348 target-only fits |
**F6 budget rule:** the F6 plan budget is 40 GPU-h. After the first measured (model, init, seed) has finished, the remaining cost is projected; if the projection exceeds 40 GPU-h, k is reduced to {0, 10, 50} for all remaining runs (full fine-tuning is added only if the projection leaves room). Rules: respect the 2-worker memory cap (float32 memory-mapped store); the GPU is used for embedding, fine-tuning and the validated probe; if a measured run time exceeds 2x its estimate, stop and re-plan rather than trimming silently.

## 12. Optional, low priority, exploratory
On ds003838, with the spectral view only and LOSO, compare the 14 channels plus Fz, F1, F2 and AFz against the 14 channels alone (a direct test of the midline-coverage hypothesis). **Exploratory** (ds003838 results have been seen), not used for ranking, and it cannot change any reading above.

## 13. Decisions record
I approved on 2026-10-18: decision 1 with the amendments of Section 0; decision 2 (flatten primary, attention pooling as sensitivity after the unit test); decision 3 (EEGNet in three modes, no EEGNeX or Conformer, MSDG-FT-inspired arm dropped); decisions 4 and 5 as written.
