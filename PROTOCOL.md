# Evaluation Protocol — frozen (Phase B, day 1)

Written per execution plan v2 (`PLAN.md`) Section 5, with the additions I specified when approving
Phase A's closeout Option 1 (2026-10-10). Once committed, this is frozen - see Section 5's own
rule: any future change is a dated amendment, not a silent edit.

This protocol exists because Phase A found a recording-identity confound that inflates
within-session accuracy by ~30 points and collapses under any split crossing a recording boundary
(`reports/phaseA/PHASE_A_SUMMARY.md`, `PROGRESS.md`, Blocker B10). Every rule below that references
"the confound" is a direct response to that finding, not a generic best practice bolted on.

---

## 1. Unit of analysis

**The file/recording and the held-out subject - never the epoch.** Report per-subject AUC (macro
one-vs-rest, 3 classes) as the primary unit of aggregation. Epochs within a file are not
independent (Phase A closeout Part 1: 99%+ of a file's epochs get the same predicted label under
Arm 2, ~80% under Arm 1, regardless of correctness) - pooling them as if independent overstates
both effective sample size and statistical confidence. Any statistic computed by pooling epochs
across files without first collapsing to a per-file or per-subject number is not reported as a
headline result.

## 2. Splits

Subject-disjoint for every cross-subject and cross-dataset claim (unchanged from the original
Section 5 item 1 - White et al. 2023: k-fold overestimates by up to 25%, 7.9-12.1 points in the
controlled low-separability case; block-wise underestimates by up to about 11).

