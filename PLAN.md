# Plan: EEG foundation model transfer for cross-dataset mental workload decoding

Sections 1 to 5 are the original plan. Section 6 records dated amendments; the original text is not rewritten.

## 1. Research question

On the 3-dataset cross-domain mental-workload transfer matrix used in the literature (COG-BCI, Neuro2021, STEW), do
pretrained EEG foundation model representations (zero-shot, linear-probed or few-shot fine-tuned) close the
within-versus-cross-dataset accuracy gap using fewer labeled target-domain samples than MSDG-FT, the published
task-specific baseline?

Rules: report what the data show, including negative results; never change methodology silently; check every claim
about a paper against the paper; when something does not work, stop and log a blocker instead of engineering around it.

## 2. Datasets

- COG-BCI, Zenodo record 7413650 (29 subjects, 3 sessions) [hinss2023]. Its preprocessing starts from the MINDSCOPE preprocessing pipeline.
- Neuro2021, the passive BCI competition set of the Neuroergonomics Conference 2021, doi:10.5281/zenodo.5055046 [hinss2021v2].
- STEW, Simultaneous Task EEG Workload (IEEE DataPort, 48 subjects) [lim2018].

## 3. Models and literature

- Baseline: Abinaya and Dinakaran 2026, MSDG-FT [abinaya2026]: 78.8% mean within-dataset and 44.0% mean cross-dataset
  accuracy, a 6.6-point gap after 50 labeled target samples; cross-session COG-BCI 36.0% recovering to 51.6%.
- Pooling: mean pooling versus token flattening changes head-only performance by 14 to 21 points on other tasks
  (arXiv:2605.17562), so both are applied to every foundation model result.
- Models: LaBraM [jiang2024], BIOT [yang2023], CBraMod [wang2025cbramod]; EEGMamba (arXiv:2407.20254) as a stretch goal.

## 4. Phases and done-conditions

- Phase 1, baseline reproduction. Done when reproduced numbers are close enough to MSDG-FT's that the pipeline can be trusted as equivalent.
- Phase 2, foundation model integration. Done when LaBraM, BIOT and CBraMod have linear probe results, both poolings, on all source-target pairs.
- Phase 3, few-shot calibration (0, 10, 20, 50 labeled target samples). Done when gap-closure numbers exist for every model at every count.
- Phase 4, full matrix and fine-tuning. Done when a complete table exists: model x pooling x sample count x probe or fine-tuned.
- Phase 5, analysis and writeup. Done when the writeup states, for each model, whether and how it beats the baseline, as found.

No calendar timeline. A done-condition that cannot be met is a blocker, not a reason to lower the bar.

## 5. Hardware

RTX 4060 (8 GB), 32 GB RAM, Intel i9 Ultra. Fine-tuning only, no pretraining.

## 6. Dated amendments

### 2026-09-25: primary comparison changed to Wang et al. 2024 (Blocker B1)

MSDG-FT does not specify its features or splits and is treated as low-confidence (MethodsX, no independent replication
found). The primary baseline is semi-supervised cross-task domain adaptation (SCDA) on COG-BCI [wang2024scda]:
96.61% cross-task and 90.98% cross-task and cross-subject. Phase 1 is done when these are reproduced. Neuro2021 and
STEW become optional. EEGMamba is dropped (no accepted venue found). Supporting precedent: [zhou2022].

### 2026-10-06: execution plan v2, Phases A to E (Blocker B7)

The SCDA reproduction is no longer the gate. The question is cross-dataset transfer, so the front end is validated first.
Rules for every phase: pre-register before running; report distributions, never only the best cell; always run a
label-permutation negative control on the same split; time-box phases; same tuning budget for every method, chosen on
training subjects only; report the full model specification; tune no free parameter without a primary source.

Section numbers of execution plan v2, as cited elsewhere in this repository:

| v2 section | Content |
|---|---|
| 2 | Rules for every phase (above) |
| 3 | Open decisions: third dataset, meaning of "workload", scope |
| 4 | Phase A, validate the front end: A0 setup, A1 physiology check (Gate 1), A2 reproduce the dataset authors' within-task result (Gate 2), A3 decision table, A4 Wang baselines |
| 5 | Phase B, freeze the evaluation protocol before any foundation model run |
| 6 | Phase C, dataset audit, label harmonization, external anchor |
| 7 | Phase D, foundation model readiness: input adapter, adaptation modes, random-init control, Gate 3 |
| 8 | Phase E, the comparison: transfer matrix, foundation models, tuned task-specific baselines, label efficiency |
| 10 | Stop rules and escalation |

Execution plan v2, Section 8 as written ("8. Phase E: the actual comparison (outline only; do not start before Gate 3 and D3)"):

