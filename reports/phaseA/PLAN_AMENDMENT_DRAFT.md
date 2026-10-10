# Plan amendment draft — proposed, not applied

This is a **proposed diff** against `PLAN.md`, for my review and approval. It is
**not applied** - `PLAN.md` itself is unedited by this document, per the Phase A
closeout task's explicit instruction. Each section below shows what would change and exactly
where, referencing the plan's current line numbers/section headers as of this writing (commit
`e9c216e`), so it can be reviewed as a diff rather than a rewrite.

Basis for this draft: `PROGRESS.md`, Blocker B10 (A2b diagnostics, A2c controls) - full chain of
evidence summarized in `reports/phaseA/PHASE_A_SUMMARY.md`.

---

## (a) Gate 2's invalid premise - FAIL stays on record

**Where:** execution plan v2 (`PLAN.md`) Section 4, A2, the `Gate 2` bullet (currently: "Arm 2 within +/-5
percentage points of both targets under at least one of the two split types").

**Proposed addition** (as a dated amendment block, same pattern as the existing 2026-10-06
amendments in A1/A3):

> **Amendment [date of approval] — Gate 2's premise.** Gate 2 assumed that a correctly-implemented
> within-session 5-fold CV (shuffled or blocked) on Arm 2 would land near Hinss et al.'s reported
> accuracy if the front end and classifier were sound. A2b/A2c found this premise does not hold:
> within-session accuracy is inflated ~30 points above target by a recording-identity confound
> (A2b Step 2: shape, not scale, drives decoding; A2b Step 3: cross-session/LOSO collapse 30-69
> points; A2c Part 2: same-class-different-session is as discriminable as same-session-different-
> class; A2c Part 1: order is pseudorandomized, ruling out a position confound) - present in both
> arms, uniformly across tasks/bands/split-types. **The recorded result stays FAIL** - Arm 2's
> measured accuracy genuinely misses the +/-5-point target, and that measurement is not disputed.
> What changes is the interpretation: a FAIL under within-session CV is no longer read as evidence
> specifically against this project's classifier implementation; it is evidence that within-session
> CV is not a valid proxy for Hinss et al.'s reported number, whatever split they actually used
> (unstated in the paper - still `UNVERIFIED`). **This is not confirmation the front end is
> defect-free - there is no evidence of a defect, the fingerprint mechanism itself remains
> unidentified, and both arms share the same load/filter/epoch steps upstream of their different
> cleaning (FASTER vs. Hinss-matched ICA). "Both arms show it" rules out an error specific to one
> cleaning method, but is equally consistent with a shared cause anywhere in that common upstream
> code - it is not, by itself, evidence the shared steps are clean.** Pre-check (b) (near-raw, no
> FASTER/no ICA at all, 10 subjects, `reports/phaseA/precheck_b_near_raw.md`) tested this directly:
> same-class-different-session accuracy with *zero* cleaning applied is 98.5-99.8% - matching or
> exceeding both cleaned arms. **The fingerprint is not introduced or amplified by either cleaning
> pipeline** - whatever produces it is present in, or extremely close to, the raw per-recording
> signal itself, upstream of both FASTER and ICA+ICLabel. This narrows the open question (what
> produces it) without resolving it; it is not evidence of a defect anywhere in this project's
> code, cleaned or not. Gate 2 is not re-run or re-defined retroactively; it is marked
> **FAIL (premise invalidated)** rather than **FAIL (cause unknown)**.

---

## (b) New A3 row

**Where:** execution plan v2 (`PLAN.md`) Section 4, A3 decision table (currently 6 rows + the 2026-10-06
amendment note).

**Proposed new row** (appended to the table):

| Outcome | Interpretation | Action |
|---|---|---|
| Arm 2 (or both arms) pass within-session tolerance, but accuracy **collapses under cross-session or LOSO** (drop > 10 points, matching the existing "shuffled vs. blocked" leakage row's own threshold) | Recording-identity confound: within-session accuracy reflects per-recording fingerprint, not a generalizable signal (A2b/A2c, B10) | Do not use within-session accuracy as the primary metric for any claim about load-related decodability. Use subject-disjoint (LOSO) or session-disjoint (cross-session) accuracy as primary, consistent with Phase B Section 5 item 1's own subject-disjoint requirement. Report within-session numbers only as a labeled upper-bound/leakage-sensitivity reference, never as the headline result. |

This row is written broadly enough to catch the general pattern (not just the two specific below-
chance Arm 2 n-back cells found here) should it recur anywhere else in the project.

---

## (c) Phase B rules

**Where:** execution plan v2 (`PLAN.md`) Section 5, "Phase B: freeze the evaluation protocol..." (currently
10 numbered items).

**Proposed additions** (as new numbered items, or folded into existing ones where noted):

1. **File-level analysis unit (new item).** Every protocol (P1-P5) must report accuracy broken
   down by source recording file, not only by subject or epoch, as a standing diagnostic - not a
   one-off. Specifically: per held-out file, the fraction of its epochs assigned to the modal
   predicted label (the per-file assignment check this closeout ran for Phase A). A result where
   most files are near-uniformly classified (high modal fraction) regardless of whether the modal
   label is correct is a flag for a recording-identity confound and must be reported alongside
   the headline accuracy, not silently dropped.
2. **Alignment units must contain all classes (new item, or fold into Section 5 item 1,
   "Splits").** Whatever unit is used to define a held-out split (subject, session, or a cross-
   dataset alignment unit) must include examples of every class being compared. A split or
   alignment scheme that lets a held-out unit systematically miss a class confounds class with
   recording/unit identity by construction - exactly the failure mode A2c Part 2 demonstrated
   directly (same-class-different-session is as discriminable as same-session-different-class).
3. **n-back pre-registered as secondary (new item).** For any headline FM-vs-task-specific
   comparison, n-back is treated as a secondary/exploratory task, MATB (or whichever task Phase C
   settles on as primary) as primary. This is pre-registered now, before Phase B or C run any
   comparison, rather than decided post-hoc after seeing which task's numbers look better -
   avoiding exactly the selection-on-the-test-subjects risk Section 2 rule 3 already warns against
   for configurations; the same logic applies to task choice. Basis: n-back showed the most severe
   cross-session collapse of any task/arm combination in A2b/A2c (two cells at or below chance).
4. **Recording-level negative control retained (reinforces existing Section 5 item 3, "Negative
   control, mandatory").** No wording change needed - flagging explicitly that this control (shuffle
   class labels at the block/recording level, not epoch level) is exactly the mechanism that
   would have caught A2b/A2c's finding had it been run earlier, and must not be weakened,
   skipped, or scoped down in Phase B's actual implementation.

---

## (d) Flag: Wang/A4 targets may share this confound (unverified)

**Where:** execution plan v2 (`PLAN.md`) Section 4, A4 (currently gated "only if Gate 2 passes" - which,
per (a) above, it formally has not, so A4 as originally scoped still does not start).

**Proposed addition:**

> **Flag, unverified.** A4's targets (Wang et al. 2024 Table II: LDA 74.45%, SVM 74.04%, kNN
> 72.91%, NB 69.41%, COG-BCI within-subject) come from a "source task plus 20s per class of target
> calibration" protocol whose exact split design (within-session vs. cross-session/subject) is not
> stated in this project's reading of the paper. Given A2b/A2c found a recording-identity confound
> specifically in within-session evaluation on this same dataset, **it is not established whether
> Wang et al.'s own within-subject numbers are measured under a split that would show the same
> inflation.** This is not a claim that Wang et al.'s result is wrong - only that it has not been
> checked, and the same diagnostic (A2c Part 2's file-identity control, or a cross-session/LOSO
> re-evaluation) should be applied to any future A4-style reproduction before treating 69-74% as a
> clean comparison target. Logged here rather than asserted either way.

---

## Not proposed here

This draft does not propose starting A4 or Phase B, choosing an A3 row for the actual recorded
outcome, or changing Gate 2's FAIL to anything else. Those are my calls - see
`reports/phaseA/PHASE_A_SUMMARY.md`'s go/no-go options and `PROGRESS.md`.
