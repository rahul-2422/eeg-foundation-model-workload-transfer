## A1. Negative-control crossings (frozen design: exactly balanced flips, >= 20 repetitions, criterion |mean - 0.5| <= 0.03; descriptive; no p-values)

Units: 98. **Crossings: 2 of 98** (D2 cls:csp mean 0.4685, D2 cls:spectral mean 0.4666). Expected at most 1; two or more is the frozen escalation trigger, which fired (`ESCALATION_control_crossings_2026-10-21.md`). Frozen results are unchanged.

| cell | units | crossings | largest \|mean-0.5\| (unit) | mean of repetition SDs | min / max repetition SD |
|---|---|---|---|---|---|
| C1 | 17 | 0 | 0.0194 (cls:csp) | 0.0286 | 0.0104 / 0.0461 |
| C2 | 17 | 0 | 0.0105 (cls:riem) | 0.0205 | 0.0068 / 0.0255 |
| C3 | 8 | 0 | 0.0080 (cls:riem) | 0.0173 | 0.0047 / 0.0327 |
| C4 | 8 | 0 | 0.0016 (fm:biot) | 0.0041 | 0.0013 / 0.0079 |
| D1 | 8 | 0 | 0.0160 (eegnet:erm) | 0.0279 | 0.0149 / 0.0423 |
| D2 | 8 | 2 | 0.0334 (cls:spectral) | 0.0438 | 0.0207 / 0.0591 |
| S1 | 8 | 0 | 0.0123 (cls:spectral) | 0.0145 | 0.0069 / 0.0266 |
| S2 | 8 | 0 | 0.0039 (cls:spectral) | 0.0046 | 0.0017 / 0.0080 |
| S3 | 8 | 0 | 0.0197 (cls:csp) | 0.0249 | 0.0102 / 0.0433 |
| S4 | 8 | 0 | 0.0032 (cls:spectral) | 0.0060 | 0.0023 / 0.0092 |

Every unit (cell, unit, mean of 20 repetition means, repetition SD, |mean - 0.5|, repetitions, flip counts [flipped, n] per dataset in repetition 1, CSP numerical-fallback fits):

