# Gate 3P: LOSO smoke tests of frozen foundation-model probes, pre-registered 2026-10-16 (before any FM probe result exists)

Adapter and spec check: `scripts/fm_adapter.py`, `reports/phaseD/FM_SPEC_CHECK.md`. Nothing here is tuned. Gate 3P is `PLAN.md`
Section 7.2 item 7 ("Gate 3") adapted to LOSO on COG-BCI and STEW; the criteria below are Interpretation and are fixed now.

## Compute
CPU only: the NVIDIA driver/library mismatch (`nvidia-smi`: NVML version mismatch) makes the GPU unusable until a reboot. One process, 20
threads (global 2-worker cap respected: this is one worker, ds003838 preprocessing is the other).

## Design
- **Data (front end per `PROTOCOL.md` Sec. 15):** COG-BCI faithful-arm 14-channel 128 Hz 2 s epochs; STEW 14-channel 2 s epochs from the
  anchor pipeline (34 subjects). ds003838 is not in this run (joins after its own checks).
- **Tasks:** T1 COG-BCI MATB 3-class (primary task, Sec. 11); T2 STEW rest vs SIMKAP (binary); T3 COG-BCI harmonized "extreme" binary (rest eyes-open
  vs MATB-difficult + 2-back, Sec. 14). n-back is not run (secondary, Sec. 11).
- **Models:** LaBraM, CBraMod, BIOT, REVE-Base, each pretrained and **random-init** (same architecture, same pipeline, torch seed = run seed).
- **Mode:** frozen encoder + linear probe only (fine-tuning, LoRA and native heads are Phase E). Probe: standardize (train fold) + logistic
  regression, C = 1.0, lbfgs, max_iter 2000, balanced class weights; no tuning. **Both poolings for every result:** mean over tokens and
  token-flatten. Native normalization is primary; the shared per-epoch z-score is a sensitivity check applied to all four models (Sec. 17).
  Scaling variants count against the Rule 6 budget; no other variant is run.
- **Split and sampling:** leave-one-subject-out; training subjects capped at 100 stratified epochs each (Sec. 8), held-out subject never capped.
  **3 seeds** (0, 1, 2) govern the cap draw, the probe and the random-init weights. This is fewer than Gate 3's 5 seeds, because the CPU run for
  REVE (re-embedding every fold, since its z-score statistics come from the training fold only) is already several hours; stated as a deviation.
- **Metric:** per-held-out-subject ROC-AUC (macro one-vs-rest for T1); headline = mean over subjects, with balanced accuracy as secondary.
- **Negative control:** recording-level label permutation (T1: the three level labels shuffled among a subject's MATB recordings within each
  session; T2/T3: the two class labels swapped per subject with probability 0.5), identical split, 3 repetitions, pretrained encoder, native
  scheme, mean pooling.

## Gate 3P criteria
1. **Negative control** mean AUC within 0.5 +/- 0.05 for every model and task (T1 chance is 0.5 for macro-OvR AUC). Any value above 0.55 -> escalate.
2. **Seed stability:** SD across the 3 seeds of the task-mean AUC <= 0.02 for the pretrained native probe; otherwise reported unstable.
3. **Pretrained beats random-init control** for each model under at least one pooling: mean (pretrained - random) AUC > 0 with paired Wilcoxon
   p < 0.05 across subjects (seed-averaged). Otherwise the failure is explained, not hidden.
4. **Reference level:** best-pooling pretrained mean AUC >= (plain spectral reference - working detection threshold). References, same subjects
   and front end: T1 faithful spectral 0.642 (threshold 0.0552); T2 STEW anchor spectral 0.869 (threshold 0.0928); T3 faithful PSD+LR 0.723
   (threshold 0.0552). Not met -> explained.
Gate 3P is reported as this criteria table per model and task; there is no single pass/fail. Any criterion-1 violation is escalated.

---

## Addendum 2026-10-16 (before any ds003838 probe result): task T4 = ds003838, after its checks passed
ds003838 joins Gate 3P as **T4: memory (1) vs listening (0), pooled across the 5/9/13-digit loads, within-dataset LOSO over the 65 subjects**
("within-task load contrast", `PROTOCOL.md` Sec. 14 amendment; epochs per `DS003838_PREREG.md`). Everything else is identical to the design above (same
models, pretrained vs random-init, both poolings, native + per-epoch-z schemes, 3 seeds, 100 stratified epochs per training subject, held-out uncapped,
probe and criteria 1-3). **Negative control for T4:** both classes live in one recording, so the label swap is done at the block level inside each subject
(the block-to-class assignment is permuted among that subject's listening/memory blocks, class counts preserved), 3 repetitions. **Criterion 4 for T4:**
no classical reference exists yet, so it is replaced by reporting the plain faithful spectral view AUC on the same split (run in the ds003838 checks) as the
reference level. The 2:1 class prior is left as is (no test rebalancing); AUC primary, balanced accuracy secondary.
