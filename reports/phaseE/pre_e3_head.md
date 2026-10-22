# Phase E pre-E3 report (2026-10-22)

Written at the stop point set by the run order (`PHASE_E_prereg.md` Section 10): E0, E1, E1b, E2 and the classical/A1/EEGNet block are complete; **E3 (fine-tuning, LoRA, F5, F6) has not been run and does not start without my written go-ahead.** Frozen pre-registration: commit `d79e33a`. Tables are generated from the stored result files by `scripts/pe_preE3_tables.py` and `scripts/pe_preE3_audit.py` (this file concatenates `pre_e3_head.md`, `PRE_E3_tables.md`, `PRE_E3_audit.md` and `pre_e3_tail.md`).

**Reading conventions.** "Indistinguishable" means a mean paired difference below that comparison's own MDE (computed from its real paired per-subject differences, alpha 0.05 two-sided, power 0.80), or a difference at or above the MDE with BH q >= 0.05. "A > B" / "A < B" requires both. Every table or paragraph carries its access level (A0 no target data; A1 unlabeled target data; A2 k labeled target samples) and its construct; no A0 method is ranked against an A1 or A2 method. No Phase E statement here rests on a direct comparison with Gate 3P flat-pooling numbers (those came from an early-stopped solver; Phase E uses converged probes). **This report makes no comparison with Wang et al. 2024's SCDA numbers**: the labels, splits and cells differ.

## 1. Results per family against the pre-registered predictions (item 1)
All AUCs are per-held-out-subject, seed-averaged over 3 seeds, pretrained arm with the primary setting of Section 4 unless stated. Full tables: F1, F2a, F2b, F2c, F3, F4 below; named comparators that the predictions mention but that are outside the families: T8.

**F1 (A0, C1 COG-BCI -> STEW and C2 STEW -> COG-BCI, harmonized extreme, cross-dataset; 36 comparisons).**
- Predicted range 0.55-0.80: FM AUCs are 0.549-0.677 in C1 and 0.548-0.734 in C2, inside it apart from CBraMod C1 (0.549) and BIOT C2 (0.548), marginally below.
- Pretrained vs random-init: REVE above in both (C1 +0.130, MDE 0.090; C2 +0.193, MDE 0.058), as predicted. LaBraM is **indistinguishable** (C1 -0.005, MDE 0.068; C2 +0.007, MDE 0.027), which does **not** match the prediction (above random-init). BIOT is below random-init in both (C1 -0.135, C2 -0.044), CBraMod indistinguishable in both (predicted at or below): matches.
- Against EEGNet ERM (A0): REVE is indistinguishable in both directions (C1 -0.016, MDE 0.090; C2 +0.001, MDE 0.038); LaBraM indistinguishable in C1, below in C2 (-0.065); CBraMod below in both; BIOT indistinguishable in C1, below in C2.
- Against the validation-chosen classical view: C2 (spectral, 0.641): REVE above (+0.092, MDE 0.076), LaBraM indistinguishable, CBraMod indistinguishable, BIOT below. C1: the rule chose the Riemannian view, which is **below chance on the target (0.418)**, so FM-above-Riemannian differences (+0.13 to +0.26) are not informative about transfer ability (B14 in `PROGRESS.md`). The spectral view (0.799) is above every FM in C1 (T8: A < B for all four; REVE -0.129, MDE 0.096).
- **Registered support condition (REVE above the best classical view and above EEGNet by more than the MDE in both directions at q < 0.05): not met** (REVE is indistinguishable from EEGNet in both cells). **Registered against condition: not met either** (no classical view or EEGNet exceeds every FM by more than the MDE under the registered comparator; FMs differ from the comparators in both directions). F1 is mixed: REVE matches EEGNet and, in C2 only, exceeds the validation-chosen spectral view; in C1 the spectral view exceeds all FMs.

