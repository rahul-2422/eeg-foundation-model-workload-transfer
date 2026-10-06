# PROGRESS.md, Blocker B7, Resulting action (revised, 2026-10-06 addendum): preprocessing
# sensitivity, focused on n-back specifically (diagnostic 1+2 ruled out SCDA's math and pointed at
# an n-back-specific signal ceiling, not a pipeline-wide bug). Compares the current FASTER
# pipeline (read_filter + faster_artifact_correction - bad-channel interpolation, bad-epoch
# dropping, ICA component rejection) against a minimal pipeline (read_filter + fixed 2s epoching
# only, no artifact correction at all) on n-back's within-task sanity ceiling, 5 pilot subjects
# (sub-01..sub-05, matching this project's earlier pilot convention) to keep this cheap per B7's
# own instruction ("small and cheap... on the 5 pilot subjects").
#
# Interpretation: if the minimal pipeline moves n-back's ~55% ceiling meaningfully (either
# direction), FASTER's component-rejection settings are implicated in the signal loss; if not, the
# ceiling is upstream of the artifact-correction choice entirely.
import os
import pickle as pkl
import re

import numpy as np

from cogbci_preprocessing import get_task_filepaths, read_filter
from cogbci_preprocessing_wang import epoch_extractor_fixed
from psd_features import extract_psd_features
from within_task_sanity import blocked_split_eval, run_repeats

PILOT_SUBJECTS = [f"sub-{i:02d}" for i in range(1, 6)]
NBACK_STEMS = {"zeroBACK": 0, "oneBACK": 1, "twoBACK": 2}
NBACK_PAIRS = [(0, 1), (0, 2), (1, 2)]
SUBJECT_RE = re.compile(r"sub-\d+")
RAW_ROOT = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
FASTER_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "full_wang")


def minimal_preprocess(path):
    """read_filter + fixed 2s epoching, no artifact correction at all - the comparison condition
    against the current FASTER pipeline."""
    eeg = read_filter(filepath=path)
    return epoch_extractor_fixed(eeg, duration=2.0)


def load_minimal_features():
    """{subject: {level: feats}} for the 5 pilot subjects, minimal (no-FASTER) preprocessing,
    pooling each subject's 3 sessions together - same structure load_all_features() produces."""
    raw = {}
    for stem, level in NBACK_STEMS.items():
        paths = [p for p in get_task_filepaths(RAW_ROOT, stem) if any(s in p for s in PILOT_SUBJECTS)]
        print(f"  minimal: {stem}, {len(paths)} files")
        for p in paths:
            subject = SUBJECT_RE.search(p).group()
            epochs = minimal_preprocess(p)
            feats = extract_psd_features(epochs.get_data(), sfreq=epochs.info["sfreq"])
            raw.setdefault(subject, {}).setdefault(level, []).append(feats)
    return {s: {lvl: np.vstack(sess) for lvl, sess in levels.items()} for s, levels in raw.items()}


def load_faster_features_pilot_subset():
    """{subject: {level: feats}} for the same 5 pilot subjects, from the ALREADY-COMPUTED FASTER
    pipeline output (full_wang/nback_{0,1,2}/*.pkl) - no need to recompute."""
    raw = {}
    for level in (0, 1, 2):
        label_dir = os.path.join(FASTER_DIR, f"nback_{level}")
        for fname in os.listdir(label_dir):
            with open(os.path.join(label_dir, fname), "rb") as f:
                path, epochs = pkl.load(f)
            subject = SUBJECT_RE.search(path).group()
            if subject not in PILOT_SUBJECTS:
                continue
            feats = extract_psd_features(epochs.get_data(), sfreq=epochs.info["sfreq"])
            raw.setdefault(subject, {}).setdefault(level, []).append(feats)
    return {s: {lvl: np.vstack(sess) for lvl, sess in levels.items()} for s, levels in raw.items()}


def _pair_view(per_subject_levels, lo, hi):
    return {s: (lv[lo], lv[hi]) for s, lv in per_subject_levels.items() if lo in lv and hi in lv}


if __name__ == "__main__":
    print("Preprocessing 5 pilot subjects with the MINIMAL (no-FASTER) pipeline...")
    minimal_data = load_minimal_features()
    print(f"Minimal: {len(minimal_data)} subjects.")

    print("Loading the same 5 subjects' FASTER-pipeline features (already preprocessed)...")
    faster_data = load_faster_features_pilot_subset()
    print(f"FASTER: {len(faster_data)} subjects.")

    results = []
    for lo, hi in NBACK_PAIRS:
        pair_label = f"{lo}v{hi}"
        minimal_acc = run_repeats(_pair_view(minimal_data, lo, hi), blocked_split_eval)
        faster_acc = run_repeats(_pair_view(faster_data, lo, hi), blocked_split_eval)
        row = {
            "pair": pair_label,
            "minimal_mean": minimal_acc.mean(), "minimal_std": minimal_acc.std(),
            "faster_mean": faster_acc.mean(), "faster_std": faster_acc.std(),
            "diff": minimal_acc.mean() - faster_acc.mean(),
        }
        results.append(row)
        print(row)

    print("\n--- Summary (5 pilot subjects, blocked split) ---")
    for row in results:
        print(f"nback {row['pair']}: minimal={row['minimal_mean']:.3f} "
              f"faster={row['faster_mean']:.3f} diff={row['diff']:+.3f}")