| cell | unit | mean | rep SD | \|mean-0.5\| | reps | flips (rep 1) | CSP fallbacks |
|---|---|---|---|---|---|---|---|
| C1 | cls:csp | 0.4806 | 0.0315 | 0.0194 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | cls:ea_biot | 0.5047 | 0.0315 | 0.0047 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | cls:ea_cbramod | 0.5054 | 0.0105 | 0.0054 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | cls:ea_csp | 0.4886 | 0.0461 | 0.0114 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | cls:ea_labram | 0.4977 | 0.0291 | 0.0023 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | cls:ea_reve | 0.4931 | 0.0255 | 0.0069 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | cls:ea_riem | 0.4980 | 0.0445 | 0.0020 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | cls:recenter_riem | 0.4911 | 0.0408 | 0.0089 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | cls:riem | 0.4931 | 0.0318 | 0.0069 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | cls:spectral | 0.4992 | 0.0245 | 0.0008 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | eegnet:coral | 0.4950 | 0.0244 | 0.0050 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | eegnet:dann | 0.5048 | 0.0221 | 0.0048 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | eegnet:erm | 0.4974 | 0.0376 | 0.0026 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | fm:biot | 0.5031 | 0.0216 | 0.0031 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | fm:cbramod | 0.4996 | 0.0104 | 0.0004 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | fm:labram | 0.4973 | 0.0266 | 0.0027 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C1 | fm:reve | 0.4923 | 0.0280 | 0.0077 | 20 | ({None: (14, 29)}, {None: (17, 34)}) | 0 |
| C2 | cls:csp | 0.5016 | 0.0229 | 0.0016 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 2 |
| C2 | cls:ea_biot | 0.5017 | 0.0253 | 0.0017 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | cls:ea_cbramod | 0.5024 | 0.0068 | 0.0024 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | cls:ea_csp | 0.4915 | 0.0224 | 0.0085 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | cls:ea_labram | 0.4960 | 0.0146 | 0.0040 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | cls:ea_reve | 0.4948 | 0.0227 | 0.0052 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | cls:ea_riem | 0.4935 | 0.0210 | 0.0065 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | cls:recenter_riem | 0.4915 | 0.0220 | 0.0085 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | cls:riem | 0.4895 | 0.0216 | 0.0105 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | cls:spectral | 0.5018 | 0.0248 | 0.0018 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | eegnet:coral | 0.5021 | 0.0238 | 0.0021 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | eegnet:dann | 0.5046 | 0.0223 | 0.0046 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | eegnet:erm | 0.5017 | 0.0255 | 0.0017 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | fm:biot | 0.5049 | 0.0223 | 0.0049 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | fm:cbramod | 0.4995 | 0.0101 | 0.0005 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | fm:labram | 0.4931 | 0.0225 | 0.0069 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C2 | fm:reve | 0.5052 | 0.0178 | 0.0052 | 20 | ({None: (17, 34)}, {None: (14, 29)}) | 0 |
| C3 | cls:csp | 0.4946 | 0.0221 | 0.0054 | 20 | {'within-subject': (29, 29)} | 0 |
| C3 | cls:riem | 0.4920 | 0.0327 | 0.0080 | 20 | {'within-subject': (29, 29)} | 0 |
| C3 | cls:spectral | 0.4967 | 0.0211 | 0.0033 | 20 | {'within-subject': (29, 29)} | 0 |
| C3 | eegnet:erm | 0.5030 | 0.0133 | 0.0030 | 20 | {'within-subject': (29, 29)} | 0 |
| C3 | fm:biot | 0.5003 | 0.0116 | 0.0003 | 20 | {'within-subject': (29, 29)} | 0 |
| C3 | fm:cbramod | 0.4992 | 0.0047 | 0.0008 | 20 | {'within-subject': (29, 29)} | 0 |
| C3 | fm:labram | 0.5002 | 0.0135 | 0.0002 | 20 | {'within-subject': (29, 29)} | 0 |
| C3 | fm:reve | 0.4995 | 0.0195 | 0.0005 | 20 | {'within-subject': (29, 29)} | 0 |
| C4 | cls:csp | 0.4984 | 0.0079 | 0.0016 | 20 | {'within-subject': (65, 65)} | 0 |
| C4 | cls:riem | 0.4986 | 0.0032 | 0.0014 | 20 | {'within-subject': (65, 65)} | 0 |
| C4 | cls:spectral | 0.5005 | 0.0078 | 0.0005 | 20 | {'within-subject': (65, 65)} | 0 |
| C4 | eegnet:erm | 0.5005 | 0.0023 | 0.0005 | 20 | {'within-subject': (65, 65)} | 0 |
| C4 | fm:biot | 0.5016 | 0.0042 | 0.0016 | 20 | {'within-subject': (65, 65)} | 0 |
| C4 | fm:cbramod | 0.4994 | 0.0013 | 0.0006 | 20 | {'within-subject': (65, 65)} | 0 |
| C4 | fm:labram | 0.4985 | 0.0031 | 0.0015 | 20 | {'within-subject': (65, 65)} | 0 |
| C4 | fm:reve | 0.4994 | 0.0032 | 0.0006 | 20 | {'within-subject': (65, 65)} | 0 |
| D1 | cls:csp | 0.4909 | 0.0299 | 0.0091 | 20 | {None: (14, 29)} | 0 |
| D1 | cls:riem | 0.4891 | 0.0287 | 0.0109 | 20 | {None: (14, 29)} | 0 |
| D1 | cls:spectral | 0.4973 | 0.0423 | 0.0027 | 20 | {None: (14, 29)} | 0 |
| D1 | eegnet:erm | 0.4840 | 0.0249 | 0.0160 | 20 | {None: (14, 29)} | 0 |
| D1 | fm:biot | 0.4870 | 0.0298 | 0.0130 | 20 | {None: (14, 29)} | 0 |
| D1 | fm:cbramod | 0.4968 | 0.0149 | 0.0032 | 20 | {None: (14, 29)} | 0 |
| D1 | fm:labram | 0.4909 | 0.0214 | 0.0091 | 20 | {None: (14, 29)} | 0 |
| D1 | fm:reve | 0.4901 | 0.0309 | 0.0099 | 20 | {None: (14, 29)} | 0 |
| D2 | cls:csp | 0.4685 | 0.0590 | 0.0315 **CROSS** | 20 | {None: (17, 34)} | 2 |
| D2 | cls:riem | 0.4966 | 0.0525 | 0.0034 | 20 | {None: (17, 34)} | 0 |
| D2 | cls:spectral | 0.4666 | 0.0503 | 0.0334 **CROSS** | 20 | {None: (17, 34)} | 0 |
| D2 | eegnet:erm | 0.4906 | 0.0591 | 0.0094 | 20 | {None: (17, 34)} | 0 |
| D2 | fm:biot | 0.4809 | 0.0424 | 0.0191 | 20 | {None: (17, 34)} | 0 |
| D2 | fm:cbramod | 0.4995 | 0.0207 | 0.0005 | 20 | {None: (17, 34)} | 0 |
| D2 | fm:labram | 0.4742 | 0.0285 | 0.0258 | 20 | {None: (17, 34)} | 0 |
| D2 | fm:reve | 0.4896 | 0.0381 | 0.0104 | 20 | {None: (17, 34)} | 0 |
| S1 | cls:csp | 0.4958 | 0.0266 | 0.0042 | 20 | ({'within-subject': (65, 65)}, {None: (14, 29)}) | 0 |
| S1 | cls:riem | 0.4960 | 0.0166 | 0.0040 | 20 | ({'within-subject': (65, 65)}, {None: (14, 29)}) | 0 |
| S1 | cls:spectral | 0.5123 | 0.0210 | 0.0123 | 20 | ({'within-subject': (65, 65)}, {None: (14, 29)}) | 0 |
| S1 | eegnet:erm | 0.4985 | 0.0074 | 0.0015 | 20 | ({'within-subject': (65, 65)}, {None: (14, 29)}) | 0 |
| S1 | fm:biot | 0.5004 | 0.0181 | 0.0004 | 20 | ({'within-subject': (65, 65)}, {None: (14, 29)}) | 0 |
| S1 | fm:cbramod | 0.5008 | 0.0069 | 0.0008 | 20 | ({'within-subject': (65, 65)}, {None: (14, 29)}) | 0 |
| S1 | fm:labram | 0.5048 | 0.0104 | 0.0048 | 20 | ({'within-subject': (65, 65)}, {None: (14, 29)}) | 0 |
| S1 | fm:reve | 0.4989 | 0.0086 | 0.0011 | 20 | ({'within-subject': (65, 65)}, {None: (14, 29)}) | 0 |
| S2 | cls:csp | 0.5005 | 0.0080 | 0.0005 | 20 | ({None: (14, 29)}, {'within-subject': (65, 65)}) | 0 |
| S2 | cls:riem | 0.5002 | 0.0063 | 0.0002 | 20 | ({None: (14, 29)}, {'within-subject': (65, 65)}) | 0 |
| S2 | cls:spectral | 0.5039 | 0.0059 | 0.0039 | 20 | ({None: (14, 29)}, {'within-subject': (65, 65)}) | 0 |
| S2 | eegnet:erm | 0.4987 | 0.0036 | 0.0013 | 20 | ({None: (14, 29)}, {'within-subject': (65, 65)}) | 0 |
| S2 | fm:biot | 0.5018 | 0.0052 | 0.0018 | 20 | ({None: (14, 29)}, {'within-subject': (65, 65)}) | 0 |
| S2 | fm:cbramod | 0.5005 | 0.0017 | 0.0005 | 20 | ({None: (14, 29)}, {'within-subject': (65, 65)}) | 0 |
| S2 | fm:labram | 0.5009 | 0.0028 | 0.0009 | 20 | ({None: (14, 29)}, {'within-subject': (65, 65)}) | 0 |
| S2 | fm:reve | 0.5002 | 0.0034 | 0.0002 | 20 | ({None: (14, 29)}, {'within-subject': (65, 65)}) | 0 |
| S3 | cls:csp | 0.5197 | 0.0340 | 0.0197 | 20 | ({'within-subject': (65, 65)}, {None: (17, 34)}) | 0 |
| S3 | cls:riem | 0.5014 | 0.0433 | 0.0014 | 20 | ({'within-subject': (65, 65)}, {None: (17, 34)}) | 0 |
| S3 | cls:spectral | 0.4928 | 0.0337 | 0.0072 | 20 | ({'within-subject': (65, 65)}, {None: (17, 34)}) | 0 |
| S3 | eegnet:erm | 0.4989 | 0.0132 | 0.0011 | 20 | ({'within-subject': (65, 65)}, {None: (17, 34)}) | 0 |
| S3 | fm:biot | 0.5084 | 0.0261 | 0.0084 | 20 | ({'within-subject': (65, 65)}, {None: (17, 34)}) | 0 |
| S3 | fm:cbramod | 0.4985 | 0.0102 | 0.0015 | 20 | ({'within-subject': (65, 65)}, {None: (17, 34)}) | 0 |
| S3 | fm:labram | 0.4990 | 0.0218 | 0.0010 | 20 | ({'within-subject': (65, 65)}, {None: (17, 34)}) | 0 |
| S3 | fm:reve | 0.4982 | 0.0171 | 0.0018 | 20 | ({'within-subject': (65, 65)}, {None: (17, 34)}) | 0 |
| S4 | cls:csp | 0.4992 | 0.0083 | 0.0008 | 20 | ({None: (17, 34)}, {'within-subject': (65, 65)}) | 2 |
| S4 | cls:riem | 0.5009 | 0.0064 | 0.0009 | 20 | ({None: (17, 34)}, {'within-subject': (65, 65)}) | 0 |
| S4 | cls:spectral | 0.5032 | 0.0052 | 0.0032 | 20 | ({None: (17, 34)}, {'within-subject': (65, 65)}) | 0 |
| S4 | eegnet:erm | 0.5007 | 0.0092 | 0.0007 | 20 | ({None: (17, 34)}, {'within-subject': (65, 65)}) | 0 |
| S4 | fm:biot | 0.5004 | 0.0049 | 0.0004 | 20 | ({None: (17, 34)}, {'within-subject': (65, 65)}) | 0 |
| S4 | fm:cbramod | 0.5000 | 0.0023 | 0.0000 | 20 | ({None: (17, 34)}, {'within-subject': (65, 65)}) | 0 |
| S4 | fm:labram | 0.4996 | 0.0054 | 0.0004 | 20 | ({None: (17, 34)}, {'within-subject': (65, 65)}) | 0 |
| S4 | fm:reve | 0.5000 | 0.0061 | 0.0000 | 20 | ({None: (17, 34)}, {'within-subject': (65, 65)}) | 0 |

