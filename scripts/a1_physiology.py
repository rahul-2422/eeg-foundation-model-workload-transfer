# Phase A1 (PLAN.md): physiology sanity check - test whether labels/segments carry the
# textbook EEG workload signature at all, independent of any classifier.
#
# This module covers the n-back/MATB load contrasts (theta up, alpha down with load) on
# already-preprocessed data. The eyes-closed/eyes-open resting-state positive control lives in
# a1_resting_state_control.py (needs newly-preprocessed resting-state data, run separately).
import os
import pickle as pkl
import re

import numpy as np
from scipy.signal import welch
from scipy.stats import wilcoxon
from statsmodels.stats.multitest import multipletests

SUBJECT_RE = re.compile(r"sub-\d+")
FASTER_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "full_wang")

# MNE stores EEG in volts -> power values land at ~1e-10 to 1e-16, which is below
# np.allclose's default atol (1e-8) used in paired_contrast's all-zero-column guard, and is the
# same units issue already fixed once in psd_features.py. Converting to microvolts before Welch
# keeps this script's scale consistent with the rest of the project.
VOLTS_TO_MICROVOLTS = 1e6

# Plan-specified bands (narrower than psd_features.py's 5-band Wang recipe - A1 asks specifically
# for theta 4-8 Hz and alpha 8-12 Hz, not Wang's 4-7/8-13).
BANDS = {"theta": (4, 8), "alpha": (8, 12)}

# Channels the plan names explicitly for the expected-direction check.
FRONTAL_MIDLINE = ["Fz", "FCz", "Cz"]  # Cz dropped from this project's montage - see channel_audit.md
PARIETO_OCCIPITAL = ["O1", "O2", "Pz", "P3", "P4"]


def band_power_per_channel(epochs_data, sfreq, band, ch_names):
    """epochs_data: (n_epochs, n_channels, n_times). Returns (n_channels,) - average power in
    `band`, averaged over epochs (Welch PSD per epoch, matching the project's established
    PSD-extraction approach, but keeping per-channel resolution instead of flattening to Wang's
    5-band feature vector)."""
    nperseg = int(round(1.0 * sfreq))
    freqs, psd = welch(epochs_data * VOLTS_TO_MICROVOLTS, fs=sfreq, window="hann", nperseg=nperseg,
                        noverlap=nperseg // 2, axis=-1)
    band_mask = (freqs >= band[0]) & (freqs <= band[1])
    per_epoch_per_channel = psd[:, :, band_mask].mean(axis=-1)  # (n_epochs, n_channels)
    return per_epoch_per_channel.mean(axis=0)  # (n_channels,)


def load_subject_band_power(label, band):
    """{subject: (n_channels,) band-power vector, pooled over sessions} for one condition
    (e.g. 'nback_0') and one band."""
    label_dir = os.path.join(FASTER_DIR, label)
    raw = {}
    ch_names = None
    for fname in os.listdir(label_dir):
        with open(os.path.join(label_dir, fname), "rb") as f:
            path, epochs = pkl.load(f)
        subject = SUBJECT_RE.search(path).group()
        ch_names = epochs.ch_names
        power = band_power_per_channel(epochs.get_data(), epochs.info["sfreq"], band, ch_names)
        raw.setdefault(subject, []).append(power)
    return {s: np.mean(v, axis=0) for s, v in raw.items()}, ch_names


def paired_contrast(high_by_subject, low_by_subject, ch_names):
    """Wilcoxon signed-rank per channel (high - low), BH-FDR across channels. Returns a list of
    dicts: channel, mean_diff, p_raw, p_fdr, significant."""
    subjects = sorted(set(high_by_subject) & set(low_by_subject))
    diffs = np.array([high_by_subject[s] - low_by_subject[s] for s in subjects])  # (n_subj, n_ch)

    results = []
    p_raws = []
    for ci, ch in enumerate(ch_names):
        col = diffs[:, ci]
        if np.all(col == 0):  # exact-zero guard only (wilcoxon errors on an all-zero column) -
            p_raws.append(1.0)  # np.allclose's default atol=1e-8 previously swallowed every real
            continue             # effect here, since diffs are µV^2-scale but still well under 1e-8
        try:
            _, p = wilcoxon(col)
        except ValueError:
            p = 1.0
        p_raws.append(p)

    rejected, p_fdr, _, _ = multipletests(p_raws, alpha=0.05, method="fdr_bh")
    for ci, ch in enumerate(ch_names):
        results.append({
            "channel": ch, "mean_diff": float(diffs[:, ci].mean()),
            "p_raw": float(p_raws[ci]), "p_fdr": float(p_fdr[ci]), "significant": bool(rejected[ci]),
        })
    return results, len(subjects)


def summarize_region(results, region_channels, expected_sign):
    """expected_sign: +1 (expect increase with load) or -1 (expect decrease). Returns the
    fraction of region channels showing a significant, correctly-signed effect."""
    region_results = [r for r in results if r["channel"] in region_channels]
    if not region_results:
        return {"n_channels_found": 0, "n_significant_correct_direction": 0, "detail": []}
    n_sig_correct = sum(
        1 for r in region_results
        if r["significant"] and np.sign(r["mean_diff"]) == expected_sign
    )
    return {
        "n_channels_found": len(region_results),
        "n_significant_correct_direction": n_sig_correct,
        "detail": region_results,
    }


if __name__ == "__main__":
    contrasts = [
        ("nback_2", "nback_0", "n-back: 2-back minus 0-back"),
        ("matb_diff", "matb_easy", "MATB: difficult minus easy"),
    ]

    report_lines = ["# A1 — n-back/MATB load contrasts (theta up, alpha down with load)\n"]
    for band_name, band in BANDS.items():
        report_lines.append(f"\n## Band: {band_name} ({band[0]}-{band[1]} Hz)\n")
        for high_label, low_label, desc in contrasts:
            print(f"Computing {desc}, band={band_name}...")
            high_power, ch_names = load_subject_band_power(high_label, band)
            low_power, _ = load_subject_band_power(low_label, band)
            results, n_subj = paired_contrast(high_power, low_power, ch_names)

            expected_sign = 1 if band_name == "theta" else -1
            region = FRONTAL_MIDLINE if band_name == "theta" else PARIETO_OCCIPITAL
            region_summary = summarize_region(results, region, expected_sign)

            report_lines.append(f"\n### {desc} (n={n_subj} subjects)\n")
            report_lines.append(
                f"Expected direction: {'increase' if expected_sign > 0 else 'decrease'} with load, "
                f"at {', '.join(region)}.\n"
            )
            report_lines.append(
                f"Region result: {region_summary['n_significant_correct_direction']}/"
                f"{region_summary['n_channels_found']} region channels show a significant "
                f"(FDR q<0.05) effect in the expected direction.\n"
            )
            for r in sorted(results, key=lambda x: x["p_fdr"])[:10]:
                flag = "***" if r["significant"] else ""
                report_lines.append(
                    f"- {r['channel']}: diff={r['mean_diff']:+.4g}, p_fdr={r['p_fdr']:.4f} {flag}\n"
                )
            n_sig_total = sum(1 for r in results if r["significant"])
            n_sig_correct_total = sum(
                1 for r in results if r["significant"] and np.sign(r["mean_diff"]) == expected_sign
            )
            report_lines.append(
                f"\nAcross all {len(results)} channels: {n_sig_total} significant (FDR q<0.05), "
                f"{n_sig_correct_total} of those in the expected direction.\n"
            )

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "A1_nback_matb_contrasts.md")
    with open(out_path, "w") as f:
        f.writelines(report_lines)
    print(f"\nWrote {out_path}")
