# Phase E pre-registration (DRAFT, awaiting my approval). Written 2026-10-18. Nothing in this document has been run.

Scope: the comparison of frozen and fine-tuned foundation-model (FM) representations against task-specific methods on COG-BCI, STEW and ds003838, under `PROTOCOL.md` (Sections 1-18) and
execution plan v2 (`PLAN.md`) Section 8. Once approved this file is frozen; later changes are dated amendments. Items marked `Interpretation` are judgment calls listed for my review in Section 10.
Nothing here uses Gate 3P results to choose a setting; where Gate 3P numbers appear (Section 7 minimum detectable differences, Section 9 compute) they are used only as planning inputs, as stated.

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
| CORAL, DANN | A1 | as the base network | they need a trainable network; see decision 3 in Section 10 |
| MSDG-FT-inspired multi-source fine-tuning | A0/A2 | learning rate | labeled "inspired by", not a reproduction |
All methods listed in execution plan v2 (`PLAN.md`) Section 8 are included except the small supervised nets (EEGNet, EEGNeX, EEG Conformer), which you did not list; whether to add them (and so give CORAL/DANN a vehicle) is decision 3.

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
The released REVE weights also contain a pretrained attention-pooling query; using it would need an adapter change and is not part of this plan unless you approve it (decision 2).

