# A0.2 — Channel audit

**Date:** 2026-10-06
**Concern being tested** (execution plan v2 (`PLAN.md`) A0, item 2): Hinss et al. 2023 state *"For participants
1 to 9 the electrode Cz was not recorded."* If this inconsistency survives into this project's
preprocessed features without being normalized away, per-subject feature vectors would be
misaligned whenever anything pools across subjects (LOSO, PCA, covariance estimation) — channel
slot *N* would mean a different physical electrode for subjects 1-9 than for subjects 10-29.

## Raw data: the inconsistency is real

Checked `sub-01, sub-05, sub-09` (inside Hinss's reported range) against `sub-10, sub-15, sub-29`
(outside it), reading the raw `.set` files directly before any of this project's own processing:

| Subject | Raw channel count | Has Cz | Has ECG1 |
|---|---:|---|---|
| sub-01 | 63 | No | Yes |
| sub-05 | 63 | No | Yes |
| sub-09 | 63 | No | Yes |
| sub-10 | 64 | Yes | Yes |
| sub-15 | 64 | Yes | Yes |
| sub-29 | 64 | Yes | Yes |

Confirms Hinss et al.'s note exactly: subjects 1-9 have one fewer raw channel (missing Cz),
subjects 10-29 have it.

## After this project's preprocessing: already resolved, not a bug

This project's `read_filter()` (`scripts/cogbci_preprocessing.py`, inherited from the MINDSCOPE
pipeline per PLAN.md) unconditionally drops `ECG1` and `Cz` for every subject
(`on_missing="ignore"`), specifically because of this known inconsistency (per the original
MINDSCOPE code comment: *"dropping ecg1 and cz channels as cz is not present in all samples"*).

Verified this actually produces consistent output, not just assumed it from the code comment:
ran `read_filter()` on all 29 subjects (one representative recording each) and compared the
resulting channel name lists, including order:

- **Number of distinct (channel-list, order) combinations across all 29 subjects: 1.**
- Every subject ends up with the identical 62-channel list in the identical order:
  `Fp1, Fz, F3, F7, FT9, FC5, FC1, C3, T7, CP5, CP1, Pz, P3, P7, O1, Oz, O2, P4, P8, TP10, CP6,
  CP2, FCz, C4, T8, FT10, FC6, FC2, F4, F8, Fp2, AF7, AF3, AFz, F1, F5, FT7, FC3, C1, C5, TP7,
  CP3, P1, P5, PO7, PO3, POz, PO4, PO8, P6, P2, CPz, CP4, TP8, C6, C2, FC4, FT8, F6, AF8, AF4, F2`

**Conclusion: the Cz inconsistency does not propagate into this project's preprocessed features.**
It was already handled, by design, before this audit — not a newly-fixed bug, but worth confirming
directly rather than trusting the code comment at face value, since a wrong "ignore" behavior
(e.g., silently keeping Cz when present, dropping only when absent) could easily have produced the
exact misalignment this audit was designed to catch.

## Secondary check: 14-channel Emotiv harmonization set (for Phase C)

PLAN.md also asks to verify the 14 Emotiv-headset channel names (used later for
cross-dataset harmonization against STEW) exist under those exact names in COG-BCI's montage:
`AF3, F7, F3, FC5, T7, P7, O1, O2, P8, T8, FC6, F4, F8, AF4`.

**All 14 are present** in the 62-channel list above, under those exact names. This item is no
longer `UNVERIFIED` as flagged in the plan.

## Gate relevance

This audit doesn't correspond to a numbered Gate on its own, but it's a prerequisite check for
every pooled/cross-subject step in Phase A onward (A1's group-level contrasts, A2's LOSO evaluation,
A4, and everything in Phases B-E). Passed cleanly — no channel-alignment fix needed before
proceeding.
