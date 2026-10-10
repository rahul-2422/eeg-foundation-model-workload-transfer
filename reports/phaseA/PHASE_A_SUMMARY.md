# Phase A summary

**Status:** Phase A closed out. Gate 1 PASS, Gate 2 FAIL (premise invalidated - see below).
**2026-10-10: I approved Option 1** (apply `PLAN_AMENDMENT_DRAFT.md`, with two wording
corrections, then start Phase B) after two pre-checks requested on review - see
`precheck_a_file_level.md` and `precheck_b_near_raw.md` (once run). Phase B's `PROTOCOL.md` is now
in progress.

## What was checked

| Step | What | Outcome |
|---|---|---|
| A0 | Setup: continuous-vs-epoched data, channel audit, condition mapping/epoch counts | Clean - no defect found (`reports/phaseA/A0_setup.md`, `channel_audit.md`) |
| A1 | Physiology sanity check: eyes-closed/eyes-open positive control, n-back/MATB power contrasts | **Gate 1: PASS.** Positive control clean (5/5 posterior channels, zero wrong-signed). MATB theta matches expected direction. n-back power null and MATB alpha reversal both reproduce Hinss et al. 2023's own technical validation exactly (B8) - not a defect. (`A1_physiology.md`, `A1_resting_state_control.md`, `A1_nback_matb_contrasts.md`, `A1_hinss_validation_repro.md`) |
| A2 | Reproduce Hinss et al.'s within-task classification result (Arm 1 FASTER, Arm 2 Hinss-matched; shuffled + blocked 5-fold) | **Gate 2: FAIL.** All 16 (arm x task x band x split) cells sit 8.8-31.2 points above target - Arm 2 (the arm Gate 2 judges) by 30.2-31.2 points uniformly, six times the +/-5-point tolerance. (`A2_hinss_repro.md`) |
| A2b | Diagnostics: epoch audit, feature ablation (scale vs. shape), harder splits (cross-session, LOSO) | P1 (global amplitude drives decoding): **not supported**, any of 16 cells. P2 (within-recording confound drives decoding): **strongly supported**, all 8/8 cells, 3-7x the >10-point threshold; two Arm 2 n-back cross-session cells at/below chance. (`A2b_diagnostics.md`) |
| A2c | Controls: class-order audit, file-identity control, below-chance sanity check, nuisance-variable check | All four corroborate the recording-identity explanation: order is pseudorandomized (rules out position confound); same-class-different-session is as discriminable as same-session-different-class; below-chance cells are real, not a bug (permutation null at chance); simple nuisance variables don't predict class. (`A2c_controls.md`) |
| Phase A closeout, Part 1 | Per-file modal-prediction-fraction check; file-level permutation-of-means comparison | See below |

**A3 decision table:** none of the pre-registered rows cleanly fit. The closest literal match
("Arm 1 and Arm 2 both fail" -> "broader front-end problem... do not start Phase B") does not fit
well against Gate 1 passing cleanly and the failure direction (uniformly far *above* target, not
at/below chance, in both arms). A new row is proposed (not applied) in
`reports/phaseA/PLAN_AMENDMENT_DRAFT.md`.

## Part 2's literal-threshold result for Arm 1 - stated as a miss

`A2c_controls.md` Part 2 (file-identity control): the pre-registered prediction was that if
same-class-different-session accuracy (b) is within 5 points of same-session-different-class
accuracy (a), class adds nothing beyond recording identity. **For Arm 2, this held in all 4 cells
(|b-a| = 0.05-2.20 points).** **For Arm 1, it did not** - |b-a| = 8.2-12.6 points in all 4 cells,
outside the 5-point bound. This is reported here as a literal miss, not rounded up to a pass: the
pre-registered numeric threshold was not met for Arm 1. The qualitative reading offered in
`A2c_controls.md` (that (b) exceeding (a) is the same *direction* of evidence, since (b) is never
lower than (a)) is an interpretation layered on top of the miss, not a substitute for it - stated
separately here so the literal result isn't obscured by that reading.

## What remains unexplained