## 5. Protocols
- **P1 within-dataset LOSO, A0.** Cells C3, C4, D1, D2. Training subjects capped at 100 stratified epochs each (Sec. 8), held-out subject uncapped.
- **P2 cross-dataset, source only, A0**, plus the A1 variants (Euclidean alignment per subject; Riemannian re-centering as a probe-only ablation). Cells C1, C2 (primary) and S1-S4 (secondary). The target is scored per subject.
- **P3 cross-dataset (or within-dataset) plus k labeled target samples, A2.**
  - **k grid (labeled epochs per class):** k in {0, 5, 10, 20, 50} (k = 0 is the population reference). Class-balanced; a 3-class cell uses k per class.
  - **Support and query come from different sessions, which is possible for COG-BCI targets only** (3 sessions). Primary split: support = chronological prefix (the first k epochs per class, in recording order) pooled over the held-out subject's sessions 1-2; query = all epochs of session 3. Secondary: support = session 1 prefix, query = session 2 (rest has 30 epochs per session, so k = 50 is not available there and is omitted).
  - Every P3 result is reported next to (a) the **population reference** (k = 0), (b) **exchanged adapters** (another subject's support set applied to this subject) and (c) a **target-only model** trained on the same k samples.
  - **P3 on STEW and ds003838 is labeled "leaky by design"** (one session each: support and query share a recording; `PROTOCOL.md` Sec. 4); it is not used as supporting evidence for calibration benefit, only the population-reference and exchanged-adapter controls are.
- **P4 pooled training, A2 for the target part:** source subjects + the target dataset's training subjects, tested on held-out target subjects, always against a target-only model. 100-epoch cap per subject, 3 independent subsamples, plus a full-data sensitivity run (Sec. 8).
- P5 (forgetting measure): not run.

## 6. Negative control redesign (replaces the Gate 3P control, which was left unchanged there)
- **Balanced flips.** For the binary cells (C1, C2, D1, D2): in each repetition exactly floor(n/2) of the n subjects (chosen at random) have their two class labels swapped for all their epochs, applied to training and test labels. For the 3-class cell C3 and for C4 (one recording holds both classes), labels are permuted **within each subject** at the recording or block level, preserving class counts (as T4 did), so every repetition is internally balanced.
- **At least 20 repetitions per cell**, for the pretrained arm under the primary setting (embeddings cached; only the probe is retrained).
- **Criterion (Interpretation): |mean of the repetition means - 0.5| <= 0.03.**
- Report **how many cells cross the criterion across the whole family** of cells, and the per-cell repetition SD. A crossing is reported, not tuned away; with about 100 cells an expected few crossings by chance are stated up front, the diagnostic null of Gate 3P (single-repetition SD 0.03-0.05 under independent flips) being the planning reference.

## 7. Statistics
- **Metrics:** per-held-out-subject ROC-AUC (macro one-vs-rest for C3) primary; balanced accuracy secondary; macro-F1 on the natural distribution reported, not primary (`PROTOCOL.md` Sec. 7 amendment). Report the AUC-versus-thresholded-metric gap and a threshold-recalibration analysis for cross-dataset cells.
- **Minimum detectable difference (replaces the Sec. 7 stand-in).** For every comparison, MDE = (t_{alpha/2} + t_beta) x SD_d / sqrt(n), with SD_d the SD of **that comparison's real paired per-subject differences** (alpha 0.05 two-sided, power 0.80, df = n - 1), reported next to the comparison. Planning values from the real paired per-subject differences in Gate 3P (frozen probes, primary settings of Section 4, seed-averaged AUC; `reports/phaseD/paired_mde_from_gate3p.json`):

| Task (n) | Pretrained - random-init MDE | FM - FM MDE | FM - classical spectral MDE | Largest |
|---|---|---|---|---|
| T1 COG-BCI MATB (29) | 0.009-0.027 | 0.019-0.031 | 0.044-0.055 | 0.055 (stand-in was 0.0552) |
| T2 STEW (34) | 0.035-0.077 | 0.040-0.074 | 0.040-0.064 | 0.077 (stand-in 0.0928) |
| T3 COG-BCI extreme (29) | 0.020-0.048 | 0.027-0.057 | 0.040-0.052 | 0.057 (stand-in 0.0552) |
| T4 ds003838 (65) | 0.005-0.011 | 0.009-0.014 | n/a (per-subject classical AUCs not stored) | 0.014 (stand-in 0.0161) |
  These are planning values for A0 within-dataset probes; cross-dataset cells and other access levels are recomputed from their own paired differences. Methods are ranked only where a difference exceeds the MDE of that comparison; below it the result is "indistinguishable".
- **Seeds:** 3 for frozen probes (accepted deviation recorded in the Gate 3P verdict), **5 for fine-tuning** (cap draw, probe or head, LoRA/fine-tune initialization, random-init weights).
- **Tuning parity (Rule 6).** Every tunable method gets the same budget: **4 configurations**, selected on a subject-disjoint validation split of the training subjects (20% of training subjects, fixed seed), never on test data, with the search space, seeds and selection rule recorded per method. Search spaces (Interpretation): probes and SVM/LR classical views C in {0.01, 0.1, 1, 10}; fine-tuning and LoRA learning rate in {1e-5, 5e-5, 2e-4, 1e-3} (ranges from Kommineni et al.); alignment and CSP are untuned. Where a method has no tunable parameter this is stated, not padded.
- **BH-FDR** (Holm as sensitivity) over the declared families below; paired Wilcoxon signed-rank across subjects; Cohen's d_z. A family contains one access level and one construct.
  - F1 (A0, cells C1 and C2): FM primary pretrained vs its random-init control (4 FMs x 2 cells = 8); each FM vs the classical view chosen by the validation-selection rule (8); FM vs FM pairs (6 x 2 = 12). 28 comparisons.
  - F2 (A0, P1 cells C3, C4, D1, D2): the same three comparison types, 4 x (4 + 4 + 6) = 56 comparisons.
  - F3 (A1): alignment vs no alignment for the best probe of each FM and each classical view, cells C1 and C2.
  - F4 (A2, label-efficiency, COG-BCI targets): AUC at k = 20 and k = 50 minus AUC at k = 0, each FM and its random-init control, against the population reference and exchanged adapters.
  - F5 (fine-tuning, only if run): fine-tuned vs frozen for each FM and the random-init control (A0).
  - S-family (secondary, construct-mismatched): reported descriptively with FDR inside its own family, never merged.
- **Efficiency ratios** (PE, SE; Kommineni et al.): differences with confidence intervals are primary; ratios only where the denominator is clearly above chance.

## 8. Stated limitations (carried into every writeup)
- **Time-on-task confound in STEW** (rest always first; high class = the last 3 minutes of an 18-minute fixed-order task; all male); it cannot be tested within STEW. The COG-BCI time-on-session control did not show it driving the extreme classifier (End_EO minus Beg_EO "high" rate +0.010, p = 0.80) but showed a weak time-in-session signal (AUC 0.587). **Only 34 STEW subjects** survive the 30% retention rule (Mubaroq et al.: 47).
- **The 14-channel set has no midline electrode** (no Fz/FCz region), and **every FM sees a 0.5-45 Hz front end**: upsampling to 200 Hz does not restore content above 45 Hz, and 2 s epochs are shorter than the models' pretraining inputs. The ds003838 theta effect (full montage) is the example; the 14- versus 63-channel exploratory check is labeled exploratory.
- **BIOT's channel-embedding mismatch:** its released embeddings were trained on bipolar montages and none matches our single-electrode channels; Gate 3P found no pretraining benefit in 7 of 8 BIOT cells, consistent with this.
- Gate 3P exceptions carried forward: CBraMod 4.92M parameters (paper 4.0M, B13); 3 seeds for frozen probes; the independent-flip control was noisier than designed (hence Section 6).
- STEW and COG-BCI differ in cleaning method (ICLabel vs EOG-proxy, `PROTOCOL.md` Sec. 15 confound); the EOG-proxy-on-COG-BCI sensitivity arm is pre-registered there and is **not primary**.
- COG-BCI class = recording; Neuro2021 is a COG-BCI duplicate and was dropped.

## 9. Compute plan (estimates from measured throughput; nothing run)
Measured: embedding per epoch CPU / GPU fp32: LaBraM 1.48 / 0.25 ms, CBraMod 1.08 / 0.18, BIOT 1.05 / 0.23, REVE 10.3 / 0.77. Gate 3P (3 seeds, pretrained + random-init, two poolings, two schemes, four tasks) took 43.2 h CPU wall-clock in total (REVE 30.4 h, of which the T4 REVE runs alone took 15.1 h; LaBraM 2.2 h, CBraMod 3.3 h, BIOT 7.3 h).

| Stage | Runs per model | Cost on CPU | Expected cost with the GPU |
|---|---|---|---|
| E1 frozen probes, all cells, both poolings, both schemes (3 seeds x pretrained/random-init) | 12 probe-sets per cell per model; 7 cells (C1-C4, D1, D2 + S1-S4 as cross-dataset passes) | about 43 h for the comparable Gate 3P sweep; REVE embeddings alone 5.2M epoch-forwards (about 15 h) | embedding drops to about 1.1 h for REVE and minutes for the other three; the **logistic-regression probes then dominate (about 15-20 h)**. A validated GPU logistic regression is allowed only if it reproduces the sklearn AUCs within 0.002 on a pilot; otherwise the probes stay on CPU, 2 workers |
| E1b negative controls (>= 20 balanced repetitions per cell, cached embeddings) | 20+ probe retrains per cell per model | about 2-4 h | about 2-4 h (probe-bound) |
| E2 P3 label-efficiency (COG-BCI targets), k in {0,5,10,20,50}, 5 grid points x controls | 3 x 5 x 2 (pretrained/random) x 3 seeds x 29 subjects probe fits per FM per cell | about 6-10 h | about 3-5 h |
| E3 fine-tuning and LoRA (condition in Section 3), cells C1, C2, C3 only, 5 seeds, pretrained + random-init, 4-config tuning on one seed | per FM: 2 modes x 2 inits x 5 seeds x (2 cross-dataset trainings + 29 LOSO folds) = 620 fits | about 13x slower than GPU (not planned) | REVE about 130 s per fit, others about 35 s: about 22 GPU-h for REVE + about 18 GPU-h for the other three, plus tuning (about +25%): **about 50 GPU-h** |
| Classical views, alignment, ERM, CORAL/DANN | minutes to a few hours each | a few CPU-h | CPU |
Rules: respect the 2-worker memory cap (store is memory-mapped float32); the GPU is used for embedding and fine-tuning, the sklearn probes on CPU unless validated as above; if a measured run time exceeds 2x its estimate, stop and re-plan with you rather than trimming silently.

## 10. Decisions requested (approval of this file is the stop point)
1. Approve Sections 1-9 as the frozen Phase E design (or return amendments).
2. **REVE primary pooling:** the rule gives flatten (braindecode default); the pretrained attention-pooling query that ships with the weights is a possible alternative that needs an adapter change. Keep flatten?
3. **Small supervised nets (EEGNet, EEGNeX, EEG Conformer):** named in the plan but not in your list; CORAL and DANN need a trainable network (the plan's vehicle is a 3.8k-parameter EEGNet). Add EEGNet (and DANN/CORAL on it), or drop CORAL/DANN?
4. **Search spaces and the 4-configuration budget** (Section 7) are judgment calls; they can be raised for a larger parity budget (it multiplies E3 cost).
5. **Balanced-flip criterion 0.03** is yours; with about 100 cells some crossings are expected by chance, and the plan reports their number rather than gating on zero.
Consistency check with your readings: nothing in Sections 1-9 contradicts the Gate 3P verdict, the CBraMod correction or the time-on-session conclusion.
