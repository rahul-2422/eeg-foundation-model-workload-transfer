# Phase A1, B8 resulting action 3 (PROGRESS.md): direct, cheap reproduction of Hinss et al.
# 2023's own technical-validation comparisons (Sci. Data, DOI 10.1038/s41597-022-01898-y) - their
# exact 3 electrode clusters, absolute mean power, their exact difficulty comparisons - to check
# this project's pipeline against the published sign/significance, not magnitude (they use a GLM
# with t(256); this project uses Wilcoxon signed-rank across subjects - different statistics, not
# compared numerically).
import os

import numpy as np
from scipy.stats import wilcoxon
from statsmodels.stats.multitest import multipletests

from a1_physiology import band_power_per_channel, load_subject_band_power

# Hinss et al.'s own clusters. Cz is not in this project's montage (channel_audit.md - dropped by
# read_filter() for all subjects since it's missing in raw data for subjects 1-9) - using 9/10
# central channels, noted explicitly in the output rather than silently.
CLUSTERS = {
    "frontal": ["F3", "F1", "Fz", "F2", "F4", "FC3", "FC1", "FCz", "FC2", "FC4"],
    "central": ["C3", "C1", "Cz", "C2", "C4", "CP3", "CP1", "CPz", "CP2", "CP4"],  # Cz dropped below
    "parieto_occipital": ["P3", "P1", "Pz", "P2", "P4", "PO3", "POz", "PO4", "O1", "Oz", "O2"],
}

# Hinss et al.'s own bands (theta 4-8 matches this project's BANDS; alpha 8-13 differs slightly
# from this project's 8-12 used elsewhere in A1 - using their exact band here for this comparison).
HINSS_BANDS = {"theta": (4, 8), "alpha": (8, 13)}


def cluster_scalar_per_subject(label, band, cluster_channels):
    """{subject: scalar}, band power averaged over the cluster's available channels (Hinss et al.
    average over the electrode cluster before the group-level test)."""
    per_channel, ch_names = load_subject_band_power(label, band)
    available = [c for c in cluster_channels if c in ch_names]
    missing = [c for c in cluster_channels if c not in ch_names]
    idx = [ch_names.index(c) for c in available]
    return {s: float(np.mean(v[idx])) for s, v in per_channel.items()}, available, missing


def paired_scalar_contrast(a_by_subject, b_by_subject):
    """Wilcoxon signed-rank on a single cluster-averaged scalar per subject (a minus b)."""
    subjects = sorted(set(a_by_subject) & set(b_by_subject))
    diffs = np.array([a_by_subject[s] - b_by_subject[s] for s in subjects])
    if np.all(diffs == 0):
        return float(diffs.mean()), 1.0, len(subjects)
    _, p = wilcoxon(diffs)
    return float(diffs.mean()), float(p), len(subjects)


if __name__ == "__main__":
    report = ["# A1 - Direct reproduction of Hinss et al. 2023's technical validation\n"]
    report.append("\nComparing sign and significance only (Hinss et al. use a GLM with t(256); this "
                   "project uses Wilcoxon signed-rank across 29 subjects - different statistics, not "
                   "compared numerically).\n")

    all_pvals = []
    rows = []

    matb_comparisons = [("matb_med", "matb_easy", "MATB medium minus easy"),
                         ("matb_diff", "matb_easy", "MATB difficult minus easy")]
    nback_comparisons = [("nback_1", "nback_0", "n-back 1-back minus 0-back"),
                          ("nback_2", "nback_1", "n-back 2-back minus 1-back"),
                          ("nback_2", "nback_0", "n-back 2-back minus 0-back")]

    # Pass 1: compute every comparison's p-value first - FDR correction needs the full set before
    # any of it can be written out grouped by band/cluster.
    for band_name, band in HINSS_BANDS.items():
        for cluster_name, cluster_channels in CLUSTERS.items():
            for high, low, desc in matb_comparisons + nback_comparisons:
                high_scalar, available, missing = cluster_scalar_per_subject(high, band, cluster_channels)
                low_scalar, _, _ = cluster_scalar_per_subject(low, band, cluster_channels)
                mean_diff, p_raw, n_subj = paired_scalar_contrast(high_scalar, low_scalar)
                all_pvals.append(p_raw)
                rows.append((band_name, cluster_name, desc, mean_diff, p_raw, n_subj, available, missing))

    rejected, p_fdr, _, _ = multipletests(all_pvals, alpha=0.05, method="fdr_bh")

    # Pass 2: write the report grouped by band/cluster, using the globally-FDR-corrected p-values.
    for band_name, band in HINSS_BANDS.items():
        report.append(f"\n## Band: {band_name} ({band[0]}-{band[1]} Hz)\n")
        for cluster_name, cluster_channels in CLUSTERS.items():
            report.append(f"\n### Cluster: {cluster_name}\n")
            for i, (b, c, desc, mean_diff, p_raw, n_subj, available, missing) in enumerate(rows):
                if b != band_name or c != cluster_name:
                    continue
                sig = "***" if rejected[i] else ""
                missing_note = f" (missing from montage: {', '.join(missing)})" if missing else ""
                report.append(f"- {desc} (n={n_subj}): diff={mean_diff:+.4g}, "
                               f"p_raw={p_raw:.4f}, p_fdr={p_fdr[i]:.4f} {sig}{missing_note}\n")

    report.append("\n## Comparison against Hinss et al.'s reported results\n")
    report.append("\nHinss et al. report (their exact comparisons, GLM t(256)):\n")
    report.append("- MATB theta, easy minus medium: frontal t=-4.35, posterior t=-5.74 (both significant, "
                   "theta HIGHER in medium/difficult than easy)\n")
    report.append("- MATB theta, easy minus difficult: frontal t=-3.54, posterior t=-6.18 (both significant)\n")
    report.append("- MATB alpha, easy minus difficult, posterior only: t=-3.45 (significant, alpha HIGHER "
                   "in difficult than easy - opposite of the textbook direction, as they themselves note)\n")
    report.append("- n-back: no significant difficulty effect on theta or alpha in any cluster\n")

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "A1_hinss_validation_repro.md")
    with open(out_path, "w") as f:
        f.writelines(report)
    print(f"Wrote {out_path}")
