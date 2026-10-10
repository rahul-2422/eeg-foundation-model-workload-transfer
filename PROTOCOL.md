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

---

## Pre-Phase-B computations

Both numbers referenced above (Sections 5 and 7) are now computed and filled in - see Sections 5
and 7. Run after Phase A closeout's two pre-checks finished, respecting the same 2-worker memory
ceiling (Section 6 above). `PROGRESS.md` has the corresponding entry.
