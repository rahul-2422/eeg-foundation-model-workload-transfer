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
| Reference | No software reference applied in the raw `.set` file (`custom_ref_applied=False`); this project applies average reference during its own preprocessing (Gate2P, faithful arm). Hardware acquisition reference electrode is **Fpz** (Hinss et al. 2023, recording methods; VERIFIED (lit), per `PROGRESS.md`, Blocker B11) | VERIFIED (data) for the software-level flag; UNVERIFIED for the physical electrode |
| Tasks used by this project | n-back (0/1/2-back), MATB (easy/medium/difficult), resting state (eyes-open, eyes-closed) | VERIFIED (data) |
| Other tasks present in COG-BCI, not currently used | PVT, Flanker | VERIFIED (doc), execution plan v2 (`PLAN.md`) Section 6 |
| Label definition | Task condition = file identity (see next row) | VERIFIED (data) |
| **Is each class a separate recording?** | **YES.** Each task condition is its own `.set` file (e.g. `MATBeasy.set`, `MATBmed.set`, `MATBdiff.set`, `zeroBACK.set`, `RS_Beg_EO.set`, ...) within each subject/session. This is the exact structural property behind Phase A's recording-identity confound finding (A2b/A2c, `PHASE_A_SUMMARY.md`) — within-session classification can key on recording identity, not class-conditional signal, precisely because class and recording coincide 1:1. Any cross-dataset pooling step must keep this in mind (`PROTOCOL.md` Section 10, alignment units must contain all classes). | VERIFIED (data) |
| Duration per class (one representative subject/session, `sub-10`/`ses-S1`) | n-back: 0-back 344.9s, 1-back 343.4s, 2-back 370.9s. MATB: easy 299.1s, medium 299.2s, difficult 299.3s. Rest: eyes-open 60.0s, eyes-closed 60.0s | VERIFIED (data) |
| Units | EEGLAB `.set` standard (µV at the file level); `mne.io.read_raw_eeglab` converts to volts internally on load, consistent with every preprocessing script already used in this project | VERIFIED (data + existing code) |
| Class balance (harmonized binary "extreme" label) | **8.44% vs. 91.56% (~1:11)** - corrected 2026-10-14; the previously-stated ~26%/74% was Mubaroq et al.'s own figure for *his* COG-BCI workload contrast, not this project's frozen construct (low = rest eyes-open only, high = MATB-difficult + 2-back pooled), and the two don't match | VERIFIED (data) - computed directly from `GATE2P_DIR`'s preprocessed epoch counts, all 29 subjects with complete 3-session data: 2551 rest-eyes-open epochs vs. 27659 MATB-difficult+2-back epochs. See `PROTOCOL.md` Section 7's 2026-10-14 correction |
| Directory-layout note (new finding, minor, not a correctness issue) | Raw directory nesting under `data/cogbci/raw/` is **not uniform**: 27 of 29 subjects have a doubled path segment (`sub-24/sub-24/ses-*/...`), 2 do not (`sub-01/ses-*/...` directly). Harmless — every preprocessing script in this project discovers files via recursive glob-by-stem (`get_task_filepaths`), not a fixed path depth — but worth flagging for any new path-dependent code. | VERIFIED (data) |

## STEW

**Status: downloaded (by me, from IEEE DataPort) and audited from the files 2026-10-15** at `data/stew/raw/STEW Dataset/`.
Tags: **VERIFIED (data)** = read from the files; **VERIFIED (lit)** = Lim et al. 2018, TNSRE 26(11) 2106-2114
(DOI 10.1109/TNSRE.2018.2872924), read in full by me 2026-10-15 (`PROGRESS.md`, Blocker B11); **UNVERIFIED** = in neither.