> Detailed design is written after Phases A to D. Fixed elements:
>
> - **Transfer matrix:** 3 x 3 over COG-BCI, Neuro2021, STEW (plus ds003838 if D1 changes) with the frozen harmonized
>   labels, subject-disjoint, with the within-dataset diagonal.
> - **Foundation models:** CBraMod and LaBraM as the core pair, with REVE, BIOT, CSBrain or ST-EEGFormer added where
>   Phase D shows they run cleanly. Adaptation modes from Phase D 7.2 item 3 plus the random-init control.
> - **Task-specific baselines under the same tuning budget (Rule 6):**
>   - PSD (relative log band power) plus logistic regression or RBF-SVM, Riemannian tangent space plus logistic
>     regression, CSP plus LDA (the three views used by Mubaroq et al.),
>   - small neural nets: EEGNet, EEGNeX, EEG Conformer (Mubaroq: a 3.8k EEGNet reached STEW AUC 0.884, above their
>     stacking decoder and above frozen CBraMod F1; Kommineni et al.: EEGNeX best on 3 of 6 datasets),
>   - alignment: Euclidean alignment ([He and Wu 2020](https://arxiv.org/abs/1912.01166)) (Correction 2026-11-26: the Euclidean alignment paper is arXiv 1808.05464; 1912.01166 is a different paper. See B15.), and **class-conditional
>     mean alignment** (Mubaroq's best recipe). Class-conditional alignment needs target labels, so implement it as
>     a calibration method inside P3 and P4. Whether Mubaroq et al. used target-subject labels, target training-subject
>     labels or pseudo-labels is not stated in the text (`UNVERIFIED`; their pooled design reads as using labeled
>     target training subjects). Do not run it as "zero-shot".
>   - domain generalization ERM-first (benchmarks repeatedly find ERM hard to beat, cited in Hou et al. 2026), then
>     DANN and CORAL (Mubaroq: neither added anything over mean alignment or pooling on their data), and optionally an
>     MSDG-FT-inspired multi-source fine-tuning baseline, labeled "inspired by", not "reproduction".
> - **Primary outcome:** per-subject AUC as a function of labeled target samples (0, 5, 10, 20, 50, ...), relative to
>   the population reference and the exchanged-adapter control, with the AUC-versus-threshold-metric gap reported.
> - **Generalization axes** to report beside accuracy (Kommineni et al.): parameter budget (probe, LoRA, full),
>   sample budget at fixed total with varied subject count, channel budget (14 versus full montage).
> - **Positioning:** state plainly what Mubaroq et al. already showed (Section 1.1), and what the mixed evidence says
>   (EEG-Arena versus EEG-FM-Audit, Yang et al., Kommineni et al., none of which use workload data).
> - If the FMs and tuned baselines are indistinguishable, that is a reportable result. Do not search for a
>   configuration that separates them.

### 2026-10-10: Phase A outcome and Option 1

Gate 1 (physiology) passed. Gate 2 stays recorded as FAIL: its premise was invalidated because within-session decoding
follows recording identity (Blocker B10; `reports/phaseA/PHASE_A_SUMMARY.md`). I approved Option 1: apply
`reports/phaseA/PLAN_AMENDMENT_DRAFT.md` and start Phase B. Additions: the file is the unit of analysis, alignment
units contain all classes, n-back is a pre-registered secondary task, negative controls shuffle labels at file level.

### 2026-10-10: protocol frozen

`PROTOCOL.md` is the frozen evaluation protocol. Later changes are dated amendments inside that file.

### 2026-10-15: Neuro2021 dropped (Blocker B12)

Neuro2021's MATB recordings are the same recordings as COG-BCI's. It is removed from every analysis; the transfer
matrix is COG-BCI and STEW.

### 2026-10-15: ds003838 and REVE added

ds003838 [pavlov2022openneuro] is added with a within-task load contrast (`reports/phaseC/DS003838_PREREG.md`). REVE
[elouahidi2025] is the fourth foundation model, with its input specification in `PROTOCOL.md` Section 17.

### 2026-10-18: Phase E pre-registration

`reports/phaseE/PHASE_E_prereg.md` fixes cells, access levels, families and stop triggers
(`reports/phaseE/FROZEN_VERSION.md` records the frozen commit). Gaps and amendments are recorded in
`reports/phaseE/PHASE_E_implementation_notes.md`.

### 2026-10-22: implementation notes items 17 to 19

Fine-tuning stage (E3) approved, with its run conditions and cost triggers recorded before running.

### 2026-10-29: implementation notes item 20

Added sensitivity analyses (EOG-proxy cleaning arm, learning-rate grid extension, secondary metrics) and the Phase 5 inputs.

### 2026-11-07: SCDA comparison dropped (implementation notes item 21)

Phase A did not reproduce Wang et al.'s numbers and their labels and splits differ from the Phase E cells, so Phase 5
does not compare against them. `reports/phase5/DEVIATIONS.md` records this.

## Appendix (2026-11-19): phase and reference codes

The same letter means different things in different places.

| Code | Meaning |
|---|---|
| A0 to A4 (Phase A) | Steps of Phase A |
| A0, A1, A2 (Phase E) | Access level to target data: none, unlabeled, k labeled samples |
| C1, C2 | COG-BCI to STEW; STEW to COG-BCI (primary cross-dataset cells) |
| C3, C4 | COG-BCI MATB 3-class; ds003838 memory versus listening (within-dataset) |
| D1, D2 | Harmonized extreme label within COG-BCI; within STEW |
| S1 to S4 | Secondary ds003838 cross-dataset pairs, construct-mismatched, never pooled with the primaries |
| P1 to P4 | Within-dataset LOSO; cross-dataset source only; plus k labeled target samples; pooled training |
| E0 to E3 | Sanity checks; frozen probes (E1b negative controls); frozen label efficiency; fine-tuning and LoRA |
| F1 to F6 | Comparison families: models versus controls and baselines (F1, F2a to F2c), alignment (F3), frozen label efficiency (F4), fine-tuned versus frozen (F5), fine-tuned label efficiency (F6) |
| T1 to T4 | Gate 3P tasks: COG-BCI MATB, STEW, COG-BCI extreme, ds003838 |
| Gate 1, 2, 2P, 3, 3P | Physiology control; within-task reproduction; its cross-subject replacement; model smoke test; its LOSO version |
| item N | Numbered entry in `reports/phaseE/PHASE_E_implementation_notes.md` |
| Stage 1, 1b, 2, 3 | Gate 2P; its fidelity audit; Phase C; start of Phase D |
| B1 to B15 | Blockers in `PROGRESS.md` |
