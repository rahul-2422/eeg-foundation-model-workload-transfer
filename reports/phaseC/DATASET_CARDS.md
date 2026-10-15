# Phase C — Dataset cards

Per execution plan v2 (`PLAN.md`) Section 6 item 1 ("write dataset cards from the data, not from memory"),
plus the two fields I added 2026-10-14: **is each class a separate recording?** and
**sessions per subject.** Every field below is marked by its source: **VERIFIED (data)** means
read directly from the actual files this session; **VERIFIED (doc)** means taken from this
project's own already-vetted sources (`PLAN.md`, `PROGRESS.md`), not from
training memory; **UNVERIFIED** means neither — stated as a gap, not guessed.

---

## COG-BCI

**Status: fully VERIFIED (data)** — downloaded, raw files on disk at `data/cogbci/raw/`, checked
directly this session.

| Field | Value | Source |
|---|---|---|
| Subjects | 29 | VERIFIED (data) — 29 `sub-*` directories |
| Sessions per subject | 3 (every subject, no exceptions) | VERIFIED (data) — checked all 29 subjects directly |
| Channels | 64 raw (63 for subjects 1-9, missing `Cz` — Hinss et al.'s documented inconsistency); 62 after this project's standard `ECG1`/`Cz` drop, identical name/order across all 29 subjects | VERIFIED (data) + `reports/phaseA/channel_audit.md` |
| 14-channel Emotiv harmonization set | All 14 (`AF3, F7, F3, FC5, T7, P7, O1, O2, P8, T8, FC6, F4, F8, AF4`) confirmed present under these exact names | VERIFIED (data), `channel_audit.md` |
| Sampling rate | 500 Hz raw | VERIFIED (data) |
| Reference | No software reference applied in the raw `.set` file (`custom_ref_applied=False`); this project applies average reference during its own preprocessing (Gate2P, faithful arm). Hardware acquisition reference electrode is **UNVERIFIED** from the file alone — not checked against COG-BCI's own documentation/paper this pass | VERIFIED (data) for the software-level flag; UNVERIFIED for the physical electrode |
| Tasks used by this project | n-back (0/1/2-back), MATB (easy/medium/difficult), resting state (eyes-open, eyes-closed) | VERIFIED (data) |
| Other tasks present in COG-BCI, not currently used | PVT, Flanker | VERIFIED (doc), execution plan v2 (`PLAN.md`) Section 6 |
| Label definition | Task condition = file identity (see next row) | VERIFIED (data) |
| **Is each class a separate recording?** | **YES.** Each task condition is its own `.set` file (e.g. `MATBeasy.set`, `MATBmed.set`, `MATBdiff.set`, `zeroBACK.set`, `RS_Beg_EO.set`, ...) within each subject/session. This is the exact structural property behind Phase A's recording-identity confound finding (A2b/A2c, `PHASE_A_SUMMARY.md`) — within-session classification can key on recording identity, not class-conditional signal, precisely because class and recording coincide 1:1. Any cross-dataset pooling step must keep this in mind (`PROTOCOL.md` Section 10, alignment units must contain all classes). | VERIFIED (data) |
| Duration per class (one representative subject/session, `sub-10`/`ses-S1`) | n-back: 0-back 344.9s, 1-back 343.4s, 2-back 370.9s. MATB: easy 299.1s, medium 299.2s, difficult 299.3s. Rest: eyes-open 60.0s, eyes-closed 60.0s | VERIFIED (data) |
| Units | EEGLAB `.set` standard (µV at the file level); `mne.io.read_raw_eeglab` converts to volts internally on load, consistent with every preprocessing script already used in this project | VERIFIED (data + existing code) |
| Class balance (harmonized binary "extreme" label) | **8.44% vs. 91.56% (~1:11)** - corrected 2026-10-14; the previously-stated ~26%/74% was Mubaroq et al.'s own figure for *his* COG-BCI workload contrast, not this project's frozen construct (low = rest eyes-open only, high = MATB-difficult + 2-back pooled), and the two don't match | VERIFIED (data) - computed directly from `GATE2P_DIR`'s preprocessed epoch counts, all 29 subjects with complete 3-session data: 2551 rest-eyes-open epochs vs. 27659 MATB-difficult+2-back epochs. See `PROTOCOL.md` Section 7's 2026-10-14 correction |
| Directory-layout note (new finding, minor, not a correctness issue) | Raw directory nesting under `data/cogbci/raw/` is **not uniform**: 27 of 29 subjects have a doubled path segment (`sub-24/sub-24/ses-*/...`), 2 do not (`sub-01/ses-*/...` directly). Harmless — every preprocessing script in this project discovers files via recursive glob-by-stem (`get_task_filepaths`), not a fixed path depth — but worth flagging for any new path-dependent code. | VERIFIED (data) |

## STEW

**Status: NOT downloaded.** Per execution plan v2 (`PLAN.md`) Section 6 item 2 ("Download Neuro2021 and
STEW if not present"), which is deferred this pass — out of scope for this review cycle
(my item 5, the STEW anchor reproduction, is explicitly not started this turn, and
downloading STEW is solely in service of that). Every field below is therefore sourced from this
project's own prior reading of the literature (already logged, not from training memory), not
from the actual files — flagged accordingly. **Do not treat any field below as confirmed until
the data is downloaded and re-audited.**

| Field | Value | Source |
|---|---|---|
| Access point | `https://ieee-dataport.org/open-access/stew-simultaneous-task-eeg-workload-dataset` | VERIFIED (doc) — confirmed and recorded in `PROGRESS.md` during Phase 1 setup, per `PLAN.md`'s instruction not to guess this link |
| Subjects | 48 widely documented; Mubaroq et al.'s own Table 5 states 45 — an unresolved discrepancy, logged (`PROGRESS.md`, Blocker B1) | VERIFIED (doc), with the discrepancy itself also VERIFIED (doc) |
| Sessions per subject | **UNVERIFIED.** Nothing in this project's existing notes states a session count; the Phase C plan's own description ("96 recordings," 2 per participant) is consistent with a single session, 2 conditions, but this is inferred, not stated directly | UNVERIFIED |
| Channels | 14, Emotiv EPOC (native, not projected down from a larger montage) | VERIFIED (doc), execution plan v2 (`PLAN.md`) Section 6 |
| **Is each class a separate recording?** | **Implied YES, not independently confirmed.** 48 participants x 2 classes (rest "low," SIMKAP "high") = 96, matching the stated "96 recordings" exactly - consistent with one recording per class per participant, but not checked against the actual files | VERIFIED (doc) for the arithmetic; UNVERIFIED against real files |
| Usable recordings | 86 of 96 (10 excluded by Mubaroq et al.'s QC: under 30% epoch retention) | VERIFIED (doc) |
| Approx. epoch count | ~9500 | VERIFIED (doc) |
| Known data-quality issue | Consumer-grade channels frequently saturate (>9000 uV) | VERIFIED (doc) |
| Subjective ratings available? | UNVERIFIED — flagged as such already in `PLAN.md`, not resolved here | UNVERIFIED |
| Reference, units, duration per class | UNVERIFIED — requires the actual files | UNVERIFIED |

## Neuro2021

**Status: NOT downloaded, almost entirely UNVERIFIED.** Per execution plan v2 (`PLAN.md`) Section 6 item 3:
*"still UNVERIFIED entirely... subject count cited as 15; label definitions unknown."* Nothing new
resolved this pass — deferred for the same reason as STEW above.

| Field | Value | Source |
|---|---|---|
| Access point | Zenodo, DOI 10.5281/zenodo.5055046 | VERIFIED (doc), `PLAN.md` |
| Title | "An EEG dataset for cross-session mental workload estimation: passive BCI competition of the Neuroergonomics Conference 2021" | VERIFIED (doc), `PLAN.md` |
| Subjects | Cited as 15 in a source paper - not independently confirmed | VERIFIED (doc) for the citation; UNVERIFIED against the actual dataset |
| Sessions per subject | **UNVERIFIED** - though the dataset's own title ("cross-session") implies more than one session exists; exact count not stated anywhere in this project's notes | UNVERIFIED |
| **Is each class a separate recording?** | **UNVERIFIED** - no information found yet | UNVERIFIED |
| Channels, sampling rate, reference, task, label definition, duration per class, units | **UNVERIFIED** - entirely pending download | UNVERIFIED |

---

## Summary / gap

COG-BCI's card is complete and data-verified. STEW's and Neuro2021's cards are populated only
with what this project had already read from the literature (not fabricated from training
memory, per `PLAN.md`'s non-negotiable rule 3) - both datasets' two new fields (separate-
recording-per-class, sessions-per-subject) are either inferred-but-unconfirmed (STEW) or entirely
unknown (Neuro2021). Closing this gap requires downloading both datasets (`PLAN.md`
Section 6 item 2) - deliberately not done this pass, since that work exists only in service of
item 5 (the STEW anchor reproduction), which this review cycle explicitly excludes. Logged as
`PROGRESS.md`, Blocker B11.