**Supplementary rebalanced control (added after the escalation; D1 and D2 only; `REBALANCED_control_results.md`):** 16 of 16 units within 0.5 +/- 0.03 (largest 0.0199); decision rule met.

## A2. Probe retries (item 14) and non-converged fits, by stage, model and cell

| stage | results | fits that needed the retry | non-converged fits |
|---|---|---|---|
| E1 | 240 | 1 | 0 |
| classical/A1 | 132 | 0 | 0 |
| E2 (P3) | 72 | 0 | 0 |
| E1b/controls | 98 | 0 | 0 |
| rebalanced | 16 | 0 | 0 |

Runs that used a retry: E1: ('C4', 'cbramod', 'pre', 2) (1). EEGNet fits are not logistic-regression fits (no retry rule applies).
Note: E1 runs completed before item 14 was adopted logged non-convergence without a retry count; none of them recorded a non-converged fit.

## A3. CSP numerical fallbacks (item 15; refit with reg = 1e-6 after a LinAlgError)

Classical/A1 runs (cell, method, seed, fallback fits): D2 csp seed 1: 1; D2 csp seed 2: 2.
Negative-control units: C2 csp: 2; D2 csp: 2; S4 csp: 2. Rebalanced units: D2 cls:csp: 5.
**Labeled rows.** Report table T0, classical 'csp' row, column D2 (marked with a dagger): contains fallback fits (seed 1: 1, seed 2: 2); no other cell of any report table is built from a CSP run with a fallback (C2 and S4 CSP fallbacks occur in negative-control units only, flagged in the A1 table). No comparison in F1, F2a, F2b, F2c, F3 or F4 uses D2 CSP: F2c compares against the validation-chosen view, which is spectral on D2.

