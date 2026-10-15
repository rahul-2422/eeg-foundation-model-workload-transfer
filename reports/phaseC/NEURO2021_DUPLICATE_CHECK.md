# Phase C — is Neuro2021 a subset of COG-BCI? Duplicate check, pre-registered 2026-10-15

Per `PROGRESS.md`, Blocker B12 (my decision rule). Written and committed **before any Neuro2021 signal is
correlated against COG-BCI**. Only COG-BCI-internal null computation and Neuro2021 file-structure inspection precede it.

## Decision rule (B12, unchanged)
- **Duplicate** if any Neuro2021 participant-session recording matches a COG-BCI recording -> drop Neuro2021 from all
  analyses, add dated amendments to `PLAN.md` / `PROTOCOL.md`, update cards, add no replacement dataset.
- **Not a duplicate** if no recording matches -> keep Neuro2021 as planned; open a new question for any preprocessing ambiguity.
- **Inconclusive** (elevated sub-threshold correlations or non-unique pairings) -> default to **drop**, recorded as inconclusive.

## Structural screen (supporting only, not decisive)
Per participant sessions; files per session; epochs per MATB level (expected 149 x 2 s) vs COG-BCI MATB files of about
299 s; channel names and count; which `.set` is the raw file and whether it is rest or MATB.

## Signal match (decisive)
1. **COG-BCI side:** every MATB file (261 = 29 x 3 sessions x 3 levels) and every resting-state file (`RS_Beg_EO`,
   `RS_Beg_EC`): drop ECG1, 1-40 Hz band-pass (MNE default FIR), resample to 250 Hz. Cached per file (resumable).
2. **Neuro2021 side:** each participant x session x condition: epochs concatenated in stored order into a continuous
   signal, ECG/non-EEG channels dropped. The raw rest file (if raw) gets the same steps as COG-BCI.
3. **Shared channel set:** intersection of channel names; average reference computed over that set on both sides.
4. **Statistic:** for a Neuro2021 recording A and COG-BCI file B, per shared channel the maximum of the normalized
   cross-correlation over lags in +/-10 s (z-scored signals, FFT cross-correlation, full overlap normalization), then
   the **median across channels**. Each Neuro2021 recording is compared with every COG-BCI file of the same family
   (MATB-vs-MATB, rest-vs-rest) in all 29 subjects x 3 sessions.
5. **Null, computed first:** the same statistic for 400 random pairs of **different** COG-BCI recordings of the same
   family (both same-subject-different-session and different-subject pairs), fixed seed.
6. **Match threshold (fixed from the null before any Neuro2021 value is seen):** T = max(null) + 0.10. A recording
   **matches** if its best COG-BCI score is >= T **and** exceeds its second-best score by >= 0.10 (unique pairing).
7. **Reading:** one or more matches -> duplicate. Best scores between max(null) and T, or best >= T without a unique
   pairing -> inconclusive. Otherwise not a duplicate. A Neuro2021 recording that matches a COG-BCI participant's file
   also yields the participant mapping.

## Reporting
Null distribution (min/median/max), per-recording best and second-best, participant mapping if found, outcome,
action taken (`PROGRESS.md`). Escalation not required by B12; reported anyway in `PROGRESS.md`.

## Addendum 2026-10-15 (before any Neuro2021 score): structure seen, null and threshold fixed
- **Structure of the release** (inspected, no correlations yet): 15 participants x 3 sessions. Sessions 1 and 2 hold
  `MATBeasy/MATBmed/MATBdiff` (149 two-second epochs each, 61 EEG channels, 250 Hz, already SOBI/ICLabel-cleaned),
  `RS` (30 cleaned epochs) and `RSraw` (**raw 60 s eyes-open rest, 62 channels, 500 Hz**). Session 3 holds `RS`, `RSraw`
  and `testset` (447 unlabeled epochs, i.e. the three MATB levels pooled). Shared EEG channels with COG-BCI: 61.
- **Additions to the pre-registered comparison:** `testset` is compared as an MATB-family recording (its epoch order may be
  shuffled, which would only lower its score); `RSraw` (no ICA applied) is compared against COG-BCI `RS_Beg_EO` and
  `RS_Beg_EC`; the cleaned `RS` epoch files are not used.
- **Null (400 random pairs of different COG-BCI recordings, 200 MATB + 200 rest, seed 0):** min 0.0357, median 0.0599,
  **max 0.1451**. **Threshold T = 0.1451 + 0.10 = 0.2451**, unique-pairing margin 0.10, both frozen here.