**Within-session accuracy may appear only as a labeled diagnostic, never as a headline result.**
Phase A found within-session accuracy inflated by a recording-identity confound specifically (not
merely epoch-level leakage in White et al.'s sense) - 30+ points above target, uniformly, and not
explained by the pipeline being broken. Any within-session number reported in this project from
here on is labeled "within-session (leakage-sensitive, see B10)" in the same table cell it
appears in, never presented unlabeled.

## 3. Protocol names

Unchanged from execution plan v2 (`PLAN.md`) Section 5 item 2 (adapted from Yang et al. 2026, Figure 1): P1
within-dataset LOSO zero-shot, P2 cross-dataset zero-shot (source only), P3 cross-dataset plus k
labeled target samples, P4 pooled training compared against target-only, P5 (optional) forgetting
measure.

## 4. P3 calibration design

Chronological prefix supports with later query trials (Tao and Chen 2026), compared against (a) a
population reference and (b) exchanged adapters (unchanged from Section 5 item 4).

**New constraint: support and query epochs for P3 must come from DIFFERENT sessions of the
held-out subject.** Same-file support and query share the recording fingerprint (A2c Part 2: a
pairwise file-identity control measured same-class-different-session accuracy at 97.6-99.9% across
every cell) - a within-file support/query split would let the model "recognize the file" rather
than use the k labeled samples as intended, silently inflating P3's apparent benefit. **For any
dataset with only one session available, the P3 result for that dataset is labeled "leaky by
design"** and is not used as supporting evidence for calibration benefit - rely on the population-
reference and exchanged-adapter controls instead for that dataset.

## 5. Negative control, mandatory

Shuffle class labels at the **block or recording** level (not epoch level), keep the split
identical, require near-chance accuracy (unchanged from Section 5 item 3 - White et al.: label-
randomized k-fold stayed above chance in 24/24 scenarios when leakage was present).

**Run now, on the plain baseline** (the MDM classifier used throughout Phase A), at the recording
level, LOSO split: **confirmed near chance.** File-level-permuted-label LOSO (10 reps, Arm 2, both
tasks, both bands), chance = 33.3% (3 classes): MATB theta 31.49% (+/-1.87 SD), MATB alpha 33.68%
(+/-3.05), n-back theta 33.25% (+/-1.66), n-back alpha 33.43% (+/-0.90). All four land within
noise of chance - the mechanism that would have caught Phase A's confound had it been run earlier
behaves as expected on the baseline it's about to be used to validate. Full detail:
`scripts/phase_b_baseline_loso.py`, raw results `reports/phaseA/phase_b_baseline_loso_raw.pkl`.

## 6. Tuning parity and selection

Unchanged (Section 5 item 5, Rule 6): same tuning budget for every method, recorded budget/search
space/seeds/selection rule, hyperparameters chosen on training-subject validation data only.

**Operational note (not a statistical rule, but affects reproducibility):** this machine's
established constraint, calibrated directly in A2b/A2c/Phase-A-closeout, is ~10GB RSS per
(arm/dataset x task) epoch load - cap any parallel computation for this protocol at 2 concurrent
workers. Documented here so a future run doesn't have to rediscover it via an OOM.

## 7. Statistics

Score **per held-out subject** (unchanged, Section 5 item 6). Primary metric: ROC-AUC (macro
one-vs-rest, 3 classes). Secondary: macro-F1, balanced accuracy. Paired Wilcoxon signed-rank
across subjects, Benjamini-Hochberg FDR over the pre-registered comparison family (Holm as
sensitivity), Cohen's d_z effect size. Report the AUC-versus-thresholded-metric gap explicitly
(Mubaroq et al. Table 10 precedent).

**Minimum detectable AUC difference for n=29 subjects**, computed from the plain baseline's
per-subject LOSO AUC spread: **~0.041-0.045 AUC points** (paired-comparison approximation, two-sided
alpha=0.05, power=0.80, paired t-test formula with t-quantiles at df=28: MDE = (t_a/2 + t_beta) *
SD / sqrt(29)). Per-cell: MATB theta SD=0.0830 -> MDE=0.0447; MATB alpha SD=0.0820 -> MDE=0.0442;
n-back theta SD=0.0760 -> MDE=0.0409; n-back alpha SD=0.0766 -> MDE=0.0413. **Caveat: this is an
approximation, not a real power calculation** - it substitutes the plain baseline's own
*between-subject* AUC spread for the *paired-difference* SD a real power calculation needs, because
no second method (FM or otherwise) has been run yet to measure actual paired differences. Once
Phase B runs its first FM comparison, replace this with the real paired-difference SD across
subjects. Use ~0.045 (the most conservative of the four cells) as the working threshold until
then: an FM-vs-baseline AUC difference smaller than that should not be read as a reliable effect
at n=29. Full detail: `scripts/phase_b_baseline_loso.py`, raw results
`reports/phaseA/phase_b_baseline_loso_raw.pkl`.

> **Amendment 2026-10-14 (my decision) - metric policy for Phase D/E, pre-registered before any
> foundation-model result.** Refines, does not contradict, this section's existing "Primary:
> ROC-AUC; Secondary: macro-F1, balanced accuracy" line: the three metrics are no longer treated
> as two equal-weight secondaries.
> - **Primary: AUC** (macro one-vs-rest for 3-class tasks) - unchanged.
> - **Secondary: balanced accuracy.**
> - **Reported, not primary: macro-F1 on the natural (unbalanced) class distribution** - demoted
>   below balanced accuracy specifically because it depends on class priors, which differ across
>   datasets/tasks/splits in this project (COG-BCI's harmonized binary label alone is ~26%/74%;
>   Stage 1b's binary extreme check already showed a ~0.25 point gap between natural-distribution
>   macro-F1 and a class-balanced-subsample macro-F1 on the identical classifier and predictions -
>   `STAGE1B_FIDELITY_AUDIT_prereg.md` Section 3 - direct evidence this metric moves with class
>   balance rather than discrimination alone). Still reported in every table (per Section 12's
>   "AUC-versus-thresholded-metric gap" rule, unchanged), just not used to rank methods.
> Applies to Phase D and Phase E. Does not retroactively reinterpret Stage 1/1b's own reported
> numbers (both macro-F1 and AUC are already reported there, per their own pre-registrations).

> **Correction 2026-10-14 (cont.; my decision) - two numeric errors in the amendment directly above,
> fixed without editing it.**
> 1. **The natural-vs-balanced macro-F1 gap is ~0.13, not ~0.25.** Re-checked directly against
>    `STAGE1B_FIDELITY_AUDIT_prereg.md` Section 3's own table: original-arm full-test macro-F1 =
>    0.5251 vs. class-balanced-subsample macro-F1 = 0.6573, gap = 0.1322 (faithful arm: 0.5103 vs.
>    0.6435, gap 0.1332 - consistent). The "~0.25" figure actually came from that table's
>    "F1-diff" column, which is full-test macro-F1 minus Stage 1's *target* tolerance of 0.770
>    (-0.2449) - a different quantity (distance from an external target, not the
>    natural-vs-balanced gap). The class-balance-dependence conclusion itself is unchanged (both
>    real gaps are sizeable), only the number cited for it was wrong.
> 2. **COG-BCI's harmonized binary "extreme" label is not ~26%/74%.** That figure
>    (execution plan v2 (`PLAN.md`) Section 6 item 1) is Mubaroq et al.'s own reported class balance for
>    *his* COG-BCI workload contrast - his paper does not state which resting condition(s) or which
>    two n-back/MATB levels feed it, so it need not match this project's own frozen construct
>    (Section 14 below: low = rest **eyes-open only**, high = MATB-difficult + 2-back pooled).
>    Computed directly from this project's frozen construct, all 29 subjects with complete
>    3-session data, from the actual preprocessed epoch counts (`GATE2P_DIR`,
>    `EXTREME_LABEL_TO_CLASS` in `scripts/stage1_classify_gate2p.py`): **2551 rest-eyes-open
>    epochs vs. 27659 MATB-difficult+2-back epochs - 8.44% vs. 91.56% (~1:11), not 26%/74%.**
>    `DATASET_CARDS.md`'s COG-BCI class-balance row is corrected to match. This sharpens Section
>    3's own finding: a classifier predicting ~35-37% class 0 is overcorrecting even further past
>    a true ~8% base rate than the ~26% figure suggested.

> **Amendment 2026-10-14 (cont.; my decision) - minimum detectable AUC difference recomputed from the
> faithful pipeline's MATB per-subject AUCs.** Section 7's original MDE (~0.041-0.045) used the
> Phase A plain baseline/Arm 2's LOSO spread, computed before any later method existed, with its
> own caveat that it should be replaced "once Phase B runs its first FM comparison" with a real
> method's spread. The front-end-decision amendment below adopts the faithful pipeline as the
> project's cross-dataset default, so its MATB per-subject spread is the more relevant figure to
> carry forward now - still not a true paired-difference SD (same approximation caveat as before:
> this substitutes one method's between-subject spread for the paired-difference SD a full power
> calculation needs, since no second method has been run against it yet).
>
> Faithful arm, MATB 3-class, full test (no epoch-count cap/subsampling), n=29 subjects, one AUC
> per subject:
>
> | View | Mean AUC | SD | MDE (n=29) |
> |---|---|---|---|
> | Spectral | 0.6424 | 0.1024 | 0.0552 |
> | Riemannian | 0.7304 | 0.0819 | 0.0442 |
> | CSP | 0.7126 | 0.0625 | 0.0337 |
>
> **Working threshold updated to 0.0552** (spectral, the most conservative of the three cells),
> replacing the previous ~0.045. An FM-vs-faithful-baseline AUC difference smaller than 0.0552 on
> MATB should not be read as a reliable effect at n=29 until a real paired-difference SD replaces
> this approximation. Full detail: `scripts/stage1_classify_gate2p.py`, raw results
> `reports/phaseB/stage1b_faithful_raw.pkl`.

## 8. Equal data budget for pooled training

Unchanged (Section 5 item 7): 100-epoch cap per subject for pooled training (Mubaroq et al.),
repeated over 3 independent subsamples, plus a full-data sensitivity run. `Interpretation` per the
original plan.

## 9. Efficiency metrics

Unchanged (Section 5 item 8, Kommineni et al. 2026): PE and SE ratios, reported with confidence
intervals as primary, ratios only where the denominator is clearly above chance.

## 10. Alignment units must contain all classes

**New rule.** Whatever unit defines a held-out split or a cross-dataset alignment (subject,
session, or an alignment unit) must include examples of every class being compared. A unit that
systematically misses a class confounds class with recording/unit identity by construction - A2c
Part 2 demonstrated this failure mode directly (same-class-different-session as discriminable as
same-session-different-class). Never align per file.

## 11. Task priority: n-back is pre-registered as secondary

**New rule.** For any headline FM-vs-task-specific comparison, MATB is the primary COG-BCI task;
n-back is secondary/exploratory. Pre-registered now, before any comparison runs, per Section 2
rule 3's selection-on-the-test-subjects concern (the same logic that already applies to
configuration choice applies to task choice). Basis: n-back showed the most severe cross-session
collapse of any task/arm combination in Phase A (two Arm 2 cells statistically significantly below
chance - Phase A closeout Part 1, z=-3.70/-2.94). **If all methods land within noise of chance for
a given task, report that plainly and do not rank methods on it.**

