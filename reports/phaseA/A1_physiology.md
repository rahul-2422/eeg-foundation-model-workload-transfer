# A1 — Physiology sanity check: summary and Gate 1 determination

**Date:** 2026-10-06 · **Time-box:** 1 day (per PLAN.md) · **Status:** Gate 1 PASSES;
one open question (B8) carried forward, not blocking

Full detail in the two component reports:
- `A1_resting_state_control.md` — eyes-closed vs. eyes-open alpha positive control
- `A1_nback_matb_contrasts.md` — n-back and MATB load contrasts (theta, alpha)

## Results against Gate 1's literal criteria (execution plan v2 (`PLAN.md`) Section 4, A1)

> "Gate 1: the eyes-closed alpha positive control passes, and for MATB a group-level effect in the
> expected direction in at least one of theta or alpha."

1. **Positive control: PASS.** Eyes-closed minus eyes-open alpha (8-12 Hz), n=29 subjects. 5/5
   parieto-occipital channels (O1, O2, Pz, P3, P4) significant (FDR q<0.05) and correctly signed
   (increase with eyes closed). 35/62 channels total significant, **all 35 in the expected
   direction** — no wrong-signed channels anywhere, unlike the MATB-alpha result below. Topography
   is posterior-dominant (PO3/PO4/PO7/PO8/O1/O2/Oz/POz are the 8 largest effects), consistent with
   the classic Berger effect rather than a diffuse artifact. This is strong, clean evidence that
   units, channel names/montage, filtering, and the band-power computation are all sound.
2. **MATB, theta: PASS.** 2-back-free, difficult minus easy, n=29. 62/62 channels significant,
   frontal-midline region (Fz, FCz — Cz not in this montage) 2/2 significant and correctly signed
   (increase with load). This alone satisfies Gate 1's "at least one of theta or alpha" clause.

**Gate 1: PASS.** Both required conditions are met.

## What doesn't fit the textbook pattern (B8, open, not blocking Gate 1)

Two findings outside Gate 1's literal scope are logged as **B8** in `PROGRESS.md`, not
quietly set aside:

- **n-back (2-back minus 0-back): null in both theta and alpha** (0/62 channels either band).
  Already partially investigated: ruled out "fixed-length epoching includes a lot of non-task
  dead time" as the cause (trial markers run continuously across ~97% of each n-back recording —
  see B8's 2026-10-06 addendum). Band-power-over-time drift and MATB's own annotation-span are
  still untested.
- **MATB, alpha: significant everywhere (62/62 channels) but in the wrong direction** (increase,
  not the expected decrease) — a same-signed, whole-scalp pattern across both theta and alpha for
  this one contrast, which looks more like a broadband confound (arousal, muscle tension,
  amplitude/impedance difference between MATBeasy and MATBdiff blocks) than a genuine oscillatory
  reversal.

Per PLAN.md's own A3 decision table, "MATB passes, n-back fails" is an anticipated
outcome ("n-back specific bug: labels, event codes, segment selection, block boundaries") to be
synthesized together with A2's results, not a reason to halt Phase A. Gate 1 itself only requires
the positive control plus *a* MATB effect in the expected direction (satisfied via theta) — it
does not require n-back to show an effect or MATB's alpha to be correctly signed. Proceeding to A2
with B8 still open; A3 will revisit it alongside A2's findings.

## Other A1-specified diagnostics not yet produced

Per-subject accuracy histogram, rejection rate per class, and band-power-over-time drift are listed
in PLAN.md's A1 scope but not yet produced — the drift check is the most relevant
unexhausted lead for B8 and is a candidate for the A3 synthesis or my own prioritization call.