| Field | Value | Source |
|---|---|---|
| Access | IEEE DataPort, DOI 10.21227/44r8-ya50; open access but needs an IEEE login (manual download) | VERIFIED (lit) |
| Subjects | 48 (all male; 50 recruited, 2 incomplete) - 48 `subNN_lo.txt` + 48 `subNN_hi.txt` found. Mubaroq et al.'s "45" and MSDG-FT's "45" are not supported | VERIFIED (data + lit) |
| Sessions per subject | **1** (single-session SIMKAP experiment). P3 calibration on STEW is therefore "leaky by design" (`PROTOCOL.md` Sec. 4) | VERIFIED (lit) |
| **Is each class a separate recording?** | **Yes.** `_lo` (rest) and `_hi` (SIMKAP) are separate files, 96 = 48 x 2. Rest always recorded first, same sitting | VERIFIED (data + lit) |
| Channels | 14, Emotiv EPOC: AF3, F7, F3, FC5, T7, P7, O1, O2, P8, T8, FC6, F4, F8, AF4. **Files are headerless 14-column text; the order is not stored in them** and is taken from the paper/DataPort | files VERIFIED (data) 14 columns every file; names VERIFIED (lit) |
| Sampling rate | 128 Hz (paper). Not stored in the files; consistent with 19200 samples = 150 s = the paper's 2.5 min | VERIFIED (lit); consistent with data |
| Duration per class | 2.5 min (19200 samples) in every one of the 96 files (first and last 15 s trimmed by the authors) | VERIFIED (data + lit) |
| Label definition | low = rest, **eyes open**, 3 min instructed no-task; high = last 3 min of an 18-min fixed-order SIMKAP multitasking block. Eyes-open matches the frozen COG-BCI "low" (`RS_Beg_EO`) | VERIFIED (lit) |
| Released data raw or cleaned? | Raw (DC offset present: channel medians about 3900-4800 uV, i.e. Emotiv ADC offset; needs high-pass) | VERIFIED (data + lit) |
| Units | Presumably uV (Emotiv EPOC; baseline offsets about 4200 uV, SDs 80-300 uV after offset); **not stated in the files or the paper** | UNVERIFIED (consistent with uV) |
| Reference | Not stated in files or paper; Emotiv EPOC hardware reference (CMS/DRL) is a documentation fact not checked here | UNVERIFIED |
| Mains | No clear line in the 14-channel PSD; moot for the pipeline since the 0.5-45 Hz band-pass removes 49-61 Hz anyway | VERIFIED (data) |
| Saturation | 0 of 96 files have any channel with peak-to-peak above 9000 uV, unlike the example in Mubaroq et al. | VERIFIED (data) |
| Workload ratings | `ratings.txt`: 45 rows (subject, rest rating, test rating), 1-9 scale; missing for S05, S24, S42. Mean 1.80 (rest) vs 6.58 (SIMKAP) | VERIFIED (data) |
| Usable under Mubaroq's <30% retention rule (our implementation) | 79 of 96 recordings survive; 34 subjects keep both classes (paper: 86 of 96). See `STEW_ANCHOR_prereg.md` | VERIFIED (data) |
| **Time-on-task confound (cannot be tested within STEW)** | Rest always comes first. The high class is the final 3 minutes of an 18-minute task run in a fixed sequence for every subject. All 48 subjects are male. The label is therefore confounded with time on task (and recording identity), and no STEW-only analysis can separate them. The COG-BCI time-on-session control (`reports/phaseC/TIME_ON_SESSION_CONTROL_prereg.md`) is the available substitute | VERIFIED (lit: Lim et al. 2018) |
| Known confounds | Class = recording; rest always first; "high" is the end of an 18-min task with fixed order, so rest-vs-SIMKAP is confounded with recording identity and about 20 min of time on task. All male (COG-BCI: 11 F / 18 M) - population shift on top of device shift. Consumer-grade channels | VERIFIED (lit) |

## Neuro2021 (DROPPED from the study 2026-10-15: duplicate of COG-BCI)

**Status: downloaded (Zenodo 10.5281/zenodo.5055046, open access, all 15 archives integrity-tested) and audited from the
files.** Tags: VERIFIED (data) / VERIFIED (lit) (`PROGRESS.md`, Blocker B11, Roy et al. 2022).

| Field | Value | Source |
|---|---|---|
| Participants | 15 (`P01`-`P15`) | VERIFIED (data) |
| Sessions per subject | **3** (`S1`-`S3`, one week apart). S1 and S2 labeled; S3 has only `RS`, `RSraw` and an unlabeled `testset` (447 epochs = three MATB levels pooled) | VERIFIED (data) |
| **Is each class a separate recording?** | **Yes.** One epoched `.set` per MATB level per session (`MATBeasy`, `MATBmed`, `MATBdiff`), plus `RS` (cleaned rest) and `RSraw` (raw rest) | VERIFIED (data) |
| Channels | 61 EEG in the epoched files (62 in `RSraw`, includes the cardiac channel); 10-20 names, 61 of them shared with COG-BCI | VERIFIED (data) |
| Sampling rate | Epoched files 250 Hz; `RSraw` 500 Hz | VERIFIED (data) |
| Labels | MATB-II easy / medium / difficult (5-min blocks, pseudo-random order); rest is 60 s eyes-open | VERIFIED (data + lit) |
| Epochs | 149 two-second epochs per MATB level per session, 30 for `RS`, 60 s for `RSraw` | VERIFIED (data) |
| Already applied to MATB files | Right-mastoid reference, 1 Hz high-pass, noisy-channel interpolation, SOBI + ICLabel rejection, 40 Hz low-pass, average reference, downsample to 250 Hz | VERIFIED (lit: documentation PDF) |
| **Independence from COG-BCI** | **Not independent.** Pre-registered cross-correlation match against all COG-BCI MATB files: each completed Neuro2021 MATB recording matches the same-numbered COG-BCI participant and session (scores 0.84-0.93, second-best about 0.05, null max 0.145, threshold 0.245). `RSraw` rest files do not exceed the threshold (best 0.11-0.18) | VERIFIED (data), `NEURO2021_DUPLICATE_CHECK.md`, `PROGRESS.md` |
| Action | Dropped from every analysis (B12 decision rule); `PROTOCOL.md` Sec. 16, `PLAN.md` amendment | |

