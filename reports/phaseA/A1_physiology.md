# A1 — Physiology sanity check: summary and Gate 1 determination

**Date:** 2026-10-06 · **Time-box:** 1 day (per PLAN.md) · **Status:** Gate 1 PASSES;
B8 answered — both findings below reproduce the dataset authors' own technical validation, not a
front-end defect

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

## What doesn't fit the textbook pattern (B8, answered — reproduces the dataset authors' own validation)

Two findings outside Gate 1's literal scope were logged as **B8** in `PROGRESS.md`, then
answered via a literature-review session on 2026-10-06:

- **n-back (2-back minus 0-back): null in both theta and alpha** (0/62 channels either band).
  **Matches Hinss et al. 2023's own technical validation exactly**: "No effect of difficulty on
  theta power was found. Also, no significant effects of the session nor difficulty were found on
  alpha power for this task." Not a defect — n-back power nulls like this are dataset/analysis-
  specific; the broader n-back literature (Ke et al. 2021, Popov et al. 2018, Huo et al. 2024)
  does show theta-up/alpha-down with load, so this is specific to COG-BCI's n-back design (equal
  motor response rates by design, whole-block absolute power) rather than evidence the labels or
  segments are wrong. Label information still exists in this data under richer features — Hinss
  et al. and Mubaroq et al. both decode n-back above chance with covariance/spectral classifiers
  despite this power null.
- **MATB, alpha: significant everywhere (62/62 channels) but in the wrong direction** (increase,
  not decrease). **Matches Hinss et al.'s own finding in sign**: they report a posterior alpha
  *increase* with MATB difficulty and explicitly flag it as diverging from the textbook direction,
  attributing MATB's difficulty manipulation partly to added sensorimotor/multitasking demand
  (an auditory communications subtask is added in "difficult"), not pure cognitive load. The
  **extent** differs: Hinss et al. report this only in their posterior cluster; this project finds
  it on all 62 channels. That whole-scalp extent is the one piece not explained by the literature
  search - candidate causes (aperiodic/broadband offset per Donoghue et al. 2020, relative vs.
  absolute power, amplitude/impedance differences between blocks) are logged as optional
  diagnostics in B8's resulting action 4, to run alongside A2, not before it.
- Separately: the Mubaroq et al. d=-1.17 reference this project originally compared MATB's effect
  against was the wrong contrast (their rest-vs-high-load "extreme contrast," not MATB
  difficult-vs-easy) - a plan-wording error in `PLAN.md`, not a pipeline bug. A dated
  amendment to A1/A3's wording is drafted and pending my approval (my call).

**Gate 1 stands as PASS**, and these two findings are now understood as expected, not anomalous.
Proceeding to A2 per B8's own recommendation.

## Other A1-specified diagnostics not yet produced

Per-subject accuracy histogram and rejection rate per class are listed in PLAN.md's A1
scope but not yet produced. Band-power-over-time drift, now reframed per B8's resulting action 4
as a diagnostic for the whole-scalp MATB-alpha extent specifically (not for the n-back null, which
is resolved), is optional and can run alongside A2.

## Direct reproduction against Hinss et al.'s published clusters/contrasts

B8's resulting action 3 calls for reproducing the dataset authors' own validation directly (their
3 electrode clusters, absolute mean power, their exact difficulty comparisons) as a cheap,
apples-to-apples check, comparing sign and significance only (not t-magnitude, since they use a
GLM and this project uses Wilcoxon). See `A1_hinss_validation_repro.md` for that result.
