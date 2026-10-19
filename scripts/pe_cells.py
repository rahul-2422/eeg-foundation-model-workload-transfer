# Phase E cell definitions (PHASE_E_prereg.md Section 1) and shared fold machinery. Tasks: T1 COG-BCI MATB 3-class, T2 STEW, T3 COG-BCI extreme, T4 ds003838.
import numpy as np
import epoch_store
import pe_common as PC

P1 = {"C3": "T1", "C4": "T4", "D1": "T3", "D2": "T2"}                       # within-dataset LOSO, A0
P2 = {"C1": ("T3", "T2"), "C2": ("T2", "T3"),                               # primary cross-dataset (harmonized extreme label)
      "S1": ("T4", "T3"), "S2": ("T3", "T4"), "S3": ("T4", "T2"), "S4": ("T2", "T4")}  # secondary, construct-mismatched
ALL_CELLS = list(P1) + list(P2)
PRIMARY_POOL = {"labram": "mean", "cbramod": "flat", "biot": "mean", "reve": "flat"}   # Section 4 rule (documented-default head)
CGRID = [0.01, 0.1, 1.0, 10.0]
_cache = {}


def task(t):
    if t not in _cache:
        _cache[t] = epoch_store.open_task(t)
    return _cache[t]


def val_split(subjects, seed_key, frac=0.2):
    """Subject-disjoint validation split of the given training subjects (20%, fixed seed)."""
    rng = np.random.default_rng(seed_key)
    subs = np.array(sorted(subjects)); nval = max(1, int(round(frac * len(subs))))
    return set(rng.choice(subs, nval, replace=False).tolist())