**F2a (A0, C3 MATB graded 3-class, within-dataset; 18 comparisons).**
- REVE 0.714; Riemannian (validation-chosen) 0.739: REVE - Riemannian -0.025 (MDE 0.031) **indistinguishable**, as predicted; REVE vs CSP (0.716) indistinguishable (T8, -0.001, MDE 0.038); REVE above spectral (0.621; +0.094, MDE 0.032; T8), as predicted. REVE vs EEGNet ERM (0.726) indistinguishable (-0.012, MDE 0.028).
- LaBraM 0.661 is above the spectral view (+0.040, MDE 0.029; T8) where indistinguishable was predicted; it is below Riemannian (-0.079) and EEGNet (-0.066). BIOT (0.617) and CBraMod (0.578) are below Riemannian by more than the MDE, as predicted.
- Pretrained vs random-init: REVE +0.118 and LaBraM +0.053 (above), BIOT 0.000 (indistinguishable), **CBraMod -0.025 (pretrained below random-init by more than the MDE 0.010)**.
- **Support (REVE above Riemannian and CSP by more than the MDE): not met. Against (indistinguishable): met.**

**F2b (A0, C4 ds003838 within-task load contrast; floor-effect task; 18 comparisons).**
- All FM AUCs are 0.520-0.574; the best other method is EEGNet ERM (0.602) and the Riemannian view (0.590, validation-chosen).
- REVE (0.574) is above LaBraM (+0.023, MDE 0.011) and CBraMod (+0.053, MDE 0.009) and **indistinguishable from BIOT** (+0.014, MDE 0.015). Pretrained above random-init for REVE (+0.043) and LaBraM (+0.029), as predicted; CBraMod -0.012 (below).
- REVE vs the spectral view (0.575): -0.001 (MDE 0.019), **indistinguishable** (T8); REVE is **below** the validation-chosen Riemannian view (-0.017, MDE 0.014) and EEGNet ERM (-0.028, MDE 0.011).
- **Support (REVE above the spectral view by more than the MDE): not met. Against (indistinguishable from the spectral view or EEGNet): met.** No ranking among the methods whose differences are below the MDE.

**F2c (A0, D1 COG-BCI extreme and D2 STEW rest-vs-SIMKAP, within-dataset; 36 comparisons).**
- D1: REVE 0.787 vs the validation-chosen spectral view 0.725: +0.062 (MDE 0.049, q < 0.001), **above**, as predicted; REVE vs EEGNet ERM (0.813) indistinguishable (-0.027, MDE 0.040); EEGNet ERM is above LaBraM, CBraMod and BIOT by more than the MDE. REVE vs Riemannian (0.738) indistinguishable (+0.049, MDE 0.056; T8).
- D2: REVE 0.875, spectral 0.864, EEGNet ERM 0.882: all **indistinguishable** (+0.011, MDE 0.062; -0.007, MDE 0.047), LaBraM and BIOT also indistinguishable from spectral and EEGNet, CBraMod below both (-0.175, -0.192). REVE is above the Riemannian view (+0.063, MDE 0.047; T8).
- Pretrained above random-init for REVE (D1 +0.174, D2 +0.187) and LaBraM (+0.065, +0.077); BIOT and CBraMod indistinguishable.
- **Support (REVE above the best classical view on D1 by more than the MDE): met on D1.** D2 as predicted (indistinguishable). The STEW time-on-task confound applies to D2 (limitations).

**F3 (A1 alignment vs the same method at A0; C1 and C2, harmonized extreme, cross-dataset; 18 comparisons).**
- Euclidean alignment and re-centering with the classical views: all four classical comparisons **indistinguishable** (C1 EA+Riemannian +0.056, MDE 0.093; EA+CSP +0.002; re-centering -0.001; C2 +0.003, -0.011, +0.012).
- Euclidean alignment before the FM probes: indistinguishable in 6 of 8; **below** for CBraMod in C2 (-0.034, MDE 0.029) and REVE in C2 (-0.050, MDE 0.037). This matches the prediction that alignment can reduce AUC; this report does not test the mechanism.
- CORAL-EEGNet vs ERM: C1 +0.024 (MDE 0.030), indistinguishable; C2 -0.016 (MDE 0.014), below. DANN-EEGNet vs ERM: C1 +0.040 (MDE 0.032), above; C2 indistinguishable. The prediction (about equal) holds in 2 of 4.
- **Support for alignment (gain above the MDE in both directions): not met** (the only gain is DANN in C1). **Against: met.**