---

## ds003838 (candidate third dataset; suitability check only, no classification)

**Status: metadata and all 780 BIDS sidecar files for the 65 EEG subjects downloaded from OpenNeuro (S3 mirror), plus two full
recordings (`sub-032` rest and memory) to verify headers from the data.** The ~107 GB of raw `.set` recordings for the other 64
subjects were **not** downloaded: the card and suitability check do not need them (can be fetched later from the same location).
Version: the mirror serves the current snapshot (v1.0.6). `CHANGES` shows v1.0.3 to v1.0.6 only added references (v1.0.1 added one
behavioral file, v1.0.2 is the "-" release), so the EEG data are unchanged from v1.0.2; flagging this because v1.0.2 was requested.
Source: Pavlov et al. 2022, Sci Data 9:325 (DOI 10.1038/s41597-022-01414-2); license CC0.

| Field | Value | Source |
|---|---|---|
| Participants | 86 in `participants.tsv`; **65 have EEG** (`EEG_excluded` = no; 21 excluded, sub-013 to sub-031, sub-037, sub-066 have no EEG). Matches the "65 of 86" figure | VERIFIED (data) |
| Sessions per subject | 1 (no `ses-*` directories) | VERIFIED (data) |
| **Is each class a separate recording?** | **Memory vs control (listen) trials: NO, they share one continuous recording** (`task-memory`, about 7400 s per subject; both trial types occur in it). Rest is a separate recording (`task-rest`, about 227 s) and is **eyes-closed** (README: eyes-closed rest; an "eyes opened" marker sits at its end). Rest is not used | VERIFIED (data) |
| Trial structure | Sequences of 5, 9 or 13 digits, auditory, 2 s onset asynchrony, 1 s digit events; "memory" (memorize and recall in order) vs "control" (just listen), same stimuli. Per subject: memory 36 sequences of each length (min 32), control 18 (16-19). Sequence order is **blocked**: short control blocks of 3 sequences alternate with memory blocks of about 12, over the 2 h session (checked for 2 subjects). Memory events carry per-digit recall labels (correct/forgotten): for 13-digit memory trials about 73% of digits were forgotten (population totals) | VERIFIED (data) |
| Channels | 63 EEG (Brain Products actiCHamp, 10-20/10-10 names, includes Cz, **FCz absent because it is the reference**). **All 14 of our channels (AF3, F7, F3, FC5, T7, P7, O1, O2, P8, T8, FC6, F4, F8, AF4) are present for all 65 subjects** (every `channels.tsv`) and in the opened files | VERIFIED (data) |
| Sampling rate | 1000 Hz | VERIFIED (data) |
| Reference / ground | FCz / Fpz; mains 50 Hz | VERIFIED (data, `eeg.json`) |
| Units, format | microV; BIDS, EEGLAB `.set` (MATLAB v7.3 HDF5: MNE needs `pymatreader`, not installed; `h5py` reads it) | VERIFIED (data) |
| Eyes during the digit task | Not stated in the sidecars; pupillometry was recorded, which implies eyes open | UNVERIFIED (inferred) |
| Also available | ECG, PPG, pupil and behavior (not downloaded), NASA-TLX ratings in `participants.tsv` | VERIFIED (data) |

Suitability for the study (no result inspected): usable subjects, channels, sampling rate and reference are as the paper reports;
the 14-channel harmonization works without interpolation; both candidate classes share one recording, which removes the
recording-identity confound that COG-BCI and STEW have; the labeled contrast differs in kind from the frozen rest-vs-task
construct (see `reports/phaseC/DS003838_LABEL_PROPOSAL.md`).

---

## Summary

COG-BCI and STEW cards are built from the files (COG-BCI fully; STEW with reference and units left UNVERIFIED because neither
file nor paper states them). Neuro2021 is audited and dropped as a COG-BCI duplicate. `PROGRESS.md`, Blocker B11 and B12 are resolved
by this audit.
