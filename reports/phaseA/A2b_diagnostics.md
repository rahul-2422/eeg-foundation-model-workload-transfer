# A2b — Diagnostics for B10 (why A2's accuracy sits ~30 points above Hinss et al.'s target)

Time-box: 1 working day. Reuses Arm 1 and Arm 2's existing preprocessed epochs - no preprocessing
is regenerated here. This is a diagnostic pass, not a Gate 2/A3/Phase B decision: per the task
spec, Gate 2's recorded result stays FAIL, no A3 row is chosen, and `PLAN.md` is not
edited.

## Pre-registered predictions (written before any computation below; not edited after seeing results)

Thresholds below are `Interpretation` (the task author's), not derived from any source paper.

- **P1 (global amplitude drives decoding):** log-trace-only accuracy is within 5 points of the
  full MDM accuracy already measured in `A2_hinss_repro.md`, **and** MDM on trace-normalized
  covariances drops by more than 10 points relative to that same full-MDM baseline.
- **P2 (within-recording confound drives decoding):** cross-session accuracy and LOSO accuracy
  each fall more than 10 points below the blocked within-session number already measured in
  `A2_hinss_repro.md`.

Both, either, or neither prediction may be supported by the results below - this file reports
which, without drawing a conclusion about Gate 2, A3, or Phase B.

---

*(Results follow below as each step completes.)*