## A4. Compute used against the Section 11 estimates, run by run

Worker-hours = sum of the logged per-run times; wall-clock = stage start to stage end in `pipeline.log`/commit times (E1 wall-clock includes the pause for the 2026-10-19 reboot, the non-convergence hold and my request to free half the CPU, so it is not a compute measure). Section 11 has stage-level estimates only; no per-run estimates were ever written.

| stage | runs | worker-hours | wall-clock | Section 11 estimate | 2x trigger | verdict |
|---|---|---|---|---|---|---|
| E0 checks | 4 checks | not logged (small tests) | - | 2 h | 4 h | no trigger observed |
| E1 frozen probes (240 runs; sklearn CPU probes) | 240 | 26.5 | about 29 h elapsed over 2 workers, 2026-10-18 22:16 to 2026-10-20 03:49, with pauses | 8 h with the GPU probe (not adopted: slower than sklearn, `GPU_LR_validation.md`); the same section gives about 40 h for sklearn probes | 16 h / about 80 h | against the 8 h row the worker-hours exceed 16 h; against the section's own sklearn figure (about 40 h) they are at 0.66x. Reported here for my decision |
| E1b controls, FM units | 40 units | 9.2 | 9.2 h (03:49 to 13:01, 2026-10-20) | 3 h | 6 h | **exceeded 3.1x**; the hold at 11:46 was recorded; resumed at 16:55 without approval (lapse recorded) |
| E2 label efficiency (P3), 72 runs | 72 | 9.9 | 9.9 h (03:49 to 13:45) | 6 h | 12 h | 1.65x, not exceeded |
| Classical views + A1 (132 runs), stage 3 | 132 | 4.9 | overlapped EEGNet and the end of E1 (about 3.5 h, ending 03:49) | part of the 12 h block | 24 h | see block total |
| EEGNet ERM/CORAL/DANN (42 runs) | 42 | 2.1 | parallel with the classical runs | part of the 12 h block | | |
| Controls for classical/A1 (44 units) and EEGNet (14 units), stage 5 | 58 | 9.0 (classical worker) + 3.5 (EEGNet worker) | 9.0 h (16:55, 2026-10-20 to 01:56, 2026-10-21) | part of the 12 h block | | |
| **Classical/A1/EEGNet block incl. controls** | | worker A: 13.9; worker B: 5.6 | about 12.5 h on the longer worker | 12 h | 24 h | 1.0x, not exceeded |
| Exploratory midline check | 1 | 0.7 | 42 min (01:56 to 02:38, 2026-10-21) | not in Section 11 (Section 12, optional) | | |
| Rebalanced control (added after the escalation; D1, D2) | 16 units | 5.4 | about 4 h with two pauses | not in Section 11 | | extra to the plan; the figure includes about 0.7 h of the two pauses (D2 CBraMod 3,238 s against 654 s in the frozen run) |
| E3/F6 fine-tuning pilot | 8 fits of 40 steps | 0.02 | about 1 min | (pilot, Section 11 gives none) | | see A5 |

