# Phase D: PROTOCOL.md Section 17 spec checked against the released code and weights (2026-10-16)

Code: braindecode 1.8.1 (`Labram`, `CBraMod`, `BIOT`, `REVE`). Weights (all ungated, downloaded to `data/fm_weights/`):
`braindecode/labram-pretrained`, `braindecode/cbramod-pretrained`, `braindecode/biot-pretrained-{prest-16chs,shhs-prest-18chs,six-datasets-18chs}`,
`brain-bzh/reve-base`, `brain-bzh/reve-positions`. Adapter: `scripts/fm_adapter.py`; tests: `scripts/fm_adapter_test.py` (all pass).
"Verified" = measured from the released weights or by running the code. "Not in code" = lives in the authors' data loaders, so the adapter implements it.

| Model | Spec item | Result |
|---|---|---|
| All | Front end has nothing above 45 Hz; upsampling to 200 Hz does not restore it | Adapter resamples 128 -> 200 Hz (polyphase 25/16); a 10 Hz test tone stays at 10 Hz. Documented limitation |
| All | Scaling/normalization | **None of the four models scales or normalizes inside its forward pass** (verified by reading the code); the adapter does it, once, per model, so there is no double scaling |
| LaBraM | 14 channel names exist in its table | Verified: all 14 are in the 128-name canonical table (uppercase) |
| LaBraM | 5.8M parameters | Verified 5.82M |
| LaBraM | Units 0.1 mV, max 256 patches | Not in code. Adapter scales volts x 1e4. The released time-embedding table has 16 slots (up to 15 one-second time patches); 14 channels x 2 patches = 28 tokens, far below 256 |
| CBraMod | **4.0M parameters per the paper** | **CONTRADICTED by the released weights: 4.92M total (encoder 4.83M, patch embedding 0.05M, reconstruction head 0.04M).** Reported as a discrepancy, not adapted around |
| CBraMod | Positional encoding is a convolution across the channel axis | Verified: kernel (19, 7) over channels; reversing the channel order changes the embedding (test passes). One fixed order used: Emotiv native order (a contiguous path around the scalp) |
| CBraMod | Pretrained on 19 TUEG channels; 10 of 14 of ours have equivalents | Consistent with the 19-wide kernel; the channel-equivalence count is not checkable from code |
| BIOT | Tokens 1 s with 0.5 s overlap, 3 tokens per channel for 2 s | Verified (n_fft 200, hop 100, `center=False`): 3 per channel, 42 tokens for 14 channels |
| BIOT | Learned channel-embedding table, trained on bipolar montages | Verified: the checkpoint's table is 18 entries (16 for the PREST checkpoint); our 14 single-electrode channels use its first 14 entries, which correspond to no electrode of ours. **Label: "channel-embedding mismatch."** Checkpoint used: six-datasets-18chs (Interpretation) |
| BIOT | Per-channel 95th-percentile scaling | Not in code; implemented in the adapter on microvolt data per epoch and channel |
| REVE | REVE-Base 69M | Verified 69.19M (braindecode's docstring says 72M; the weights are 69.19M) |
| REVE | 2 s epochs work (patch 1 s, 0.1 s overlap) | Verified: 400 samples -> 2 patches, 28 tokens. The last 0.1 s is not covered by a patch. The code does not enforce "whole seconds" (300 samples gives 1 patch), it silently truncates |
| REVE | Needs 3D coordinates; one 10-05 template | Verified: all 14 of our names are in the released position bank (`reve-positions`); the same coordinates are used for every dataset |
| REVE | z-score + clip 15 SD | Not in code. Adapter: channel mean/SD fitted on the training fold only, then clip at 15 |
| Escalation | Items the released code/weights contradict | **One: CBraMod 4.92M vs 4.0M.** Informational: REVE/braindecode docstring 72M vs 69.19M (weights agree with the spec) |

Side effect noted: braindecode's REVE downloads the position bank into the MNE data directory on first use. That wrote one 60 KB file into
another project's data folder (`motor-imager-classification-with-conformal-prediction/data/reve_positions.json`). It was removed, and
`REVE_POSITIONS_PATH` now points to `data/fm_weights/reve_positions_cache/` (set inside `fm_adapter.py`).
