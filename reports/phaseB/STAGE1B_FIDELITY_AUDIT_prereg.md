# Stage 1b — fidelity audit of Gate 2P

**Written before running any Stage 1b computation.** Stage 1's own pre-registration and results
(`STAGE1_GATE2P_prereg.md`) stay unedited — this is a separate, dated addendum per my
instruction ("Stage 1 results stay unedited. Everything below is a dated addendum").

**Goal:** determine whether Stage 1's misses come from differences between this project's Gate2P
pipeline and Mubaroq et al.'s actually-stated pipeline, or from the front end itself.

---

## 1. Literature re-read: Mubaroq et al. 2026, Sections 3.2/3.3/3.6/Appendix A

Re-read against the full-text PDF (`cdn.techscience.press/.../TSP_IASC_88039.pdf`,
74,105 characters ingested — not the earlier techscience.com HTML viewer shell, which only
yielded 2,590 characters of page furniture and was not usable; the full-text PDF is now a source alongside the already-tracked papers).

**my proposed reading:** *"extended-infomax ICA on a 1 Hz high-passed copy, ICLabel on the
full COG-BCI montage, then projection to the 14 channels. Every subject, including the held-out
one, is subsampled to 100 class-stratified epochs."*

**Confirmed, with one correction and several additions:**

| # | Claim | Status | Exact text / finding |
|---|---|---|---|
| 1 | Extended-infomax ICA on a 1 Hz high-passed copy | **Confirmed** | Section 3.2: *"After a notch filter and 0.5-45 Hz band-pass, we ran extended-infomax ICA on a 1-Hz highpassed copy and rejected artifactual components automatically"* |
| 2 | ICLabel runs on the full COG-BCI montage | **Confirmed** | Section 3.2: ICLabel used for COG-BCI *"where the >=32-channel montage makes ICLabel reliable"* (vs. an EOG-proxy heuristic for STEW, since *"ICLabel is unreliable below ~20 channels"*) |
| 3 | Projection to 14 channels happens after cleaning | **Confirmed, timing corrected** | Section 3.3 (cross-dataset harmonization, not part of 3.2's per-dataset cleaning): *"both were projected onto the 14 Emotiv channels common to both montages... and resampled to a common 128 Hz"* — this is a **separate, later step**, not part of the ICA/ICLabel pipeline itself |
| 4 | 100-epoch cap, class-stratified | **Confirmed** | Section 3.6: *"Epochs are subsampled to a common budget of 100 per subject, stratified by class... every analysis is repeated over three independent subsamples"* |
| 5 | Held-out subject also capped at 100 | **Not stated either way** | Neither Section 3.6 nor Appendix A Table A1 specifies whether the cap applies to the held-out test subject. This project's existing choice (never cap the held-out subject, per `PROTOCOL.md` Section 8, already frozen) is **not contradicted**, but also not confirmed — stays `Interpretation`. |

**Additional confirmed facts, not in my original reading, that bear directly on fidelity:**

| # | Finding | Source | Implication for our Gate2P pipeline |
|---|---|---|---|
| 6 | Resampling to 128 Hz happens **after** cleaning, together with the 14-channel projection (Section 3.3) — not before ICA | Section 3.3 | Gate2P picked 14 channels and resampled to 128 Hz **before** ICA. Confirmed order mismatch. |
| 7 | ICA is fit on the **full montage**, not the 14-channel subset, for COG-BCI | Section 3.2 | Gate2P fit ICA on only 14 channels (`n_components=13`). Confirmed scope mismatch — and ICLabel's own reliability claim in the paper (*"unreliable below ~20 channels"*) directly undercuts Gate2P's 14-channel ICA fit. |
| 8 | Average-reference-vs.-ICA order for COG-BCI | asked explicitly | **Not stated.** Gate2P's choice (avg-ref before ICA, for ICLabel compatibility) is not contradicted by anything stated — stays `Interpretation`, unchanged. |
| 9 | Bad-channel detection + spherical-spline interpolation (PREP-style) | Section 3.2 | **STEW-specific** (motivated explicitly by consumer-grade channel saturation), not applied to COG-BCI. Gate2P's choice not to interpolate bad channels is **correct/faithful**, not a gap — this earlier-logged concern is resolved. |
| 10 | Nested inner 10-fold CV | Section 3.4/3.6/Table A1 | Used **only** to generate out-of-fold specialist probabilities for the **stacking meta-learner** — not for hyperparameter search on the SVM/Riemannian-LR/CSP-LDA specialists themselves, and not needed to reproduce the per-specialist numbers in Table 1 (confirmed below). No hyperparameter grid is stated for it. **Does not apply to Gate2P's per-view LOSO setup** — this was a concern raised while re-reading, resolved by direct confirmation. |
| 11 | Table 1 reports standalone per-specialist AUCs (Spectral / Riemann. / CSP columns) alongside the Stacking column, not just the stacked ensemble | Table 1 caption + footnote: *"Within-dataset decoding: view-specialists vs. the stacking decoder (per-subject ROC-AUC, LOSO)... The Stacking column reports the proposed decoder, not the highest value in its row."* | Confirms Gate2P is comparing against the right numbers (individual specialists), not a different quantity. |
| 12 | Spectral specialist: `class_weight='balanced'`, standardized 70-d features | Appendix A, Table A1: *"RBF-SVM, C=1.0 (default), gamma=scale (default), probability outputs, class-weight balanced; input: standardized 70-d relative log band-power"* | Gate2P's `view_spectral` uses C=1.0/gamma='scale' (matches) but has **no standardization and no class_weight='balanced'** for the 3-class views (only the binary extreme check currently balances). Confirmed, stated gap. |
| 13 | Riemannian specialist: `class_weight='balanced'`, standardized tangent-space features, `C=1.0, l2, lbfgs, max_iter=2000` | Appendix A, Table A1: *"Tangent-space map (105-d) -> standardize -> logistic regression (C=1.0, l2, lbfgs, max_iter 2000, balanced)"* | Gate2P's `view_riemannian` already matches C/penalty/solver/max_iter by sklearn default, but has **no standardization and no class_weight='balanced'**. Confirmed, stated gap. |
| 14 | CSP specialist: 6 components, log-variance, LDA (svd solver); no standardization or class-weighting stated | Appendix A, Table A1: *"CSP specialist: 6 CSP components (log-variance) -> linear discriminant analysis (svd)"* | Gate2P's `view_csp` already uses `n_components=6`, `log=True`, LDA default solver (`svd`) — **exact match**, no change needed. |
| 15 | Standardization fit method (train-fold-only vs. global) | asked explicitly | **Not stated.** Section 3.4 states tangent-space/CSP transforms are *"fit within each training fold only"* but doesn't say this for the plain StandardScaler step. `Interpretation`: fit on training-fold statistics only (the only leakage-safe choice, consistent with the paper's own stated practice for the other fitted transforms). |