## 12. Reporting

Full per-subject distribution (median, IQR, mean, plot), the negative control, the shuffled-
versus-blocked gap, the within-session-versus-cross-session/LOSO gap (new, per Section 2 above),
the AUC-versus-F1 gap, and the Rule 7 FM specification table. **Label every table with its
construct** (D2: harmonized rest-vs-demanding contrast, or within-task graded contrast - never
leave the construct implicit).

## 13. Optional diagnostics for FM embeddings

Unchanged (Section 5 item 10): subject-identity erasure (Identity Trap/FMScope), and the untested
dataset/device-axis extension, labeled exploratory.

## 14. Harmonized labels (frozen 2026-10-14, Phase C, per execution plan v2 (`PLAN.md`) Section 6 item 3)

Per that section's own instruction ("freeze in `PROTOCOL.md` before looking at any cross-dataset
result"), frozen now, before any cross-dataset FM result:

- **Primary cross-dataset mapping ("extreme," binary):** rest vs. demanding task. COG-BCI: low =
  rest, high = MATB-difficult + 2-back pooled. Which resting condition counts as "low" is
  unstated by Mubaroq et al.; this project already made and used this call in Stage 1/1b
  (`STAGE1_GATE2P_prereg.md` Section 2) - **eyes-open** (`RS_Beg_EO`), chosen specifically to
  avoid the eyes-closed/eyes-open posterior-alpha effect (this project's own Gate 1 positive
  control, and Stage 1b's own positive control, AUC 0.9249) inflating the contrast for a reason
  unrelated to workload. Reused here, not re-litigated. STEW side: rest vs. SIMKAP
  multitasking - not yet checked against the actual STEW files (not downloaded; `DATASET_CARDS.md`).
- **Construct-clean within-task mappings (COG-BCI only):** 0-back vs. 2-back; MATB easy vs.
  difficult (middle level dropped, precedent: Zhou et al. 2022); plus a median/threshold split as
  a sensitivity check. Not yet run under these exact labels - frozen for when they are.
- **Labeling requirement (unchanged, Section 12):** every table states which of the two mappings
  above was used - never left implicit.
- Any ambiguity found while actually applying these (e.g., once STEW/Neuro2021 are downloaded and
  their own task/rest conditions have to be mapped onto "low"/"high") is logged to
  `PROGRESS.md`, not decided silently.

> **Amendment 2026-10-15 (my decision, Phase C): ds003838 labels - "within-task load contrast".**
> - **Construct:** memory vs passive listening of digit sequences (same auditory stimuli, eyes open: participants fixated a cross during
>   baseline, encoding and retention, per the data paper). Labeled **"within-task load contrast"** in every table; **kept separate
>   from the harmonized rest-vs-demanding label** of this section. The eyes-closed rest recording is not used.
> - **Primary label:** memory (class 1) vs listening (class 0), **pooled across the 5, 9 and 13-digit loads.** Each load is reported as a
>   secondary. 13 digits alone is not the primary label (overload: 3.57 of 13 digits recalled).
> - **Epochs:** 2 s epochs locked to digit onset during encoding (the inter-stimulus interval is 2 s) plus the first 2 s of retention.
>   Excluded: instruction cue, baseline, recall (speech occurs only in memory trials) and the inter-trial interval. The **same epoch
>   definition for both classes.**
> - **Use:** primary = within-dataset LOSO (the project's recording-fingerprint-free test: both classes share one recording). Cross-dataset
>   use with COG-BCI or STEW is a **secondary analysis with a construct mismatch, never pooled into the primary result.**
> - **Class prior 2:1: no test rebalancing.** AUC primary, balanced accuracy secondary (Section 7).
> - Pre-registered checks and preprocessing: `reports/phaseC/DS003838_PREREG.md`.

## 15. Primary front end for cross-dataset arms (approved 2026-10-14, Phase C)

Per `reports/phaseC/FRONT_END_DECISION_PROPOSAL.md` (full detail, including the side-by-side
Arm 2/Gate2P label-identity check) - approved by me with the three edits reflected below.

**Rule, decided by structure not by result:** STEW's native montage has only 14 channels, so the
14-channel faithful pipeline (full-montage ICA, `mne_icalabel` ICLabel-based component rejection,
projected to the 14 Emotiv channels only *after* cleaning - `scripts/stage1b_preprocess_faithful.py`)
is the default front end for cross-dataset arms, going forward from Phase C. This rests on channel
structure and fidelity to the stated spec only - **no result (e.g. Stage 1b's own MATB numbers) is
cited as supporting evidence**, to keep the choice decided before, not after, seeing which pipeline
scores higher on any cell (the same selection-on-the-test-subjects concern Section 6/Rule 6 already
guards against for hyperparameters).

**Per-dataset application:**
- **COG-BCI:** full-montage ICA + ICLabel, then project to 14 channels. Replaces Gate2P's original
  pipeline (14-channel-first, then ICA) as the default for *new* cross-dataset work - Gate2P's
  original-arm numbers stay on record as Stage 1's own result, not rerun or deleted.
- **STEW:** native 14 channels, no larger montage to clean on - frontal-correlation EOG-proxy ICA
  rejection + MAD bad-channel detection/interpolation (execution plan v2 (`PLAN.md`) Section 6 item 4;
  ICLabel is unreliable below ~20 channels).
- **Neuro2021:** contingent on its actual native channel count once downloaded - full-montage route
  if roughly >=20 channels, EOG-proxy route if close to 14. Open dependency, not yet resolved.

**Known confound, logged not fixed:** this rule gives COG-BCI and STEW *different* cleaning
methods by construction (ICLabel vs. EOG-proxy). Any cross-dataset comparison or transfer result
between them confounds "dataset" with "cleaning method" - name this explicitly in any writeup that
uses results produced under this rule.

**Pre-registered sensitivity arm (not primary):** EOG-proxy cleaning applied to COG-BCI's own
14-channel subset (same method built for STEW), to isolate how much of any COG-BCI/STEW difference
traces to the cleaning asymmetry above rather than the datasets themselves. Report labeled
"sensitivity: EOG-proxy on COG-BCI" - never merged into, or substituted for, primary COG-BCI
numbers, and never used to pick a cleaning method after the fact.

## 16. Datasets in scope (amendment 2026-10-15, Phase C)

- **Neuro2021 is dropped from the study** (`PROGRESS.md`, Blocker B12, my decision rule). The pre-registered duplicate check
  (`reports/phaseC/NEURO2021_DUPLICATE_CHECK.md`) matched its MATB recordings to the same-numbered COG-BCI participants'
  files (0.84-0.93 vs second-best about 0.05, threshold 0.245). The study uses **COG-BCI and STEW**: cross-dataset arms
  (P2, P4) are the two directed pairs between them. Section 15's Neuro2021 bullet is superseded (not edited above).
  No replacement dataset is added.
- **STEW "low" class confirmed eyes-open** (Lim et al. 2018, `PROGRESS.md`, Blocker B11), matching the frozen COG-BCI "low" class
  of Section 14; the STEW side of Section 14 is now checked against the primary paper and files. STEW's single session makes P3
  calibration on STEW "leaky by design" (Section 4), and its rest-then-SIMKAP design confounds class with recording identity and
  time on task: no within-subject STEW result is headlined.

## 17. Foundation-model input spec (amendment 2026-10-15, Phase C; approved by me with the corrections below)

Supersedes the draft in `reports/phaseC/FM_INPUT_SPEC_DRAFT.md`. Facts below are as I corrected them from each model's paper or
model card; Phase D (Gate 3P) checks every item against the released code and weights, and **any item the released code
contradicts is escalated, not silently adapted.**

**All four models**
- Our front end is 0.5-45 Hz at 128 Hz and has **no content above 45 Hz**. Upsampling to each model's 200 Hz does not restore it.
  STEW (128 Hz native) makes this unavoidable. Documented as a limitation of every FM result.
- Epochs stay at **2 s for all methods**. This is shorter than pretraining input lengths for the FMs; noted as a limitation.
- Normalization: **one primary scheme per model (its native one; REVE as below), plus one shared sensitivity check (per-epoch
  z-score) applied to every model.** Each scaling variant counts against the Rule 6 tuning budget (Section 6).
- my check of the published pretraining data lists: none of the four models lists COG-BCI, STEW or ds003838.

**REVE** (primary: REVE-Base, 69M parameters)
- Inputs must be at least 1 s and in whole seconds; patches are 1 s with 0.1 s overlap, so 2 s epochs work (the earlier "5 s
  mismatch" is withdrawn).
- Pretraining used 200 Hz, a 0.5-99.5 Hz band, z-scoring and clipping at 15 SD.
- Needs 3D electrode coordinates: use **one standard 10-05 template for both datasets**, not COG-BCI's measured positions.
- Normalization (Interpretation): z-score with **channel statistics fitted on the training fold only**, then clip at 15 SD. REVE
  z-scored per recording, but here each recording is one class, so per-recording statistics would erase class-level power differences.

**LaBraM**
- All 14 channel names exist in `standard_1020` in its `utils.py`, in uppercase.
- Preprocessing: 0.1-75 Hz band, 50 Hz notch, units of 0.1 mV; maximum 256 patches.
- Its own linear probe is far below fine-tuning on TUEV (0.35 vs 0.64 balanced accuracy): **report frozen and fine-tuned results separately.**

**CBraMod**
- 4.0M parameters per the paper (not about 5M).
- Pretrained only on 19 TUEG channels. 10 of our 14 have equivalents there (including T7, T8, P7, P8 under the old names T3, T4, T5, T6); AF3, AF4, FC5 and FC6 do not.
- Positional encoding is a convolution across the channel axis: **fix one topographic channel order for all datasets.**

**BIOT**
- Tokens are 1 s with 0.5 s overlap: 3 tokens per channel for a 2 s epoch. Scaling is per channel by the 95th percentile of absolute
  amplitude.
- Channel embeddings are a learned table and the released weights were trained on bipolar montages; no pretrained embedding matches
  our single-electrode channels. Kept, labeled **"channel-embedding mismatch"**. The checkpoint's channel count is checked in the code.

## 18. Detection thresholds for STEW (amendment 2026-10-15, Phase C)

Minimum detectable AUC difference recomputed for **n = 34** STEW subjects (paired approximation, alpha 0.05 two-sided, power 0.80,
t-quantiles at df = 33, t-sum 2.887; per-subject LOSO AUC SDs from the STEW anchor, full data, as in Section 7's COG-BCI procedure):
spectral 0.0558 (SD 0.1126), Riemannian 0.0928 (SD 0.1874), CSP 0.0676 (SD 0.1365), PSD+LR 0.0540 (SD 0.1091). **Working threshold for
STEW: 0.0928** (the most conservative view, same rule as COG-BCI's 0.0552), with the same approximation caveat (between-subject SD
stands in for the paired-difference SD). No re-tuning. Possible selection effect: the 34 retained subjects (vs Mubaroq's 47) are the
subset that survived our quality control, which may lie behind part of the above-target spectral result (`STEW_ANCHOR_prereg.md`).

> **Correction 2026-10-18 (my decision, Phase D) - CBraMod parameter count.** Section 17 says CBraMod has 4.0M parameters "per the paper". **As released it has 4.92M (4,924,000):
> the paper reports 4.0M.** Verified: the checkpoint used is the authors' own release (`weighting666/CBraMod`, file `pretrained_weights.pth`, sha256
> `0792cb808c14e6b7a2bb2ce1dff379bc47bc54c49a779825bdfeb33bf8157178`, linked from the authors' GitHub README); braindecode's `cbramod-pretrained` weights (sha256 of
> `model.safetensors` `a939ace9aa1e229f08391ad8bb2d197b507ae2c519a50addf087f0151b2df5c3`) have the identical key set and every one of the 211 tensors is bit-identical (max absolute
> difference 0.0); the weights load into the adapter's model with no missing and no unexpected keys. Per-module counts: 12 encoder layers x 0.4026M = 4.831M (criss-cross
> attention 0.970M, feed-forward 3.852M, norms 0.010M), patch embedding 0.052M, reconstruction head 0.040M. No module or whole number of layers equals the 0.92M gap; how the
> paper counted its 4.0M is not established (`PROGRESS.md`, Blocker B13). Nothing else in Section 17 changes.

---

## Pre-Phase-B computations

Both numbers referenced above (Sections 5 and 7) are now computed and filled in - see Sections 5
and 7. Run after Phase A closeout's two pre-checks finished, respecting the same 2-worker memory
ceiling (Section 6 above). `PROGRESS.md` has the corresponding entry.