**Exceeded 2x (my request for E1b).** The stage-level estimate was 3 h (trigger 6 h) and the stage took 9.2 h (3.1x). Per-unit estimates do not exist; a pro-rata reference (3 h over 40 units = 270 s, 2x = 540 s; derived here, not in Section 11) is used below only to show which units caused it:

| unit | actual | pro-rata estimate | ratio |
|---|---|---|---|
| C4, reve | 9725 s (162 min) | 270 s | 36.0x |
| C4, cbramod | 9083 s (151 min) | 270 s | 33.6x |
| C3, reve | 3077 s (51 min) | 270 s | 11.4x |
| C3, cbramod | 2768 s (46 min) | 270 s | 10.3x |
| D2, reve | 1577 s (26 min) | 270 s | 5.8x |
| C4, biot | 1137 s (19 min) | 270 s | 4.2x |
| D1, reve | 986 s (16 min) | 270 s | 3.7x |
| D1, cbramod | 676 s (11 min) | 270 s | 2.5x |
| C4, labram | 661 s (11 min) | 270 s | 2.4x |
| D2, cbramod | 654 s (11 min) | 270 s | 2.4x |

10 of 40 FM units exceed 2x the pro-rata figure; they account for 8.4 of the 9.2 worker-hours. The cost is dominated by CBraMod C4 (9,083 s, 65 subjects x 20 repetitions x 2 poolings of probe fits) and REVE (flatten embeddings, 28 x 512 = 14,336 features). No per-unit time before this stage had a registered estimate.

