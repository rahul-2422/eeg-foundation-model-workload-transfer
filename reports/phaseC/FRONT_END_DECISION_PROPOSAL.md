# Phase C — primary front end for the cross-dataset study (PROPOSAL, awaiting approval)

**Status: proposal only. Nothing below is applied to `PROTOCOL.md` or `PLAN.md` yet —
stopping here per my explicit instruction ("Stop for my approval on this item").**

---

## 1. Arm 2 (Phase A baseline) and Gate 2P: same MATB labels?

**Confirmed: YES, same labels.** Both use the identical COG-BCI file-stem mapping for the MATB
3-class task:

```
matb_easy -> "MATBeasy", matb_med -> "MATBmed", matb_diff -> "MATBdiff"
```

(`scripts/a2_preprocess_arm2.py` line 34 and `scripts/stage1_preprocess_gate2p.py` line 33 -
identical dict.) The underlying recordings and class definitions are the same; what differs
entirely is the **front end**: Arm 2 uses 10 Hinss-spec channels, 5 s epochs, 250 Hz,
Hinss-matched ICA cleaning, per-band (theta/alpha) covariance + Riemannian MDM. Gate2P uses 14
Emotiv channels, 2 s epochs, 128 Hz, its own ICA, and three broadband views (spectral-SVM,
Riemannian-LR, CSP-LDA).

**Side by side (LOSO, macro-OvR AUC, n=29 subjects, MATB 3-class):**

| Arm / pipeline | Band / view | Mean AUC (+/-SD) |
|---|---|---|
| Arm 2 (10ch/5s/250Hz, Phase A baseline) | theta | 0.5709 (+/-0.0815) |
| Arm 2 (10ch/5s/250Hz, Phase A baseline) | alpha | 0.5698 (+/-0.0806) |
| Gate2P original (14ch/2s/128Hz) | Spectral, full | 0.6873 (+/-0.0675) |
| Gate2P original (14ch/2s/128Hz) | Riemannian, full | 0.6544 (+/-0.0902) |
| Gate2P faithful (14ch/2s/128Hz, full-montage ICA) | Spectral, full | 0.6424 (+/-0.1006) |
| Gate2P faithful (14ch/2s/128Hz, full-montage ICA) | Riemannian, full | 0.7304 (+/-0.0805) |

**Caveat, stated plainly:** this is the same task/label construct through substantially different
pipelines, not an ablation that isolates "channel count" or "epoch length" as the cause of the
~0.08-0.16 AUC gap between Arm 2 and Gate2P. It is reported side by side because the labels match,
not because the comparison is apples-to-apples on everything else. Treat it as a sanity point
(every Gate2P variant beats Arm 2's plain baseline on MATB, which is at least directionally
consistent with Gate2P's richer front end helping) rather than a causal claim.

---

## 2. Proposed rule: single primary front end for cross-dataset arms

**my suggested rule:** STEW has only 14 native channels, so the 14-channel faithful pipeline
(`scripts/stage1b_preprocess_faithful.py`'s approach: clean on the full native montage, project to
the 14 Emotiv channels only after cleaning) is the default front end for cross-dataset arms.

**Why decide by rule, not by result:** picking a front end after seeing which one scores best on
a particular dataset/cell is the same selection-on-the-test-subjects problem `PROTOCOL.md` Section
6 ("Rule 6") already guards against for hyperparameters - choosing a *pipeline* post-hoc has the
same failure mode. A rule fixed in advance, justified by a structural property of the datasets
(channel count), avoids that regardless of which pipeline happens to score higher on any one cell.

**What adopting this rule means concretely, dataset by dataset:**

| Dataset | Native channel count | Under this rule |
|---|---|---|
| COG-BCI | 62 (after `ECG1`/`Cz` drop) | Full-montage ICA, project to 14 channels **after** cleaning - i.e. `scripts/stage1b_preprocess_faithful.py`'s approach, already built and run in Stage 1b. This **replaces** Gate2P's original pipeline (14-channel-first, then ICA) as the project's default for cross-dataset work going forward - Gate2P's original pipeline stays on record as Stage 1's own result, not deleted or rerun. |
| STEW | 14 (native - no larger montage exists to clean on) | Cannot follow the same recipe - there is no full montage to fit ICA on. Falls back to the project's **already-planned, not-yet-built** STEW-specific cleaning (execution plan v2 (`PLAN.md`) Section 6 item 4: frontal-correlation EOG-proxy ICA rejection + MAD bad-channel detection/interpolation, since ICLabel is unreliable below ~20 channels). The 14-channel *feature space* still matches COG-BCI's post-projection output - what differs is necessarily the cleaning method, not the final channel set. |
| Neuro2021 | **UNVERIFIED** (not downloaded - see `DATASET_CARDS.md`) | Rule's applicability is contingent on its actual native channel count once downloaded. If >=~20 channels, treat like COG-BCI (full-montage ICA then project to 14); if close to 14, treat like STEW (EOG-proxy route). This is a real open dependency, not a formality - flagging it rather than assuming either path. |

**This rule is consistent with, and operationalizes, what execution plan v2 (`PLAN.md`) Section 6 items 4-5
already planned** (one pipeline for all datasets except where channel count forces a difference;
14-channel harmonization; EOG-proxy for STEW) - it is not a new invention, it resolves *how* to
apply that existing plan to COG-BCI specifically, now informed by Stage 1b's finding that the
full-montage-ICA-then-project ordering genuinely changes results (e.g. MATB Riemannian moved from
failing to passing Gate2P's own tolerance under this exact ordering change).

**What this decision would NOT do:** it would not retroactively change anything already reported
(Gate2P's original-arm numbers, Stage 1b's own comparison table) - those stay on record exactly as
computed. It would set the pipeline used for *new* cross-dataset work from Phase C forward.

**Stopping here for approval**, per instruction. If approved, the next step is folding this into
`PROTOCOL.md` as a dated amendment (per its own "any future change is a dated amendment" rule) and
execution plan v2 (`PLAN.md`) Section 6 item 4, naming COG-BCI's pipeline explicitly rather than leaving it
implicit.
