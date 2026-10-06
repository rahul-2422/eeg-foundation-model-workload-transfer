# Phase A1 (PLAN.md): eyes-closed vs. eyes-open alpha positive control - a large,
# well-known effect (Berger effect: posterior alpha rises when eyes close) that needs no workload
# label at all. If this doesn't show up, the pipeline itself (units, channel names, filtering,
# event mapping) is broken, independent of anything about n-back/MATB (see B8 in
# PROGRESS.md, which is about the workload contrasts specifically and does not need this
# control to have been run first).
import os
import pickle as pkl
import re

import numpy as np

from a1_physiology import BANDS, PARIETO_OCCIPITAL, band_power_per_channel, paired_contrast, summarize_region

SUBJECT_RE = re.compile(r"sub-\d+")
RS_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "resting_state")


def load_subject_band_power(label, band):
    label_dir = os.path.join(RS_DIR, label)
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


if __name__ == "__main__":
    band = BANDS["alpha"]
    print("Computing eyes-closed minus eyes-open alpha power...")
    ec_power, ch_names = load_subject_band_power("rs_beg_ec", band)
    eo_power, _ = load_subject_band_power("rs_beg_eo", band)
    results, n_subj = paired_contrast(ec_power, eo_power, ch_names)

    region_summary = summarize_region(results, PARIETO_OCCIPITAL, expected_sign=1)

    report_lines = ["# A1 - Eyes-closed minus eyes-open alpha positive control\n"]
    report_lines.append(f"\nExpected direction: increase (eyes-closed > eyes-open) at "
                         f"{', '.join(PARIETO_OCCIPITAL)}.\n")
    report_lines.append(f"\nRegion result (n={n_subj} subjects): "
                         f"{region_summary['n_significant_correct_direction']}/"
                         f"{region_summary['n_channels_found']} region channels show a significant "
                         f"(FDR q<0.05) effect in the expected direction.\n")
    for r in sorted(results, key=lambda x: x["p_fdr"])[:15]:
        flag = "***" if r["significant"] else ""
        report_lines.append(f"- {r['channel']}: diff={r['mean_diff']:+.4g}, p_fdr={r['p_fdr']:.4f} {flag}\n")
    n_sig_total = sum(1 for r in results if r["significant"])
    n_sig_correct_total = sum(1 for r in results if r["significant"] and r["mean_diff"] > 0)
    report_lines.append(f"\nAcross all {len(results)} channels: {n_sig_total} significant (FDR q<0.05), "
                         f"{n_sig_correct_total} of those in the expected direction.\n")

    passed = region_summary["n_significant_correct_direction"] >= 1
    report_lines.append(f"\n**Positive control: {'PASS' if passed else 'FAIL'}** "
                         f"({'at least one' if passed else 'zero'} parieto-occipital channel(s) "
                         f"significant and correctly signed).\n")

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "A1_resting_state_control.md")
    with open(out_path, "w") as f:
        f.writelines(report_lines)
    print(f"\nWrote {out_path}")
    print(f"Positive control: {'PASS' if passed else 'FAIL'}")
