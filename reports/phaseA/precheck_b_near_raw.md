# Phase A closeout pre-check (b) — near-raw pipeline check

Question: does the file-identity fingerprint (A2c Part 2) survive with essentially no cleaning at
all - no FASTER (bad-channel/bad-epoch rejection, ICA), no Hinss-matched ICA+ICLabel? Pipeline,
exactly as specified: load -> select 10 channels -> band-pass filter -> 5s fixed-length epochs. No
Cz/ECG1 handling (none of the 10 channels is Cz), no notch filter (the narrow theta/alpha
band-pass already excludes 50 Hz line noise as out-of-band), no FASTER, no ICA. 10 subjects, both
tasks, both bands - the same A2c Part 2 pairwise file-identity control (same-session-different-
class (a), same-class-different-session (b), different-class-different-session (c)).

## Results

| Task | Band | (a) same session, diff class | (b) same class, diff session | (c) diff class, diff session |
|---|---|---:|---:|---:|
| nback | theta | 69.56% (+/-12.51) | 98.49% (+/-3.76) | 98.20% (+/-3.86) |
| nback | alpha | 75.04% (+/-12.01) | 99.31% (+/-1.76) | 99.21% (+/-1.89) |
| matb | theta | 79.93% (+/-11.08) | 99.44% (+/-1.63) | 98.14% (+/-4.21) |
| matb | alpha | 84.74% (+/-9.72) | 99.82% (+/-0.59) | 99.62% (+/-1.07) |

(n=90 subject-level-averaged pairs for (a)/(b), n=180 for (c), 10 subjects.)

## Reading

**The fingerprint survives essentially unchanged with zero cleaning applied.** (b) same-class-
different-session accuracy is 98.5-99.8% here - matching or exceeding the fully-cleaned Arm 1
(98.8-99.8%, `A2c_controls.md`) and Arm 2 (99.8-99.9%) results. Recording identity is at least as
separable with no artifact correction as it is after either cleaning pipeline. This directly
answers the concern raised when approving Option 1: "both arms agree" cannot be read as clean
confirmation of the front end, since Arm 1 and Arm 2 share upstream load/filter/epoch steps and
differ only in cleaning - but this near-raw result goes further and rules out something else too.
With *neither* cleaning pipeline applied at all - only the bare common steps (load, channel
select, band-pass, fixed-length epoch) - the fingerprint is still present at essentially the same
strength. **Whatever produces it is not introduced or amplified by FASTER or by ICA+ICLabel.** It
is present in, or extremely close to, the raw per-recording signal itself.

This does not identify the mechanism (still open - electrode contact/impedance state at each
sitting, amplifier calibration drift between sessions, or something else entirely are all still
candidates, none confirmed). It does narrow where to look: not in either cleaning pipeline's
specific choices, and consistent with (though not proof of) something inherent to each separately-
recorded session rather than an artifact this project's processing introduced.

**(a) same-session-different-class is more variable and systematically lower here than with either
cleaned pipeline** (69.6-84.7% near-raw vs. 86.2-97.9% cleaned) - consistent with cleaning
removing some genuine within-session noise that benefits class-related separability specifically,
while leaving the much stronger (b)/(c) recording-identity signal essentially untouched regardless
of cleaning. A secondary observation, not the main finding.
