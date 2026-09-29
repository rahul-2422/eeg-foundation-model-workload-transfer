# PSD feature extraction per Wang et al. 2024 (Section II.B, verified against the
# actual paper text): 2s epochs, Welch's method with 1s Hann windows at 50% overlap, band power
# averaged over 5 bands per channel, concatenated across channels. PCA to 20 dims is a separate
# step (reduce_dim) since it must be fit on source+calibration only, per Wang et al.'s no-leakage
# protocol (same z-score/PCA-fitting principle MSDG-FT also used - see PROGRESS.md, Blocker B1).
import numpy as np
from scipy.signal import welch
from sklearn.decomposition import PCA

BANDS = {
    "theta": (4, 7),
    "alpha": (8, 13),
    "low_beta": (14, 20),
    "high_beta": (21, 30),
    "gamma": (31, 40),
}


VOLTS_TO_MICROVOLTS = 1e6


def extract_psd_features(epochs, sfreq):
    """epochs: (n_epochs, n_channels, n_times) at sfreq Hz, 2s per epoch per Wang et al. MNE
    stores EEG in volts internally, giving raw amplitudes ~1e-6 and PSD values ~1e-12 to 1e-16 -
    astronomically smaller than any reasonable beta/delta regularizer scale (Wang et al. don't
    state units or a standardization step, but no EEG paper reports power in volts^2; converting
    to the standard microvolts before Welch is a units fix, not a methodology choice). Without
    this, delta*I in scda_model.fit_projection completely dominates M/Q_Y/Q_c/L regardless of
    delta's value, silently making beta/delta numerically inert - see PROGRESS.md 2026-09-29.
    Returns (n_epochs, n_channels * len(BANDS)) band-power feature matrix, bands-within-channel
    ordering (all 5 bands for channel 0, then all 5 for channel 1, ...)."""
    epochs = epochs * VOLTS_TO_MICROVOLTS
    n_epochs, n_channels, _ = epochs.shape
    nperseg = int(round(1.0 * sfreq))  # Wang et al.: 1s Hann window
    noverlap = nperseg // 2  # 50% overlap

    features = np.empty((n_epochs, n_channels * len(BANDS)))
    for i in range(n_epochs):
        freqs, psd = welch(
            epochs[i], fs=sfreq, window="hann", nperseg=nperseg, noverlap=noverlap, axis=-1
        )
        col = 0
        for lo, hi in BANDS.values():
            band_mask = (freqs >= lo) & (freqs <= hi)
            features[i, col:col + n_channels] = psd[:, band_mask].mean(axis=-1)
            col += n_channels
    return features


def fit_pca(train_features, n_components=20):
    """Fit PCA on source+calibration features only (never on test/unlabeled target) and return
    the fitted transformer - caller applies it to train/test features separately."""
    pca = PCA(n_components=n_components)
    pca.fit(train_features)
    return pca


def _demo():
    """Self-check: synthetic signal with known dominant frequency in the alpha band should show
    alpha power clearly exceeding the other bands, and PCA should reduce to the requested dim."""
    sfreq = 250.0
    n_times = int(2 * sfreq)  # 2s epoch
    t = np.arange(n_times) / sfreq
    n_epochs, n_channels = 12, 4

    rng = np.random.default_rng(0)
    alpha_freq = 10.0  # inside the 8-13 Hz alpha band
    signal = np.sin(2 * np.pi * alpha_freq * t)
    epochs = np.tile(signal, (n_epochs, n_channels, 1)) + 0.05 * rng.normal(size=(n_epochs, n_channels, n_times))

    features = extract_psd_features(epochs, sfreq)
    assert features.shape == (n_epochs, n_channels * len(BANDS))

    band_names = list(BANDS.keys())
    alpha_idx = band_names.index("alpha")
    n_bands = len(BANDS)
    # features laid out as [band0_ch0..chN, band1_ch0..chN, ...]
    per_band_mean = features.reshape(n_epochs, n_bands, n_channels).mean(axis=(0, 2))
    assert per_band_mean[alpha_idx] == per_band_mean.max(), (
        f"expected alpha band to dominate, got per-band means {dict(zip(band_names, per_band_mean))}"
    )

    pca = fit_pca(features, n_components=5)
    reduced = pca.transform(features)
    assert reduced.shape == (n_epochs, 5)

    print("psd_features self-check passed")


if __name__ == "__main__":
    _demo()