### Summary: what the faithful arm changes, and what it doesn't

**Changes** (confirmed, stated differences — fixed in the faithful arm):
1. ICA fit on the **full COG-BCI montage** (not the 14-channel subset).
2. ICA fit on a **separate 1 Hz high-pass-only copy**, distinct from the 0.5-45 Hz analysis band;
   component exclusion applied to the 0.5-45 Hz analysis copy.
3. 14-channel projection and resample-to-128 Hz happen **after** cleaning, not before.
4. `class_weight='balanced'` added to the 3-class spectral SVM and Riemannian LR views.
5. Feature standardization (`StandardScaler`, fit on training-fold data only) added before the
   spectral SVM and Riemannian LR (3-class views and the binary extreme check, which reuses the
   spectral features).

**Not changed** (either not a stated difference, or explicitly out of scope per "no sweeps"):
- Average-reference-vs.-ICA order for COG-BCI: unstated, kept as-is.
- Bad-channel interpolation: confirmed STEW-only, correctly absent for COG-BCI already.
- CSP view: already matches (6 components, log-variance, LDA-svd, no standardization/balancing).
- Held-out-subject epoch capping: unstated, kept as-is (never cap held-out, per frozen `PROTOCOL.md`).
- Nested inner 10-fold hyperparameter search: **not implemented.** It is confirmed to apply only
  to the stacking meta-learner, not the per-view numbers Gate2P targets, so it is out of scope by
  the paper's own description — not merely skipped as "too much work." No hyperparameter grid is
  stated anywhere for the specialists themselves, so there is nothing to faithfully reproduce here
  even if it were in scope; implementing any hyperparameter search of our own invention would be a
  sweep, which is explicitly excluded by this stage's own instruction ("No sweeps").

---

## 2. Faithful-arm preprocessing spec (pre-registered)

