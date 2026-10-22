# Escalation: negative-control crossings (2026-10-21). The frozen rule fired: 2 crossings out of 98 cells. Nothing was changed.

Rule (`PHASE_E_prereg.md` Sections 6 and 10, `PHASE_E_implementation_notes.md` item 11): descriptive criterion |mean of repetition means - 0.5| <= 0.03 with >= 20 balanced-flip repetitions; 2 or more crossings across the 98 cells escalates, and the report then lists each crossing cell's per-repetition values, SD and flip counts per dataset, and stops. No p-values or percentiles are computed from balanced flips.
All 98 control units are present (40 FM, 44 classical/A1, 14 EEGNet); 0 non-converged fits, 0 retries.

**Crossing 1: D2 (STEW rest vs SIMKAP, within-dataset), spectral view (RBF-SVM).** Mean 0.4666 (|mean - 0.5| = 0.0334), repetition SD 0.0503, min 0.352, max 0.541.
Per-repetition subject-mean AUC (20): 0.485, 0.490, 0.480, 0.430, 0.521, 0.393, 0.438, 0.496, 0.477, 0.454, 0.432, 0.421, 0.407, 0.516, 0.352, 0.512, 0.455, 0.541, 0.522, 0.512.
Flip counts per dataset: STEW 17 of 34 subjects flipped in every repetition (balanced; single dataset).

**Crossing 2: D2, CSP + LDA.** Mean 0.4685 (|mean - 0.5| = 0.0315), repetition SD 0.0590, min 0.372, max 0.567. This control unit contains 2 CSP numerical-fallback fits (item 15).
Per-repetition subject-mean AUC (20): 0.492, 0.397, 0.442, 0.516, 0.567, 0.444, 0.519, 0.493, 0.414, 0.387, 0.424, 0.447, 0.432, 0.548, 0.525, 0.518, 0.427, 0.555, 0.452, 0.372.
Flip counts per dataset: STEW 17 of 34 subjects flipped in every repetition.

Context (descriptive): both crossings are below 0.5 and both are in D2. The next largest deviations are D2 LaBraM 0.0258, S3 CSP 0.0197, C1 CSP 0.0194 and D2 BIOT 0.0191; the other D2 units are 0.4966 (Riemannian), 0.4906 (EEGNet), 0.4995 (CBraMod) and 0.4896 (REVE). All other 96 units are within 0.03. The two crossing units have the largest repetition SDs among the D2 units (0.050 and 0.059).

## Dated decision and diagnosis (2026-10-22; my decision). Frozen results above stay as recorded; nothing here edits them.
- **The escalation is recorded as fired** (2 of 98 cells).
- **Diagnosis (mine, sources not re-checked):** the crossings match the design-analysis mismatch described by Görgen et al. 2018 and the distributional bias described by Austin, Pe'er and Korem 2024. With exactly balanced flips (17 of 34 subjects) every leave-one-subject-out training fold has the held-out subject's own flip state in the minority, which biases a strong-signal control below 0.5. The two crossing units (D2 spectral, D2 CSP) are strong-signal units on a strong-signal cell, and both lie below 0.5, as this mechanism predicts.
- **Supplementary rebalanced control:** added after the escalation as a dated amendment, `AMENDMENT_rebalanced_control_2026-10-22.md` (fixed decision rule written before it was run).
- **Approval rule from now on:** a frozen escalation trigger is cleared only by my explicit written approval; silence is not approval (`PHASE_E_implementation_notes.md` item 16). The pipeline was restarted at 16:55 on Oct 20 without that approval (recorded in `PROGRESS.md`).

## Outcome of the rebalanced control (2026-10-22)
The fixed decision rule was met: all 16 rebalanced D1/D2 units are within 0.5 +/- 0.03 (largest 0.0199, D2 CSP); the two crossing units moved to 0.4934 (spectral) and 0.4801 (CSP). Correlation between true-label AUC and the frozen deviation: r = -0.588, rho = -0.621 (descriptive). Details: `AMENDMENT_rebalanced_control_2026-10-22.md`, `REBALANCED_control_results.md`. The frozen result (2 of 98 crossings) stays as recorded and is reported as such.
