# Stage 1 pre-registration — Gate 2P, cross-subject front-end anchor

**Written before running any Stage 1 computation**, per my standing rule ("write predictions
and thresholds BEFORE computing"). Nothing below is adjusted after seeing a result; the results
(when computed) go in a separate section appended to this file, clearly marked, or in a companion
results file - never edited into this section.

**Goal:** Gate 2 (execution plan v2 (`PLAN.md`) A2, within-session reproduction of Hinss et al. 2023) was
invalidated by the recording-identity confound (2026-10-10 amendment) - it tested the wrong
regime (within-session). Gate 2P tests the right one: does this project's front end, under a
genuinely cross-subject (LOSO) evaluation, reproduce a *published cross-subject* result on the
same dataset? Source: Mubaroq et al. 2026 (IASC 41), Table 1.

---

## 1. Preprocessing spec, and every choice not stated in the paper

| Item | Spec | Status |
|---|---|---|
| Channels | 14 Emotiv-headset names: AF3, F7, F3, FC5, T7, P7, O1, O2, P8, T8, FC6, F4, F8, AF4 | Stated. All 14 confirmed present in COG-BCI's montage under these exact names (`channel_audit.md`) |
| Epoch length | 2 s | Stated |
| Target sample rate | 128 Hz | Stated. Raw COG-BCI is 500 Hz (verified this session) - resample after filtering, so the 45 Hz low-pass is comfortably below the 64 Hz post-resample Nyquist |
| Filtering | Notch + 0.5-45 Hz band-pass | Stated. FIR, MNE defaults (consistent with this project's existing filter calls elsewhere, none of which override `method`) |
| Reference | Average | Stated |
| Cleaning | ICA with ICLabel | Stated. Exact exclusion labels/threshold: reusing Arm 2's own choice (`eye blink`, `muscle artifact`, `heart beat`, probability > 0.90) - **not from Mubaroq's paper** (unstated there), but a existing, already-logged project choice (`PROGRESS.md`, `a2_preprocess_arm2.py`), reused rather than inventing a second placeholder. Logged as `Interpretation`, not Mubaroq's stated criterion. |
| ICA channel count | Fit on the 14 channels directly (not a larger montage then subset) | `Interpretation`. Mubaroq's actual acquisition device (Emotiv EPOC) only has 14 channels - picking COG-BCI's 14 matching channels *before* ICA reproduces that constraint, rather than running ICA on COG-BCI's full ~62-channel montage and subsetting after (which Arm 2 does, but Arm 2 is reproducing Hinss et al., who used a full research-grade cap, not Emotiv). `n_components = 13` (14 - 1, full-rank average reference, same pattern as Arm 2). |
| ICA vs. ICLabel's own documented prerequisite | **Flagged tension, not resolved, not deviated from.** ICLabel's documentation recommends fitting ICA on 1-100 Hz bandpassed data (this project's Arm 2 already follows that). Mubaroq's own stated spec here is 0.5-45 Hz **before** ICA - narrower than ICLabel's training-matched range. Following Mubaroq's literal stated spec (reproducing *their* pipeline, not optimizing ICLabel) - this may make ICLabel's component labeling less reliable than in Arm 2, which is a property of what's being reproduced, not a bug in this project's implementation. |
| Order: average reference vs. ICA | Average reference applied **before** ICA fit, regardless of the order the two phrases appear in Mubaroq's sentence - ICLabel requires the data already be average-referenced when ICA is fit (same requirement Arm 2 already encodes). `Interpretation` on ordering, not a deviation from any explicit instruction. |
| Bad-channel interpolation | **Not applied.** Not part of Mubaroq's stated spec (unlike Arm 2's Hinss-specific 2SD placeholder) - adding it would be an uninstructed addition, not a reproduction choice. |
| 100-epoch cap | Unstated whether Table 1 used it. **Run both**: capped (100 epochs per *training* subject, stratified across classes, 3 independent subsamples, averaged) and full-data (sensitivity). Held-out test subject's epochs are never capped (matches `PROTOCOL.md` Section 8's existing rule, already frozen, applied here rather than re-litigated). |

## 2. The three views, and the binary "extreme" check

All three primary views operate on the full 0.5-45 Hz broadband signal (not re-filtered per band at
view time) - Mubaroq's Table 1 reports **one number per task per view**, not per-band numbers, so
there is no separate theta/alpha split the way Hinss et al.'s reproduction needed.

| View | Features | Classifier | Unstated choices (`Interpretation`/`UNVERIFIED`) |
|---|---|---|---|
| (i) Spectral | 70 relative log band-power features: 5 classic bands (delta 0.5-4, theta 4-8, alpha 8-13, beta 13-30, gamma 30-45 Hz - standard clinical edges, **UNVERIFIED** against Mubaroq's own unstated edges) x 14 channels. "Relative" = each band's Welch power divided by the total power summed over all 5 bands for that channel-epoch, then natural log (+1e-12 floor to avoid log(0)). | RBF-SVM, `probability=True` for AUC. `C=1.0`, `gamma='scale'` (sklearn defaults - C/gamma not stated in the paper) | Band edges, Welch window (reusing this project's existing 1 s Hann / 50% overlap convention from `psd_features.py`, not Mubaroq-specific), SVM C/gamma |
| (ii) Riemannian | OAS covariance (14x14, broadband epoch) -> tangent space (at the Riemannian mean) | Logistic regression, sklearn defaults (`C=1.0`, L2, `max_iter=2000` for convergence - iteration cap is a robustness choice, not a tuning choice) | Regularization strength |
| (iii) CSP | `mne.decoding.CSP`, `n_components=6` (`Interpretation` - not stated; 14 channels, kept well under full rank), `log=True` | LDA, sklearn default solver (`svd`, no shrinkage) | Number of CSP components |
| Binary "extreme" (secondary target) | Same 70-feature spectral view as (i), on **rest (label 0) vs. pooled MATB-difficult + n-back 2-back (label 1)** - Mubaroq's own "extreme" construct (`PLAN.md` D2: "low = rest, high = MATB difficult plus 2-back"). Rest condition: `RS_Beg_EO` (eyes-open, start of session). **`Interpretation`, flagged UNVERIFIED**: the paper doesn't state which resting condition is "low" - eyes-open is chosen specifically *to avoid* the posterior-alpha eyes-closed/eyes-open effect (this project's own Gate 1 positive control) inflating the binary separation for a reason unrelated to workload. Using eyes-closed instead would be expected to make this *easier*, not harder - so this choice is conservative, not one that helps hit the target. | Logistic regression, `class_weight='balanced'` (rest has far fewer natural epochs than the pooled high-workload class - roughly 90 vs. ~1000 per subject, a measured ~1:11 imbalance, confirmed from raw recording durations before running anything) | Which resting condition; class-balancing |

**MOABB-style LOSO**: implemented via this project's own existing hand-rolled LOSO harness (train
pooled on 28 subjects, test the held-out subject - same mechanism as `a2b_harder_splits.py` /
`phase_b_baseline_loso.py`), not the `moabb` package itself. Functionally equivalent to standard
LOSO; not adding `moabb` as a new dependency for what the existing harness already does (per
PLAN.md's hardware/environment pragmatism and this project's general preference against
unneeded dependencies).

## 3. Targets and pre-registered tolerance

| Task | View | Target AUC (Mubaroq Table 1) |
|---|---|---|
| n-back (3-class) | Spectral | 0.651 |
| n-back (3-class) | Riemannian | 0.633 |
| n-back (3-class) | CSP | 0.634 |
| MATB (3-class) | Spectral | 0.702 |
| MATB (3-class) | Riemannian | 0.761 |
| MATB (3-class) | CSP | 0.733 |
| Extreme (binary) | Spectral + LR | macro-F1 0.770 |

**Tolerance (`Interpretation`, written before running):**
- **Primary gate:** Spectral and Riemannian views, both tasks (4 cells) - AUC within **0.045** of
  target.
- **CSP is secondary/advisory** - reported, not gating, since it has the most unstated
  hyperparameters (component count) of the three views.
- **Extreme binary:** macro-F1 within **0.07** of 0.770.
- Capped and full-data variants are **both** reported; the pre-registered reading below applies
  per-variant, not only to whichever lands closer to target.

## 4. Pre-registered readings (decided now, not after seeing results)

- **Within tolerance (spectral + Riemannian, both tasks):** front end validated in the
  cross-subject regime. Gate 2P: **PASS**.
- **Below tolerance:** inspect label construct, class balance, epoch sampling, and preprocessing
  differences vs. Mubaroq (band edges, ICA-before-narrowband tension, resting-condition choice)
  before concluding anything about the front end itself. Compare Arm 1, Arm 2, and the near-raw
  pipeline (already-computed LOSO/negative-control numbers from `phase_b_baseline_loso_raw.pkl`
  are a useful reference point, not a substitute - those used 10 Hinss channels/5 s epochs/250 Hz,
  not this spec). **Do not tune preprocessing or hyperparameters to close the gap** - a below-
  tolerance result is reported as found, not iterated against.
- **Above tolerance (AUC higher than target + 0.045):** suspect leakage first, not a better
  pipeline. Re-check subject-disjointness end to end, including any inner CV used for
  convergence/early-stopping (none is used in the three views above, but checked explicitly if this
  reading is reached). Re-run the recording-level negative control (Section 5 mechanism,
  `PROTOCOL.md`) on this exact Gate2P pipeline before accepting the number.
- **Mixed (some cells pass, some fail):** report per cell plainly - no averaging across cells to
  manufacture an overall pass, no selective emphasis on the cells that happen to land closer.

## 5. Escalation conditions (not elapsed time)

Per my standing instruction: escalate immediately on any gate result, a negative control
clearly above chance, anything requiring a change to frozen text (`PROTOCOL.md`), unobtainable or
unusable data, a result contradicting a pre-registered reading above, or any choice between
options that changes the claim. Stage 1 exits with a results table, the reading, and a
`PROGRESS.md` entry - then **stops for my decision**, since the gate outcome is my call per the task
instructions.

---

*(Results appended below once computed - see "Stage 1 results" section, added in a later commit,
never edited into the sections above.)*

---

## Stage 1 results (computed 2026-10-12)

LOSO over 29 subjects, both capped (100 epochs/training-subject, 3 subsamples -> n=87 rows) and
full-data (n=29 rows) variants. All numbers below are the actual output of
`scripts/stage1_classify_gate2p.py` against `data/cogbci/stage1_gate2p_2s/` - no hyperparameter or
preprocessing change was made after seeing them.

### Primary gate: spectral + Riemannian, both tasks

| Task | View | Variant | Mean AUC (±SD) | Target | Diff | Within 0.045? |
|---|---|---|---|---|---|---|
| n-back | Spectral | full | 0.5715 (±0.0897) | 0.651 | -0.0795 | **NO** |
| n-back | Spectral | capped | 0.5774 (±0.0678) | 0.651 | -0.0736 | **NO** |
| n-back | Riemannian | full | 0.5465 (±0.1195) | 0.633 | -0.0865 | **NO** |
| n-back | Riemannian | capped | 0.5437 (±0.1193) | 0.633 | -0.0893 | **NO** |
| MATB | Spectral | full | 0.6873 (±0.0675) | 0.702 | -0.0147 | **YES** |
| MATB | Spectral | capped | 0.6839 (±0.0591) | 0.702 | -0.0181 | **YES** |
| MATB | Riemannian | full | 0.6544 (±0.0902) | 0.761 | -0.1066 | **NO** |
| MATB | Riemannian | capped | 0.6465 (±0.0886) | 0.761 | -0.1145 | **NO** |

6 of 8 primary cells miss tolerance (all below target, none above); 2 of 8 (MATB spectral, both
variants) land within tolerance.

### Secondary/advisory: CSP

| Task | Variant | Mean AUC (±SD) | Target | Diff | Within 0.045? |
|---|---|---|---|---|---|
| n-back | full | 0.5165 (±0.0573) | 0.634 | -0.1175 | NO |
| n-back | capped | 0.5186 (±0.0779) | 0.634 | -0.1154 | NO |
| MATB | full | 0.7009 (±0.0625) | 0.733 | -0.0321 | YES |
| MATB | capped | 0.7012 (±0.0531) | 0.733 | -0.0318 | YES |

CSP tracks the same pattern as the primary views (MATB closer to target, n-back further) -
advisory only, not gating, per the prereg.

### Binary "extreme" check (rest_eo vs. pooled MATB-difficult + n-back 2-back)

| Variant | Mean macro-F1 (±SD) | Target | Diff | Within 0.07? |
|---|---|---|---|---|
| full | 0.5251 (±0.0654) | 0.770 | -0.2449 | **NO** |
| capped | 0.5225 (±0.0648) | 0.770 | -0.2475 | **NO** |

Both variants miss by a wide margin (~0.245), far outside the 0.07 tolerance - the largest gap of
any cell in this gate.

### Reading applied

No cell lands above target + 0.045 (or +0.07 for the binary check) - the "above tolerance"
(leakage-suspect) reading does not apply to any cell; no re-check of subject-disjointness or
negative-control rerun is triggered by this result.

Not every cell lands within tolerance either (MATB spectral does; n-back spectral/Riemannian,
MATB Riemannian, CSP n-back, and the binary check do not). Per the pre-registered **mixed**
reading: **report per cell, no averaging across cells to manufacture an overall pass, no
selective emphasis on the cells that happen to land closer.** That is what the two tables above
do. Taken cell-by-cell against the pre-registered individual readings:
- MATB spectral (full + capped): **within tolerance** -> front end validated in the cross-subject
  regime, for this one cell.
- n-back spectral, n-back Riemannian, MATB Riemannian (all variants), CSP n-back, and the binary
  extreme check: **below tolerance** -> per the pre-registered "below" reading, this is reported
  as found. **No preprocessing or hyperparameter change was made, or will be made, to close this
  gap** - the below-reading's own next step (inspecting label construct, class balance, epoch
  sampling, and preprocessing differences vs. Mubaroq, and comparing against Arm 1/Arm 2/near-raw
  as a reference point) is logged here as a candidate next step, not performed in this pass,
  since Stage 1's own exit instruction is to report the table and reading and stop for my
  decision on gate outcome.

**Gate 2P: MIXED.** Overall assessment is my call per the task instructions, not decided
here.

### Escalation

Per the standing escalation rule ("ESCALATE immediately on: any gate result..."), this result is
being escalated now via this document plus the `PROGRESS.md` entry and direct report to me -
not iterated on further.

---

## Addendum 2026-10-14 — Gate 2P accepted (MIXED), with documented discrepancies

**Decision (my decision):** Gate 2P's MIXED outcome is accepted as the final recorded status. This
stands after Stage 1b's fidelity audit (`STAGE1B_FIDELITY_AUDIT_prereg.md`), which checked whether
the misses below were a pipeline-reproduction artifact rather than a genuine front-end/task limit,
and found the fidelity fixes did not uniformly close them (full detail, per-cell numbers, and the
applied reading are in that document's "Stage 1b results" section).

**Open discrepancies, carried forward as documented and accepted (not re-litigated):**
- **n-back, all three views (Spectral, Riemannian, CSP), both full and capped variants** - below
  the pre-registered 0.045 AUC tolerance in both the original Gate2P arm and the Stage 1b faithful
  arm. Stage 1b's fidelity fixes left every n-back cell below tolerance, with small and
  inconsistent-sign deltas - not resolved by the fidelity audit.
- **Binary extreme check (rest vs. pooled MATB-difficult + n-back 2-back), full-test macro-F1,
  both variants** - below the pre-registered 0.07 tolerance by the widest margin of any cell in
  either arm (~0.25-0.26 gap vs. target 0.770), in both the original and faithful arms.

**Standing rule from here on:** no further attempts to reproduce Mubaroq et al.'s numbers on these
specific cells, and no tuning toward them. They are reported as found and accepted as the
project's own result on this front end/task combination, not treated as a bug to keep chasing.
Any future work that touches n-back or the binary extreme construct inherits this status rather
than re-opening it.

This addendum does not reopen or edit the "Stage 1 results" section above (per this document's own
convention - results sections are never edited once appended) or `STAGE1B_FIDELITY_AUDIT_prereg.md`;
it records my acceptance decision on top of what both documents already report.