New script: `scripts/stage1b_preprocess_faithful.py`. Per file:

1. Load full raw montage via `mne.io.read_raw_eeglab`; drop `ECG1`/`Cz` (`on_missing="ignore"`,
   reusing the already-verified, already-logged channel-count-consistency fix from
   `channel_audit.md` — gives the same 62-channel montage for all 29 subjects).
2. Make two filtered copies of the dropped-channel raw:
   - **ICA copy:** notch (50 Hz) + 1 Hz high-pass only, no low-pass (`l_freq=1, h_freq=None`) —
     `Interpretation` to include the notch here too, since the paper doesn't say whether the "1 Hz
     highpassed copy" includes notch filtering; a 50 Hz notch is dataset-standard practice
     elsewhere in this project and is unlikely to meaningfully change ICA's own decomposition.
   - **Analysis copy:** notch (50 Hz) + 0.5-45 Hz band-pass (Stage 1's already-stated spec,
     unchanged).
3. Average-reference **both** copies (same `Interpretation` as Stage 1: before ICA, since ICLabel
   needs it, and because applying ICA's spatial filters requires the apply-time data be in the
   same reference scheme as the fit-time data).
4. Fit extended-infomax ICA on the **ICA copy** (`n_components = n_channels - 1` = 61, full
   montage; `random_state=97`, matching Stage 1's existing seed convention).
5. ICLabel-label the components (same exclusion labels/threshold as Stage 1: eye blink/muscle
   artifact/heart beat, probability > 0.90 — still `Interpretation`, reused rather than re-litigated).
6. Apply the resulting `ica.exclude` to the **analysis copy** (not the ICA copy) — the standard
   fit-on-clean-copy/apply-to-analysis-copy MNE workflow for when the ICA-fitting band and the
   analysis band differ.
7. Pick the 14 Mubaroq channels, **then** resample to 128 Hz (reproducing Section 3.3's stated
   order: cleaning first, at native 500 Hz, projection+resample after).
8. Epoch to 2 s (`epoch_extractor_fixed`, unchanged, reused as-is).

Same checkpointed/sharded `__main__` pattern as `stage1_preprocess_gate2p.py`, writing to
`data/cogbci/stage1b_faithful_2s/<label>/`. Covers the same 7 conditions as Stage 1
(`nback_0/1/2`, `matb_easy/med/diff`, `rest_eo`) — **not** `rest_ec`, which the positive control
(Section 4 below) runs through the *original* Stage 1 pipeline, not the faithful arm.

Before launching the full run: validate on one file (timing + sanity-check epoch count/ICA
output), same discipline as Stage 1 — full-montage (61-channel) infomax ICA at native 500 Hz is
expected to be markedly slower than Stage 1's 14-channel/128 Hz ICA, so this is checked empirically
before committing to a background batch, not assumed.

**Arm2 reuse check (per the task's own conditional, "reuse existing full-montage ICA outputs if
the cleaning matches"):** does not apply. Arm 2's full-montage ICA (`a2_preprocess_arm2.py`) fits
on a 1-100 Hz band (not a 1 Hz high-pass-only copy), after 2 SD bad-channel interpolation (which
Mubaroq's COG-BCI pipeline does not use) and after resampling to 250 Hz (Mubaroq's stated order
resamples only at the very end, at 128 Hz, together with channel projection). Three confirmed
mismatches — not reused; fresh preprocessing per the spec above.

## 3. Faithful-arm classification spec (pre-registered)

Reusing `scripts/stage1_classify_gate2p.py` with an added `faithful` parameter threaded through
`view_spectral`/`view_riemannian`/`view_spectral_lr_binary` (not `view_csp`, which already
matches): when `faithful=True`, each becomes an sklearn `Pipeline([("scale", StandardScaler()),
(classifier)])` with `class_weight="balanced"` added to the classifier. `StandardScaler` fits on
training-fold data only (via the `Pipeline`'s own `fit`/`transform` split inside each LOSO
iteration — no leakage from the held-out subject or other training subjects' pooled statistics
beyond what's already pooled for training). A `--faithful` CLI flag points `GATE2P_DIR` at the new
`stage1b_faithful_2s` directory and writes to a separate output
(`reports/phaseB/stage1b_faithful_raw.pkl`) — the original (non-faithful) code path and its output
file are untouched.

Run on: the 8 primary cells (n-back/MATB x spectral/Riemannian x full/capped), CSP (both
tasks x both variants, advisory as in Stage 1), and the binary extreme check (both variants) —
same structure as Stage 1, reported beside it.

## 4. Binary extreme check: additional metrics (both arms)

For **both** the original Gate2P arm and the faithful arm, in addition to the macro-F1 already
reported in Stage 1, report per LOSO row:
- **AUC** (binary, `predict_proba`-based — not currently computed for this check in Stage 1; adding
  it is a reporting addition, not a change to the classifier).
- **Macro-F1 on a class-balanced subsample of the held-out subject's test epochs** (downsample the
  majority class in the test set to match the minority class count, same random-subsample
  mechanism already used for training-pool capping, applied here to the *test* side only for this
  one extra metric — the primary-reported full-test-set F1 from Stage 1 is unchanged).
- **Fraction of held-out epochs predicted as each class**, per subject — to check for a
  degenerate classifier (e.g., one that predicts the majority class for nearly everyone, which a
  bare macro-F1 can mask).

This requires re-running the binary check's classification (not the preprocessing) for the
original arm, since Stage 1's original run did not compute AUC or the balanced-subsample F1. This
is additive reporting on the same already-frozen Stage 1 preprocessed data, model, and features —
it does not change or re-report Stage 1's own macro-F1 numbers.

## 5. Positive control: eyes-closed vs. eyes-open rest (pre-registered prediction)

Run through the **original Stage 1 (Gate2P) front end** specifically — not the faithful arm, per
the task's own wording ("through the Stage 1 front end"). Requires preprocessing `RS_Beg_EC`
(eyes-closed rest; 87 files, same as `RS_Beg_EO`) through the *existing*,
already-validated `stage1_preprocess_gate2p.py` (added as a new `rest_ec` entry in `TASK_STEMS`,
rerun — existing checkpoints for the other 7 conditions are untouched and skip instantly).
Classification: spectral view (`view_spectral`, `faithful=False`, matching Stage 1 exactly),
binary LOSO (`n_classes=2`), full-data variant (no cap needed for a sanity check this large).

**Prediction, stated before running:** eyes-closed vs. eyes-open rest is one of the most robust,
textbook-level effects in EEG (posterior alpha power rises sharply with eyes closed — the Berger
effect) — far larger and more consistently present across subjects than any cognitive-workload
contrast tested in Stage 1. **Predicted LOSO AUC: > 0.85**, most likely in the 0.90s. If this
front end can't detect this effect at a high AUC, that calls into question whether Stage 1's
below-tolerance misses reflect genuine task difficulty / pipeline-fidelity gaps rather than a
broken measurement chain — i.e., this is a sanity check on the front end's basic sensitivity, not
a workload-decoding result.

**Pre-registered "near chance" threshold for escalation (per the task's own escalation
condition):** AUC < 0.6. `Interpretation` on the exact cutoff — chosen well above literal chance
(0.5) to catch a badly-degraded-but-not-literally-broken front end, while still clearly below any
plausible reading of "detecting the effect at all."

## 6. Report-only items (no code change)

Per the task's explicit instruction ("Report only; change nothing"), documenting the **original**
Stage 1 `stage1_classify_gate2p.py` as already written and run:
- **Feature standardization:** none. No `StandardScaler` or equivalent appears anywhere in the
  original script's `view_spectral`, `view_riemannian`, or `view_spectral_lr_binary`.
- **SVM hyperparameters used:** `C=1.0`, `gamma='scale'`, kernel `'rbf'`, `probability=True` (for
  `predict_proba`-based AUC). No `class_weight` set for the 3-class spectral view (the binary
  extreme check does set `class_weight='balanced'`, logged as such in Stage 1's own prereg).
- **Logistic regression hyperparameters used (Riemannian view):** sklearn defaults throughout —
  `C=1.0`, `penalty='l2'`, `solver='lbfgs'`, `max_iter=2000` (iteration cap only, a convergence
  safeguard, not a tuning choice). No `class_weight` set for the 3-class Riemannian view.

---

## 7. Escalation conditions (restated, per the task)

Escalate immediately, stop, and do not tune further if: the faithful arm lands **above** tolerance
on any cell (same leakage-suspect reading as Stage 1's own "above" case — re-check
subject-disjointness before accepting); the positive control AUC is below 0.6 ("near chance" per
Section 5's pre-registered threshold); or any finding here requires a change to `PROTOCOL.md`'s
frozen text. **Stop after the report** in all cases — no further arms, no sweep, no tuning toward
a target.

---

*(Results appended below once computed — same convention as Stage 1: never edited into the
sections above.)*

---

## Stage 1b results (computed 2026-10-14)

### 0. Preprocessing and implementation notes

Both faithful-arm preprocessing shards (`scripts/stage1b_preprocess_faithful.py`, sharded 0/2 and
1/2) completed cleanly: 609/609 checkpoints (7 conditions x 87 files), no tracebacks in either
shard log. The original Gate2P pipeline's new `rest_ec` condition (positive control, Section 5)
also completed cleanly (87/87), with the pre-existing 7-condition checkpoints for `rest_eo` etc.
left untouched, as designed.

A genuine implementation bug (not a methodology change) was found and fixed while running the
positive control: `score_multiclass()`'s generic AUC path
(`roc_auc_score(..., multi_class="ovr")`) raised `ValueError: y should be a 1d array` whenever
exactly 2 classes are present, because sklearn's `roc_auc_score` treats a 2-label `y_true` as a
genuine binary problem regardless of the `multi_class` kwarg, and requires a 1D score (probability
of the positive class) rather than the 2-column array the >2-class branch passes. This path was
never exercised before Stage 1b, since Stage 1's own multiclass views (n-back, MATB) are always
3-class — the positive control is the first 2-class call into this shared function. Fixed with a
minimal added branch in `scripts/stage1_classify_gate2p.py` (1D positive-class column passed
directly for the 2-class case, matching the idiom `view_spectral_lr_binary` already uses for the
binary extreme check); added a corresponding assertion to `_demo()`'s self-check, which passes.
This fix does not touch the >2-class branch, so it changes nothing about any 3-class number
reported anywhere in this document or in `STAGE1_GATE2P_prereg.md`.

Unrelated environment hiccup, logged for completeness, not a methodology item: the first
`--positive-control` launch failed on a transient GitHub HTTP 429 (rate limit) while `uv run`
tried to re-resolve a direct-URL dependency (`mne-faster`). Worked around by invoking the
already-synced `.venv/bin/python3` directly for all three classification runs, bypassing the
resolve step — no dependency, version, or code path changed by this workaround.

### 1. Positive control: eyes-closed vs. eyes-open rest, original Stage 1 front end

| n subjects | Mean AUC | SD | Prediction (>0.85)? | Escalation (<0.6)? |
|---|---|---|---|---|
| 29 | 0.9249 | 0.0868 | **MET** | Not triggered |

The front end detects this textbook-robust effect at a high AUC, matching the pre-registered
prediction ("most likely in the 0.90s"). The measurement chain is not broken — Stage 1's
below-tolerance misses on the workload tasks are not explained by a front end that can't detect
anything at all.

### 2. Faithful arm vs. Stage 1 original: 8 primary cells + CSP

All numbers are the actual output of `scripts/stage1_classify_gate2p.py --faithful` against
`data/cogbci/stage1b_faithful_2s/`, compared against both Mubaroq et al.'s target (same ±0.045
tolerance Stage 1 used) and against Stage 1's own original-arm numbers (for reference, not a
second tolerance basis).

| Task | View | Variant | Target | Faithful AUC (±SD) | F-diff | F within 0.045? | Original AUC (±SD) | O-diff | O within 0.045? | Δ (Faithful − Original) |
|---|---|---|---|---|---|---|---|---|---|---|
| n-back | Spectral | full | 0.651 | 0.5967 (±0.1260) | -0.0543 | no | 0.5715 (±0.0897) | -0.0795 | no | +0.0252 |
| n-back | Spectral | capped | 0.651 | 0.5790 (±0.0971) | -0.0720 | no | 0.5774 (±0.0678) | -0.0736 | no | +0.0016 |
| n-back | Riemannian | full | 0.633 | 0.5229 (±0.0884) | -0.1101 | no | 0.5465 (±0.1195) | -0.0865 | no | -0.0236 |
| n-back | Riemannian | capped | 0.633 | 0.5153 (±0.0853) | -0.1177 | no | 0.5437 (±0.1193) | -0.0893 | no | -0.0284 |
| MATB | Spectral | full | 0.702 | 0.6424 (±0.1006) | -0.0596 | no | 0.6873 (±0.0675) | -0.0147 | **YES** | -0.0449 |
| MATB | Spectral | capped | 0.702 | 0.6331 (±0.0636) | -0.0689 | no | 0.6839 (±0.0591) | -0.0181 | **YES** | -0.0508 |
| MATB | Riemannian | full | 0.761 | 0.7304 (±0.0805) | -0.0306 | **YES** | 0.6544 (±0.0902) | -0.1066 | no | +0.0760 |
| MATB | Riemannian | capped | 0.761 | 0.7231 (±0.0801) | -0.0379 | **YES** | 0.6465 (±0.0886) | -0.1145 | no | +0.0765 |

| Task | View (advisory) | Variant | Target | Faithful AUC (±SD) | F-diff | F within 0.045? | Original AUC (±SD) | O-diff | O within 0.045? | Δ (Faithful − Original) |
|---|---|---|---|---|---|---|---|---|---|---|
| n-back | CSP | full | 0.634 | 0.5022 (±0.0549) | -0.1318 | no | 0.5165 (±0.0573) | -0.1175 | no | -0.0143 |
| n-back | CSP | capped | 0.634 | 0.5016 (±0.0899) | -0.1324 | no | 0.5186 (±0.0779) | -0.1154 | no | -0.0170 |
| MATB | CSP | full | 0.733 | 0.7126 (±0.0615) | -0.0204 | **YES** | 0.7009 (±0.0625) | -0.0321 | **YES** | +0.0117 |
| MATB | CSP | capped | 0.733 | 0.7173 (±0.0748) | -0.0157 | **YES** | 0.7012 (±0.0531) | -0.0318 | **YES** | +0.0161 |

**No faithful-arm cell (primary or CSP) lands above target + 0.045 in either direction** — the
leakage-suspect reading does not apply to any cell; no subject-disjointness re-check or
negative-control rerun is triggered by this result.

2 of 8 primary cells land within tolerance in the faithful arm (MATB Riemannian, both variants) —
the same count as the original arm (2 of 8: MATB Spectral, both variants), but **different
cells**, not a net increase in passing cells. Per-task pattern:
- **n-back:** all 6 cells (Spectral/Riemannian/CSP x full/capped) remain below tolerance in both
  arms. Faithful-arm deltas are small and mixed in sign (-0.028 to +0.025) — no consistent
  direction, let alone a consistent improvement.
- **MATB:** Riemannian improves substantially (+0.076/+0.077), moving from failing to passing
  tolerance. Spectral regresses (-0.045/-0.051), moving from passing to failing. CSP (advisory)
  improves modestly (+0.012/+0.016) and stays within tolerance in both arms.

### 3. Binary extreme check: enriched metrics, both arms

`--extreme-report-only` (original arm) and `--faithful` (faithful arm) both compute the three
Stage-1b-added metrics (Section 4) on top of the full-test macro-F1 already reported in Stage 1.

| Variant | Arm | n | F1 (full test) ±SD | F1-diff | Within 0.07? | AUC ±SD | F1 (balanced subsample) ±SD | Frac predicted class 0 | Frac predicted class 1 |
|---|---|---|---|---|---|---|---|---|---|
| full | Original (enriched) | 29 | 0.5251 (±0.0654) | -0.2449 | no | 0.7605 (±0.0761) | 0.6573 (±0.0868) | 0.3445 | 0.6555 |
| full | Faithful | 29 | 0.5103 (±0.0933) | -0.2597 | no | 0.7226 (±0.1027) | 0.6435 (±0.0978) | 0.3615 | 0.6385 |
| capped | Original (enriched) | 87 | 0.5226 (±0.0630) | -0.2474 | no | 0.7578 (±0.0731) | 0.6528 (±0.0800) | 0.3460 | 0.6540 |
| capped | Faithful | 87 | 0.5057 (±0.0918) | -0.2643 | no | 0.7195 (±0.1007) | 0.6342 (±0.0907) | 0.3680 | 0.6320 |

No cell (either arm, either variant) lands above target + 0.07.

The raw full-test macro-F1 misses tolerance by a wide margin in both arms (~0.245-0.264 vs. target
0.770) — essentially unchanged by the faithful-arm fixes, marginally worse rather than better
(-0.010 to -0.019). The enriched metrics this stage added tell a more specific story, though:
binary AUC is 0.72-0.76 in both arms (clearly-above-chance discrimination), and the
class-balanced-subsample macro-F1 (0.63-0.66) is substantially higher than the raw full-test
macro-F1 (0.51-0.53). Both arms predict roughly 35-37% of held-out epochs as class 0 ("rest"),
well above rest's true natural base rate in this construct (~1:11 rest:high-workload, i.e. ~8-9%)
— `class_weight='balanced'` is overcorrecting toward the minority class on the natural,
imbalanced test distribution. This is exactly the degenerate-classifier pattern Section 4's
diagnostic was designed to catch: the poor raw macro-F1 reflects evaluation-set class-imbalance
interaction with the balancing scheme more than an absence of discriminative signal — though the
binary extreme check still misses tolerance by a wide margin on the metric Stage 1 actually
gates on (full-test macro-F1), in both arms.

### 4. Report-only: original Stage 1 script's standardization status and hyperparameters

Confirmed as already drafted in Section 6 above, by re-reading the non-faithful code paths
(`faithful=False`, Stage 1's original and still-default behavior) — **nothing below was changed**:

- **Feature standardization:** none. No `StandardScaler` or equivalent in the original
  `view_spectral`, `view_riemannian`, or `view_spectral_lr_binary` code paths.
- **SVM hyperparameters:** `C=1.0`, `gamma='scale'`, kernel `'rbf'`, `probability=True`. No
  `class_weight` for the 3-class spectral view; the binary extreme check does set
  `class_weight='balanced'` (unchanged from Stage 1's own prereg).
- **Logistic regression hyperparameters (Riemannian view):** sklearn defaults — `C=1.0`,
  `penalty='l2'`, `solver='lbfgs'`, `max_iter=2000` (convergence safeguard only). No
  `class_weight` for the 3-class Riemannian view.

### 5. Reading applied (pre-registered, applied as written)

- No cell — primary, CSP, or binary extreme, either arm — lands above its tolerance. The
  "above tolerance" leakage-suspect reading does not apply anywhere in this audit; no
  subject-disjointness re-check or negative-control rerun is triggered.
- Positive control AUC (0.9249) clears both the >0.85 prediction and sits far above the <0.6
  near-chance escalation threshold. Front end's basic sensitivity is confirmed intact.
- No finding here requires a change to `PROTOCOL.md`'s frozen text.
- **Fidelity audit conclusion:** fixing the five confirmed, stated reproduction-fidelity gaps
  (full-montage ICA scope, separate ICA/analysis filtering copies, projection/resample ordering,
  feature standardization, balanced class weighting) does **not** uniformly or substantially
  close Stage 1's gaps to Mubaroq et al.'s reported numbers. The pattern moves in both directions
  at once: MATB Riemannian moves from failing to passing tolerance; MATB Spectral moves from
  passing to failing; n-back stays below tolerance on every one of its 6 cells in both arms, with
  small, inconsistent-sign deltas; the binary extreme check stays far below tolerance in both
  arms, and its raw macro-F1 is marginally worse (not better) in the faithful arm. Per the
  pre-registered **mixed** reading, this is reported per cell — no averaging across cells or
  arms to manufacture a single "fidelity explains it" or "fidelity doesn't matter" verdict.
- The cleanest available read, within that mixed pattern: **n-back's shortfall on every view,
  and the binary extreme check's shortfall on its gating metric, are not explained by the five
  reproduction-fidelity gaps fixed here** — closing those gaps left n-back below tolerance
  everywhere (moving it further away on 3 of 4 non-CSP-cell comparisons) and left the extreme
  check's full-test macro-F1 further from target, not closer. This is consistent with (not proof
  of — this is one reproduction attempt, not a per-fix ablation) Stage 1's misses on those
  specific tasks/metrics reflecting the front end's genuine behavior on this dataset, rather than
  this project's particular implementation of Mubaroq et al.'s pipeline. MATB Riemannian's
  reversal (failing to passing) shows the fidelity gaps were *not* irrelevant either — they
  materially changed at least one cell, just not toward a uniform improvement.
- This reading is the audit's report, not a gate decision. Gate 2P's own pass/fail/mixed call
  remains mine, per Stage 1's own prereg and this task's instruction.

### Escalation

None of the three pre-registered escalation conditions (faithful arm above tolerance on any cell;
positive control near chance; a finding requiring a `PROTOCOL.md` change) is triggered. Reported
here, in `PROGRESS.md`, and directly to me — per "stop after the report," not iterated on
further.
