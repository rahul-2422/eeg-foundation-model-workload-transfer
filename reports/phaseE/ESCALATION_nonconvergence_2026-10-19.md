# Escalation: logistic-regression non-convergence in E1 (2026-10-19). No setting was changed.

**Rule that fired** (`PHASE_E_implementation_notes.md`, item 9): "Any non-convergence raises and stops the worker (escalation)." Item 8: sklearn L-BFGS, `tol = 1e-8`, `max_iter = 20000`, balanced class weights, C selected on the source-only validation split then refit on all training subjects.

**The failing fit:** key `('C4','cbramod','pre',2)`, fold 44 (held-out subject `sub-078`), the first candidate of the C grid (`tune C=0.01`).
- Solver: sklearn `LogisticRegression` (scipy L-BFGS-B, maxls 50 = sklearn default), `tol 1e-8`, `max_iter 20000`, warm start for the C grid. Iterations used: **136** (cap 20,000).
- Reason for the warning: `lbfgs failed to converge ... (status=2): ABNORMAL`: the line search could not find an acceptable step, so the iterate stalled. Final gradient (max abs, on the sample-weight-normalized scale sklearn's `tol` uses): **1.6e-5** against the requested 1e-8.
- Feature dimension **5,600** (CBraMod token-flatten, 28 tokens x 200); inner-train samples **5,100** (2,550 per class; 51 training subjects x 100), validation 1,300 samples from 13 subjects; total capped training sample 6,400.
- Validation AUC per C candidate: **no candidate was scored in the failed run** (it stopped at the first). Scored afterwards for information only (C=0.01 from the stalled iterate; nothing downstream uses these): **C=0.01 0.4765, C=0.1 0.4802, C=1 0.4823, C=10 0.4856** (all within 0.009 of each other, all at or below chance; the primary AUC of this model in C4 is about 0.52).

**Is it deterministic? Yes, at a fixed BLAS thread count.**
- Embeddings: two GPU passes are bitwise identical (max abs difference 0.0). Cap draw and validation split are seeded. Two fits in the same process give identical coefficients (n_iter 136 both times).
- The rerun that resumed after the reboot (10 BLAS threads, same settings) **reproduced the same failure** at the same iteration count (136).
- It depends on the BLAS thread count (floating-point reduction order): with 6 threads the identical fit converges in 114 iterations without any warning, validation AUC 0.47652 vs 0.47649 for the stalled iterate. That is why the first diagnostic (6 threads, 195 refits) did not reproduce it.
- Looser tolerance alone does not help: tol 1e-7, 1e-6 and 1e-5 still stall at iteration 136 with the warning; tol 2e-5 passes (132 iterations, max coefficient difference 5e-5, validation AUC 0.47640); 5e-5 and sklearn's default 1e-4 also pass (coefficient differences up to 3.4e-4 and 1.2e-3).

**Near the iteration limit:** none. Across the 188 saved E1 runs (25,717 logged fits) the highest iteration count of any fit was **3,204 (16% of 20,000)**; no run has a fit above 90% (18,000). Maximum iterations by model and cell (saved runs only):
labram C1 203, C2 175, D1 255, D2 180, C3 236, C4 952; cbramod C1 203, C2 193, D1 603, D2 219, C3 700, C4 2,214; biot C1 868, C2 927, D1 1,037, D2 1,057, C3 1,418, C4 3,204, S1 2,890, S2 868, S3 2,890, S4 927; reve C1 169, C2 206, D1 333, D2 675, C3 380, C4 902, S1 294, S2 169, S3 294, S4 206. (Only per-run maxima are stored, not a per-fit histogram.)

**State:** E1 has 188 of 240 runs. Worker B (BIOT, REVE) finished all of its 120 runs. Worker A (LaBraM, CBraMod) has 68 of 120 and stopped on this fit; the 52 runs it still owes are `('C4','cbramod','pre',2)`, the other three CBraMod C4 runs and CBraMod S1-S4 (24 runs). The unattended pipeline stopped as designed at "e1 incomplete". Stage 3 (classical views, A1 methods, EEGNet; independent of E1) was started meanwhile on the two workers, under the same stop rule.

**Options (choose one; recommendation: A for this key and C as the standing rule):**
- **A. Retry at a different thread count (logged).** Rerun only the failing run with 6 BLAS threads (same solver, `tol`, `max_iter`); it converges. Log "retried at 6 threads because of a deterministic line-search stall at 10 threads". Solver settings are untouched; only the thread count of that run differs.
- **B. Tolerance fallback.** Refit only a failing fit with a looser tolerance. 1e-7, 1e-6 and 1e-5 do not fix this one; the smallest tested value that does is 2e-5 (sklearn's default is 1e-4). Needs a stated fallback value, logged per fit.
- **C. Accept a status-2 stall as converged if the final normalized gradient is at or below a stated bound** (for example 1e-4, sklearn's default `tol`), logged with the gradient value. This fit (1.6e-5) would be accepted; the gradient computation would be added to the logging helper. No refit, no change of the iterate.
- **D. Keep the rule as written:** any such event is fatal and stops the pipeline; the only way forward is to rerun the stage with a different thread count (an E1 redo, roughly a day of compute).
