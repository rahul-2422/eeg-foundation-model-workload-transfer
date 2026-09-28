# Full 29-subject preprocessing for the Wang et al. (SCDA) reproduction thread, all 6 task-level
# files needed for the complete 3x3 n-back-pairing x MATB-pairing ablation grid (PROGRESS.md
# B2's addendum): 0/1/2-back and MATBeasy/med/diff. Supersedes pilot_preprocess.py's 5-subject,
# 4-file subset - same Wang-style 2s epoching, same reused FASTER cleaning.
import os
import pickle as pkl

from cogbci_preprocessing import get_task_filepaths
from cogbci_preprocessing_wang import eeg_preprocessor_fixed

TASK_STEMS = {
    "nback_0": "zeroBACK",
    "nback_1": "oneBACK",
    "nback_2": "twoBACK",
    "matb_easy": "MATBeasy",
    "matb_med": "MATBmed",
    "matb_diff": "MATBdiff",
}

if __name__ == "__main__":
    root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    out_dir = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "full_wang")
    os.makedirs(out_dir, exist_ok=True)

    for label, stem in TASK_STEMS.items():
        out_path = os.path.join(out_dir, f"{label}_epochs_2s.pkl")
        if os.path.exists(out_path):
            print(f"{label} ({stem}): already done, skipping")
            continue

        paths = get_task_filepaths(root, stem)
        print(f"{label} ({stem}): {len(paths)} files (expect 87 = 29 subjects x 3 sessions)")

        results = []
        for i, p in enumerate(paths):
            epochs = eeg_preprocessor_fixed(p)
            results.append((p, epochs))
            print(f"  [{i+1}/{len(paths)}] done: {p}")

        with open(out_path, "wb") as f:
            pkl.dump(results, f)