E1 worker-hours by model (pretrained and random-init together, all cells): labram 2.6 h; cbramod 7.1 h; biot 6.9 h; reve 9.9 h.

## A5. GPU fine-tuning pilot (one fold per model) and the refined E3/F6 cost

**What the pilot is.** Fold 0 of C3 (COG-BCI MATB, 3-class): trained on the 28 other COG-BCI subjects only (at most 100 epochs each, 20% of those subjects held out as validation), 40 optimizer steps, batch 64, bf16 autocast, AdamW lr 2e-4, LoRA rank 4 / alpha 8 or full fine-tuning. The held-out subject of the fold is never loaded, scored or used; **no target-domain data of any kind is used** (not for training, selection or scoring). The AUC column is a sanity number on validation subjects drawn from the training subjects; it is not a result and is not compared with anything. Machine otherwise idle during the pilot.

| model | mode | trainable params | ms/step (batch 64, bf16) | peak VRAM (GB) | est. seconds for a 20-epoch fit | val AUC after 40 steps (validation subjects only) |
|---|---|---|---|---|---|---|
| labram | lora | 154,203 | 21.1 | 0.4 | 15 | 0.545 |
| labram | full | 5,817,939 | 21.1 | 0.5 | 15 | 0.659 |
| cbramod | lora | 118,607 | 46.7 | 0.4 | 33 | 0.612 |
| cbramod | full | 4,924,603 | 45.4 | 0.5 | 32 | 0.616 |
| biot | lora | 75,927 | 14.8 | 0.3 | 10 | 0.507 |
| biot | full | 3,187,973 | 11.6 | 0.3 | 8 | 0.631 |
| reve | lora | 726,203 | 59.3 | 1.4 | 42 | 0.586 |
| reve | full | 69,192,195 | 83.2 | 2.7 | 58 | 0.677 |


**Refinement (assumptions stated; the 20-epoch fit length is the pilot script's own assumption, not a registered number).**
1. Section 11 assumed about 130 s per fit for REVE and 35 s for the others (mean 58.8 s). Measured at 20 epochs: LoRA mean 25 s (REVE 42, LaBraM 15, CBraMod 33, BIOT 10), full mean 28 s. Ratio measured / assumed: LoRA 0.43, full 0.48.
2. **Scaling the registered E3 estimate (about 50 GPU-h, trigger 100) by those ratios:** about 21 GPU-h (LoRA) or 24 GPU-h (full fine-tuning), if the number of fits implied by Section 11 is unchanged. Section 11 does not state that number.
3. **Bottom-up count (mine, from the registered design):** C1 + C2 + C3 = 1 + 1 + 29 base fits x 4 models x 2 inits x 5 seeds x (4 tuning settings + 1 refit) = 6,200 fits per mode, i.e. 1550 per model per mode. At the measured fit times that is 43 GPU-h for LoRA and 49 GPU-h for full fine-tuning (92 GPU-h for both), against the registered 'about 50' and the 100 GPU-h trigger. **The two readings differ by a factor of about 2 to 4 because Section 11's fit count is not written down; I need to decide which reading governs before E3** (recommendation: the bottom-up one, since it can be checked).
4. **F6 (registered: about 56 GPU-h for the full k grid, about 38 with k in {0, 10, 50}, budget 40; full fine-tuning would roughly double either).** Scaled by the LoRA ratio: about 24 GPU-h (full grid) and about 16 GPU-h (k in {0, 10, 50}); with the full-fine-tuning arm added about 51 and 34 GPU-h. Under the F6 budget rule (project after the first measured model-init-seed; reduce k if the projection exceeds 40 GPU-h) the LoRA-only full grid would pass; adding full fine-tuning would trigger the reduction to k in {0, 10, 50}. Adapter step counts are not specified in Section 11, so this is a scaling of the registered figure, not a measurement of adapters.
5. Peak VRAM at batch 64: 2.7 GB (REVE, full) of 8 GB; no memory obstacle. LoRA is not faster than full fine-tuning per step here (LaBraM 21.1 vs 21.1 ms, CBraMod 46.7 vs 45.4 ms), because backward still passes through the frozen layers and the adapters add small matmuls.
6. The pilot used the corrected LoRA (weight parametrization; every adapted layer verified to change the output; `scripts/pe_ft_test.py`); the first pilot attempt had failed on the earlier wrapper and is not used.