1. **The Hinss et al. 65-69% target itself.** A2b/A2c explain why this project's within-session
   accuracy sits far above target (recording-identity confound) and show cross-session/LOSO
   accuracy collapses to near or below chance - but neither of those is a reproduction of
   Hinss et al.'s own number. What specific split design would land at ~65-69% (something between
   "trivial within-recording" and "collapses toward chance under subject/session-disjoint
   testing") is not known. Hinss et al.'s own paper does not state their exact CV split (B10's
   original hypothesis, never directly confirmed or refuted).
2. **The mechanism behind the recording-identity "fingerprint."** A2b Step 2 established it's
   covariance *shape*, not scale. A2c Part 4 ruled out simple per-file nuisance variables (epoch
   count, bad channels, ICA exclusions) as the explanation. What specific physical or
   instrumentation factor produces a consistent, highly separable, per-recording shape signature
   (electrode contact/impedance state at that sitting, reference drift, order-independent per-
   session equipment variation, or something else) is not identified - only that it exists and
   doesn't generalize across recordings.
3. **Arm 1 per-file nuisance variables.** A2c Part 4 could only check Arm 2 (bad-channel count,
   ICA-exclusion count) - Arm 1's saved pickles don't record this metadata
   (`scripts/a2_preprocess_arm1.py` doesn't save it), so whether Arm 1's version of the confound
   correlates with its own preprocessing choices (different bad-channel/bad-epoch counts from
   FASTER) is unchecked. Would need re-deriving this metadata from Arm 1's preprocessing, which
   wasn't done here (reusing existing output only, per this task's rules).

## Phase A closeout, Part 1 results

Full detail: `reports/phaseA/phase_a_closeout_part1.md`. Two results, covering all 8
(arm x task x band) cross-session cells:

- **Per-file modal-prediction fraction:** for Arm 2, 99%+ of held-out cross-session test files
  have 90%+ (median 100%) of their epochs assigned the *same* predicted label, correct or not -
  even though the model never saw that recording. A direct, file-level confirmation of the
  fingerprint mechanism A2b/A2c inferred indirectly. Arm 1 shows the same pattern, weaker (median
  80-84%).
- **File-level permutation comparison** (the actual sampling distribution of the 29-subject mean
  under 50 null repetitions, not the pooled individual-subject SD A2c Part 3 used - a materially
  tighter, more correct null): 6 of 8 cells show a small but statistically genuine *positive*
  residual signal that survives a session boundary (z=+2.2 to +9.9). **The 2 Arm 2 n-back cells
  are statistically significantly *below* the null** (z=-3.70/-2.94, 0th percentile) - a real,
  reliable negative-transfer effect, not merely an unremarkable low value as A2c's looser
  comparison characterized it.

## Pre-checks requested on review (2026-10-10, before Phase B)

On reviewing Option 1, I flagged that the closeout's own permutation null (and A2c Part 3's
earlier one) shuffled labels at the epoch level, not the file level - a real methodological gap
given everything else this project found about file-level structure. Two pre-checks were run
before applying the amendment or starting Phase B:

- **(a) Corrected permutation null** (full detail `precheck_a_file_level.md`): re-ran with
  file-level label permutation, file-level accuracy (majority vote per held-out file), and a
  subject-clustered bootstrap CI. **Confirms the original findings** - same sign pattern across
  all 8 cells, similar magnitudes. One change in precision: arm2/matb/theta is now the weakest of
  the six "positive" cells (bootstrap CI touches chance, z=1.89, below conventional significance) -
  reported as the most fragile finding, not dropped.
- **(b) Near-raw pipeline check** (no FASTER, no ICA - neither cleaning arm - on 10 subjects,
  full detail `precheck_b_near_raw.md`): same-class-different-session accuracy is 98.5-99.8% with
  *zero* cleaning applied - matching or exceeding both fully-cleaned arms. **The fingerprint is
  not introduced or amplified by either cleaning pipeline** - it is present in, or extremely
  close to, the raw per-recording signal itself. Narrows, without resolving, what produces it;
  rules out "an artifact of this project's specific cleaning choices" as the explanation.
