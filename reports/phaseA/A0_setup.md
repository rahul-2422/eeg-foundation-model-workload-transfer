# A0 — Setup

**Date:** 2026-10-06 · **Time-box:** half a day (per PLAN.md) · **Status:** complete

## 1. Continuous cleaned data vs. 2-second epochs only

**Finding: only 2-second `Epochs` objects exist anywhere in this project's output. No continuous
(post-cleaning) `Raw` data is stored.**

Checked directly: `data/cogbci/full_wang/nback_0/<file>.pkl` holds an `mne.Epochs` object (163
epochs, 2.0s each per epoch), not a continuous `Raw` object.

This isn't an oversight to "fix" by re-running the existing pipeline with continuous output turned
on — it's structural. `faster_artifact_correction()` (this project's cleaning step, reused from
MINDSCOPE) operates on bad-*epoch* detection, per-epoch ICA fitting, and per-epoch bad-channel
interpolation; these operations are defined on an already-epoched `Epochs` object, not on
continuous data. There's no intermediate "cleaned but not yet epoched" state to save in the
current code path.

**Plan for A2's two arms, given this:**
- **Arm 1 (this project's own FASTER pipeline) at 5s epochs:** re-run the existing
  `read_filter()` -> epoch at **5.0s** duration (not 2.0s) -> `faster_artifact_correction()`. Same
  structure, different epoch length parameter - no architecture change needed, since FASTER's
  algorithms are epoch-length-agnostic.
- **Arm 2 (Hinss-matched):** genuinely new code. Hinss et al.'s own protocol cleans *before*
  epoching (full-rank average reference, then ICA+ICLabel, on continuous data), then cuts 5s
  epochs from the cleaned continuous signal. This needs a new preprocessing function operating on
  `Raw` objects, using `mne_icalabel` (not yet confirmed installed - see Section 3).

## 2. Channel audit

Full detail in `channel_audit.md`. Summary: the Hinss et al.-documented Cz inconsistency
(subjects 1-9 missing Cz in the raw data) is real, confirmed directly, but does not propagate into
this project's preprocessed output - `read_filter()`'s unconditional Cz/ECG1 drop already produces
an identical 62-channel list, identically ordered, for all 29 subjects. Verified across all 29,
not just a sample. The 14-channel Emotiv harmonization set (needed later for Phase C) is confirmed
present under the expected names. No fix needed; audit passed.

## 3. Condition-to-file mapping and epoch counts

Confirmed the file-to-condition mapping already established earlier in this project
(`PROGRESS.md`, 2026-09-26 and 2026-09-28 entries): n-back levels are `zeroBACK.set` / `oneBACK.set`
/ `twoBACK.set`; MATB levels are `MATBeasy.set` / `MATBmed.set` / `MATBdiff.set`; resting state is
`RS_Beg_EC.set` / `RS_Beg_EO.set` / `RS_End_Ec.set` / `RS_End_EO.set` (note the inconsistent
capitalization of "Ec"/"EC" between the two End-of-block files vs Beginning-of-block files in the
original dataset's own filenames - not a bug on this project's side, just worth remembering when
writing a loader for A1).

Computed per-subject, per-class epoch counts (post-FASTER-cleaning, pooled across all 3 sessions)
for the 6 task conditions already preprocessed (n-back x3, MATB x3):

- All 29 subjects have complete data for all 6 conditions - no subject is missing a condition
  entirely.
- Counts are consistent across subjects: n-back conditions range ~456-543 epochs/subject (pooled
  over 3 sessions), MATB conditions range ~415-442 epochs/subject.
- **No subject/condition pair flagged as suspiciously low** (threshold: under 50 pooled epochs,
  which would indicate a near-total loss of usable data for that condition - nothing came close).

Resting-state files (4 conditions x 29 subjects x 3 sessions = 87 files per condition) are
confirmed discoverable via the same file-discovery mechanism, but not yet preprocessed - that
happens in A1, which needs them for the eyes-closed/eyes-open alpha positive control.

## Outstanding before A1/A2 can run

- ~~`mne_icalabel` installation not yet confirmed~~ - installed (`mne-icalabel==0.10.0`) and
  verified importable (`label_components`), along with `pyriemann==0.12` (`MDM`, `Covariances`),
  both needed for A2.
- A2's 5-second-epoch preprocessing (both arms) has not been run yet - A0 only confirmed what
  currently exists and what will be needed, per the "setup" scope of this step.

## A0 gate

A0 has no formal numbered gate (Gates 1 and 2 belong to A1 and A2), but its purpose - confirming
the pipeline's actual state before building on it - is satisfied: channel alignment is sound, file
mapping and epoch counts are sound, and the continuous-vs-epoched data question is answered with a
concrete plan rather than left open. Proceeding to A1.