**F4 (A2 frozen label efficiency; COG-BCI targets C2, C3, D1; primary split: support = sessions 1-2 prefix, query = session 3; 72 comparisons).** Table T4 gives the mean AUC by k; F4 lists the registered differences.
- AUC rises with k only for some pretrained arms: C2 BIOT (+0.171 at k=20, +0.181 at k=50, MDE 0.106/0.121), C2 REVE (+0.045, +0.074), D1 REVE (+0.034, +0.055). All LaBraM and CBraMod gains, all random-init gains, and all of C3 are **indistinguishable** from the k = 0 reference (several C3 values drift slightly down, e.g. LaBraM -0.045). So the predicted "rises with diminishing returns" holds for BIOT and REVE and not for the others.
- Personal vs exchanged support (pretrained): personal is above exchanged by more than the MDE at k = 20 in 6 of 12 (cell, model) pairs and at k = 50 in 6 of 12 (C2 LaBraM, BIOT, REVE; D1 LaBraM, BIOT, REVE; none in C3 at k = 50). **The gap is largely produced by the exchanged adapter falling below the k = 0 reference** (e.g. C2 LaBraM exchanged k = 50 0.608 against 0.691 at k = 0, while personal k = 50 0.710 is indistinguishable from k = 0), not by the personal support improving the model. The registered F4 set covers k = 20 and 50 only, so the predicted "below the MDE at k <= 10" cannot be assessed from F4; per-k means are in T4.
- Descriptive (T4, not registered comparisons): REVE pretrained at k = 0 is already above REVE random-init at k = 50 in all three cells (C2 0.743 vs 0.573, C3 0.711 vs 0.576, D1 0.797 vs 0.619); the same holds for LaBraM; for BIOT it does not (C2 0.541 vs 0.686); CBraMod pretrained is below random-init throughout. For REVE C2 the target-only head at k = 50 (0.808) is close to the personal adapter (0.817), and for BIOT C2 (0.724 vs 0.722), so at k = 50 the population base adds little in those cells.
- **Support (pretrained at small k reaches what random-init needs larger k for, and personal > exchanged by more than the MDE): partly met** (REVE, LaBraM; personal > exchanged for LaBraM, BIOT, REVE). **Against criterion "random-init gains as much as pretrained": not met** (random-init arms show no gain above the MDE). "Exchanged matches personal": true for CBraMod everywhere and for most of C3.

**F5, F6: not run (E3).** **S-family (S1-S4, CONSTRUCT-MISMATCHED, never pooled; A0):** T7, descriptive only; AUCs 0.47-0.64 with no cell where a pattern is claimed.

**Answer to the project question at this stage (A0 frozen probes; A2 only where stated; not a ranking beyond the MDE).**
- No FM exceeds EEGNet ERM by more than the MDE in any of the six cells. REVE is indistinguishable from EEGNet ERM in C1, C2, C3, D1 and D2 and below it in C4; LaBraM is below it in C2, C3, C4, D1; BIOT in C2, C3, C4, D1; CBraMod in all six.
- Against the validation-chosen classical view, REVE is above in C2 (spectral) and D1 (spectral), indistinguishable in C3 (Riemannian) and D2 (spectral), below in C4 (Riemannian); in C1 the chosen view is below chance and the spectral view is above every FM.
- With labeled target samples (A2, k <= 50, frozen probes), pretrained BIOT and REVE gain above the MDE in C2 (REVE also in D1); LaBraM and CBraMod do not gain anywhere. These are statements about frozen probes only; E3 (fine-tuning) has not been run.

