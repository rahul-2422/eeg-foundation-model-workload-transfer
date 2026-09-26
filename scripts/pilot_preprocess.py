# 5-subject pilot for the Wang et al. (SCDA) reproduction thread: validates the preprocessing ->
# feature-extraction -> SCDA pipeline mechanics before committing to the ~10-hour full-29-subject
# batch. Task-pairing choice here (0-back vs 2-back, MATBeasy vs MATBdiff) is a placeholder for
# pipeline validation only - see PROGRESS.md, Blocker B2's addendum for why these specific pairings
# aren't yet confirmed as Wang et al.'s actual choice; the full run ablates all 3x3 pairings.
import os
import pickle as pkl

from cogbci_preprocessing import get_task_filepaths
from cogbci_preprocessing_wang import eeg_preprocessor_fixed

PILOT_SUBJECTS = [f"sub-{i:02d}" for i in range(1, 6)]
TASK_STEMS = {
    "nback_low": "zeroBACK",
    "nback_high": "twoBACK",
    "matb_low": "MATBeasy",
    "matb_high": "MATBdiff",
}


if __name__ == "__main__":
    root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    out_dir = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "pilot_5subj")
    os.makedirs(out_dir, exist_ok=True)

    for label, stem in TASK_STEMS.items():
        all_paths = get_task_filepaths(root, stem)
        pilot_paths = [p for p in all_paths if any(s in p for s in PILOT_SUBJECTS)]
        print(f"{label} ({stem}): {len(pilot_paths)} files (expect 15 = 5 subjects x 3 sessions)")

        epochs = [eeg_preprocessor_fixed(p) for p in pilot_paths]
        with open(os.path.join(out_dir, f"{label}_epochs_2s.pkl"), "wb") as f:
            pkl.dump(list(zip(pilot_paths, epochs)), f)
