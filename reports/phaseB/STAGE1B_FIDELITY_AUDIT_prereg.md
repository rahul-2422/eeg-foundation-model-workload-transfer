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