## 2. Statistical caveat (item 2)
Per-subject scores from within-dataset leave-one-subject-out folds (C3, C4, D1, D2 and every P1 result) are **not independent**: the training sets of any two folds overlap in all but two subjects. Variance estimates and tests across folds, including the Wilcoxon p, BH q, d_z and the MDEs here, are therefore **optimistic** (Bengio and Grandvalet 2004, as cited by Varoquaux 2018 — citation I supplied, **not re-checked**; I noted that Mubaroq et al. argue the opposite, also **unverified**). In the cross-dataset cells (C1, C2) and in P3, every target subject is scored by the same fitted model per seed, so scores share that fit; with 3 seeds the seed-average does not add subjects. Seed-averaging reduces fit noise, not the dependence between subjects. All "A > B / A < B" readings should be read as upper bounds on certainty; "indistinguishable" readings are the more reliable ones, and a difference only slightly above its MDE should not be treated as established.

## 3. Negative controls (item 3)
**2 of 98 cells crossed |mean - 0.5| <= 0.03 (D2 spectral 0.4666, D2 CSP 0.4685); expected at most 1; the frozen escalation fired and is recorded unchanged.** Per-cell SDs and every unit: A1 below. my diagnosis (exactly balanced flips leave each LOSO training fold with the held-out subject's flip state in the minority) was tested with the supplementary rebalanced control added after the escalation (D1 and D2, 16 units): **all 16 within 0.5 +/- 0.03** (largest D2 CSP 0.4801), the fixed decision rule is met, and the correlation between each unit's true-label AUC and its frozen deviation from 0.5 is r = -0.588 (Spearman -0.621; stronger signal, lower frozen control; descriptive). The two crossings are attributed to the control design per the pre-written rule; frozen numbers are not edited. Details: `REBALANCED_control_results.md`.

## 4. Compute, retries, fallbacks, pilot (items 5 and 6): headline
- **E1b exceeded its 2x trigger: estimate 3 h, trigger 6 h, actual 9.2 h (3.1x)**; the 10 units that exceeded 2x a pro-rata reference are listed in A4. The pipeline was restarted at 16:55 on Oct 20, before approval was given (recorded in `PROGRESS.md`; approval rule is item 16). E2 (9.9 h vs 6 h, trigger 12 h) and the classical/A1/EEGNet block (about 12.5 h vs 12 h, trigger 24 h) did not exceed. E1 used 26.5 worker-hours; against the Section 11 table row (8 h with a GPU probe that was not adopted; trigger 16 h) that exceeds the trigger, against the same section's sklearn figure (about 40 h) it does not — which governs is my call.
- **Retries:** 1 fit in 1 run (E1, C4, CBraMod, pretrained, seed 2), 0 non-converged logistic-regression fits in 558 stored results (E1 240, classical/A1 132, P3 72, controls 98, rebalanced 16; the 42 EEGNet runs are not logistic-regression fits).
- **CSP numerical fallbacks:** classical D2 CSP seed 1: 1, seed 2: 2; control units C2 CSP 2, D2 CSP 2, S4 CSP 2; rebalanced D2 CSP 5. The only report-table cell built from fallback fits is T0 classical CSP at D2 (marked †); the D2 CSP control crossing includes 2 fallback fits.
- **E3 / F6 cost** (pilot, one fold per model, source data only, no target-domain data): see A5. Registered E3 estimate scaled by the measured ratio: about 21-24 GPU-h; bottom-up count at the measured fit times: 43 (LoRA) to 92 GPU-h (LoRA + full); F6 scaled: about 24 GPU-h (full k grid, LoRA) and 51 with full fine-tuning (reduction to k in {0, 10, 50} would apply).

## 5. Decisions needed
1. **E3 go/no-go**, and which cost reading governs (A5 item 3).
2. **B14** (C1 Riemannian below chance and the near-tie in the validation-chosen comparator) for the literature-review session; until answered, C1 F1 comparisons against the "validation-chosen classical view" should be read with T8.
3. Whether the E1 compute reading in A4 (8 h row vs 40 h figure) should be treated as a fired trigger.
4. Git remote (nothing has been pushed; no remote is configured).

---

