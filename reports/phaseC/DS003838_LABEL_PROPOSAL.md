# ds003838 label mapping: PROPOSED Section 14 amendment (NOT APPLIED; awaiting my approval)

Facts: `DATASET_CARDS.md` (ds003838 section). Nothing below is written into `PROTOCOL.md`.

## Proposed mapping (my suggestion, with design details to be fixed)
- **high = memory trials with 13 digits; low = passive listening (control) to 13 digits.** Same auditory stimuli, eyes open
  (inferred, see card), one recording. The eyes-closed `task-rest` recording is **not used**.
- **Epoch unit:** 2 s epochs aligned to digit onsets across the encoding period of each 13-digit sequence (digit 1 onset to digit 13
  onset + 2 s, 13 epochs per sequence). Retention/recall phases are excluded so that stimulus timing is identical for both classes.
- **Expected size per subject:** about 36 x 13 = 468 high epochs and 18 x 13 = 234 low epochs, i.e. 2:1 (66.7% high), 65 subjects.
- **Sensitivity (reported, not primary):** memory 13-digit trials restricted to those with the first digit correctly recalled; 9-digit
  trials as a lower-load "medium" level for a graded contrast.

## Points that need a decision or that the files could not settle
1. **Construct differs from Section 14's primary mapping.** Section 14 is rest (eyes open, nothing to do) vs demanding task;
   here "low" is a task (passive listening), so the contrast is memory load, not task-vs-rest. It is closer to the construct-clean
   within-task mappings (0-back vs 2-back). Is ds003838 a third arm of the harmonized "extreme" construct, or a within-task
   graded arm? Needs my call before any cross-dataset claim.
2. **Block structure.** Control sequences come in short blocks (3) alternating with memory blocks (about 12), so label is blocked in
   time within the recording. Subject-disjoint LOSO is unaffected; any within-subject split must use blocks, not epochs (Section 1/2).
3. **Overload.** About 73% of 13-digit memory digits were forgotten, so "high" is partly overload, not graded load (the dataset's own
   Psychophysiology paper concerns working-memory overload). Restricting to correct recall (sensitivity above) changes the class.
4. **Eyes open** during the task is inferred, not stated in the sidecars.
5. **Class prior** is 2:1 here vs about 1:11 for the frozen COG-BCI construct (policy: AUC primary, Section 7 amendment).

## Stop
Awaiting approval of the mapping (item 5 only). No classification has been run on ds003838.
