# A2b Step 1 (reports/phaseA/A2b_diagnostics.md): epoch audit for B10. Reuses existing Arm 1/Arm 2
# pickles - no preprocessing regenerated. Pure metadata inspection (epoch counts, timing, source
# file, block-boundary overlap), no modeling.
import os
import pickle as pkl
import re

import mne
import numpy as np

from cogbci_preprocessing import get_task_filepaths

SUBJECT_RE = re.compile(r"sub-\d+")
SESSION_RE = re.compile(r"ses-S\d+")

TASK_STEMS = {
    "nback_0": "zeroBACK", "nback_1": "oneBACK", "nback_2": "twoBACK",
    "matb_easy": "MATBeasy", "matb_med": "MATBmed", "matb_diff": "MATBdiff",
}
HINSS_MIN_EPOCHS = 60
EPOCH_DURATION = 5.0


def audit_arm(arm_dir, labels):
    """Per label: list of (subject, session, n_epochs, spacing_ok, n_gaps)."""
    rows = []
    for label in labels:
        label_dir = os.path.join(arm_dir, label)
        for fname in os.listdir(label_dir):
            with open(os.path.join(label_dir, fname), "rb") as f:
                contents = pkl.load(f)
            path, epochs = contents[0], contents[1]
            subject = SUBJECT_RE.search(path).group()
            session = SESSION_RE.search(path).group()
            sfreq = epochs.info["sfreq"]
            starts = epochs.events[:, 0] / sfreq  # seconds
            diffs = np.diff(starts)
            # overlap would show as diff < EPOCH_DURATION - 1 sample tolerance; gaps (dropped
            # epochs) show as diff > EPOCH_DURATION.
            overlaps = int(np.sum(diffs < EPOCH_DURATION - 1.0 / sfreq))
            gaps = int(np.sum(diffs > EPOCH_DURATION + 1.0 / sfreq))
            rows.append({
                "label": label, "subject": subject, "session": session,
                "n_epochs": len(epochs), "overlaps": overlaps, "gaps": gaps,
            })
    return rows


def annotation_span_check(root, stem, n_files_check=5):
    """Reuses B8's addendum logic (margin check), extended here to a sample of files per label
    and to MATB (B8 only checked n-back). Returns (margin_start_s, margin_end_s, file_dur_s) per
    checked file - the gap between the file's dense-annotation region and its start/end."""
    import warnings
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")
    paths = get_task_filepaths(root, stem)[:n_files_check]
    results = []
    for p in paths:
        raw = mne.io.read_raw_eeglab(p, preload=False, verbose=False)
        total_dur = raw.times[-1]
        onsets = raw.annotations.onset
        descs = raw.annotations.description
        non_boundary = onsets[descs != "boundary"]
        if len(non_boundary) == 0:
            results.append((p, None, None, total_dur))
            continue
        results.append((p, float(non_boundary.min()), float(total_dur - non_boundary.max()), total_dur))
    return results


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore")

    root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "A2b_step1_epoch_audit.md")
    report = ["# A2b Step 1 - Epoch audit\n"]

    report.append("\n## Source file per class (structural - same for both arms)\n")
    report.append("\nEach class is a **separate continuous recording file** - not a within-file "
                   "split. n-back: zeroBACK.set / oneBACK.set / twoBACK.set. MATB: MATBeasy.set / "
                   "MATBmed.set / MATBdiff.set. Any classifier result unavoidably conflates "
                   "class-of-interest with recording-of-origin.\n")

    report.append("\n## Block-boundary / dense-annotation-region margins (sample of 5 files per label)\n")
    report.append("\nMargin = time between the file's start/end and its first/last non-boundary "
                   "annotation. A large margin would mean fixed-length epoching pulls in "
                   "non-task time (instructions, rest). Small margins mean epochs span mostly the "
                   "dense annotated region (see B8's 2026-10-06 addendum for the original n-back-"
                   "only version of this check).\n")
    for label, stem in TASK_STEMS.items():
        spans = annotation_span_check(root, stem, n_files_check=5)
        report.append(f"\n**{label} ({stem})**\n")
        for p, start_margin, end_margin, dur in spans:
            fname = os.path.basename(p)
            subj = SUBJECT_RE.search(p).group()
            if start_margin is None:
                report.append(f"- {subj}/{fname}: no non-boundary annotations found (dur={dur:.1f}s)\n")
            else:
                report.append(f"- {subj}/{fname}: dur={dur:.1f}s, start margin={start_margin:.1f}s "
                               f"({100*start_margin/dur:.1f}%), end margin={end_margin:.1f}s "
                               f"({100*end_margin/dur:.1f}%)\n")

    for arm_name, arm_dir in [("Arm 1", "a2_arm1_5s"), ("Arm 2", "a2_arm2_5s")]:
        full_dir = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", arm_dir)
        rows = audit_arm(full_dir, list(TASK_STEMS.keys()))
        report.append(f"\n## {arm_name} epoch counts and spacing ({len(rows)} subject-session-label rows)\n")

        below_60 = [r for r in rows if r["n_epochs"] < HINSS_MIN_EPOCHS]
        any_overlap = [r for r in rows if r["overlaps"] > 0]
        any_gap = [r for r in rows if r["gaps"] > 0]

        report.append(f"\n- Rows with fewer than {HINSS_MIN_EPOCHS} epochs (Hinss et al.'s figure): "
                       f"{len(below_60)}/{len(rows)}\n")
        report.append(f"- Rows with any epoch-start overlap (should be zero by construction - "
                       f"`make_fixed_length_epochs(overlap=0.0)`): {len(any_overlap)}/{len(rows)}\n")
        report.append(f"- Rows with any timing gap (dropped epochs breaking the regular 5s "
                       f"spacing): {len(any_gap)}/{len(rows)}\n")

        n_epochs_by_label = {}
        for r in rows:
            n_epochs_by_label.setdefault(r["label"], []).append(r["n_epochs"])
        report.append("\n| Label | Mean epochs | Min | Max | N below 60 |\n|---|---:|---:|---:|---:|\n")
        for label, counts in n_epochs_by_label.items():
            n_below = sum(1 for c in counts if c < HINSS_MIN_EPOCHS)
            report.append(f"| {label} | {np.mean(counts):.1f} | {min(counts)} | {max(counts)} | {n_below} |\n")

        if below_60:
            report.append(f"\nSubject-sessions below {HINSS_MIN_EPOCHS}:\n")
            for r in sorted(below_60, key=lambda x: x["n_epochs"])[:20]:
                report.append(f"- {r['label']}/{r['subject']}/{r['session']}: {r['n_epochs']} epochs\n")

    with open(out_path, "w") as f:
        f.writelines(report)
    print(f"Wrote {out_path}")
