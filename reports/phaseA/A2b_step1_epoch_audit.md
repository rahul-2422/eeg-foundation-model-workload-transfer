# A2b Step 1 - Epoch audit

## Source file per class (structural - same for both arms)

Each class is a **separate continuous recording file** - not a within-file split. n-back: zeroBACK.set / oneBACK.set / twoBACK.set. MATB: MATBeasy.set / MATBmed.set / MATBdiff.set. Any classifier result unavoidably conflates class-of-interest with recording-of-origin.

## Block-boundary / dense-annotation-region margins (sample of 5 files per label)

Margin = time between the file's start/end and its first/last non-boundary annotation. A large margin would mean fixed-length epoching pulls in non-task time (instructions, rest). Small margins mean epochs span mostly the dense annotated region (see B8's 2026-10-06 addendum for the original n-back-only version of this check).

**nback_0 (zeroBACK)**
- sub-01/zeroBACK.set: dur=396.6s, start margin=7.8s (2.0%), end margin=0.0s (0.0%)
- sub-01/zeroBACK.set: dur=388.6s, start margin=3.4s (0.9%), end margin=0.0s (0.0%)
- sub-01/zeroBACK.set: dur=316.4s, start margin=4.1s (1.3%), end margin=0.0s (0.0%)
- sub-02/zeroBACK.set: dur=403.0s, start margin=17.6s (4.4%), end margin=0.0s (0.0%)
- sub-02/zeroBACK.set: dur=331.0s, start margin=12.2s (3.7%), end margin=0.0s (0.0%)

**nback_1 (oneBACK)**
- sub-01/oneBACK.set: dur=411.3s, start margin=17.1s (4.2%), end margin=0.0s (0.0%)
- sub-01/oneBACK.set: dur=396.1s, start margin=2.7s (0.7%), end margin=0.0s (0.0%)
- sub-01/oneBACK.set: dur=311.0s, start margin=1.5s (0.5%), end margin=0.0s (0.0%)
- sub-02/oneBACK.set: dur=391.3s, start margin=8.2s (2.1%), end margin=0.0s (0.0%)
- sub-02/oneBACK.set: dur=325.0s, start margin=13.3s (4.1%), end margin=0.0s (0.0%)

**nback_2 (twoBACK)**
- sub-01/twoBACK.set: dur=394.8s, start margin=8.7s (2.2%), end margin=0.0s (0.0%)
- sub-01/twoBACK.set: dur=395.0s, start margin=6.6s (1.7%), end margin=0.0s (0.0%)
- sub-01/twoBACK.set: dur=321.7s, start margin=5.5s (1.7%), end margin=0.0s (0.0%)
- sub-02/twoBACK.set: dur=402.6s, start margin=18.4s (4.6%), end margin=0.0s (0.0%)
- sub-02/twoBACK.set: dur=323.4s, start margin=10.3s (3.2%), end margin=0.0s (0.0%)

**matb_easy (MATBeasy)**
- sub-01/MATBeasy.set: dur=299.5s, start margin=0.5s (0.2%), end margin=0.0s (0.0%)
- sub-01/MATBeasy.set: dur=299.4s, start margin=0.1s (0.0%), end margin=0.0s (0.0%)
- sub-01/MATBeasy.set: dur=299.3s, start margin=0.5s (0.2%), end margin=0.0s (0.0%)
- sub-02/MATBeasy.set: dur=299.4s, start margin=0.5s (0.2%), end margin=0.0s (0.0%)
- sub-02/MATBeasy.set: dur=299.2s, start margin=0.5s (0.2%), end margin=0.0s (0.0%)

**matb_med (MATBmed)**
- sub-01/MATBmed.set: dur=299.1s, start margin=0.5s (0.2%), end margin=0.0s (0.0%)
- sub-01/MATBmed.set: dur=299.4s, start margin=0.1s (0.0%), end margin=0.0s (0.0%)
- sub-01/MATBmed.set: dur=299.6s, start margin=0.1s (0.0%), end margin=0.0s (0.0%)
- sub-02/MATBmed.set: dur=299.5s, start margin=0.0s (0.0%), end margin=0.0s (0.0%)
- sub-02/MATBmed.set: dur=299.1s, start margin=0.0s (0.0%), end margin=0.0s (0.0%)

**matb_diff (MATBdiff)**
- sub-01/MATBdiff.set: dur=299.5s, start margin=0.0s (0.0%), end margin=0.0s (0.0%)
- sub-01/MATBdiff.set: dur=299.3s, start margin=0.1s (0.0%), end margin=0.0s (0.0%)
- sub-01/MATBdiff.set: dur=299.4s, start margin=0.1s (0.0%), end margin=0.0s (0.0%)
- sub-02/MATBdiff.set: dur=299.2s, start margin=0.4s (0.1%), end margin=0.0s (0.0%)
- sub-02/MATBdiff.set: dur=299.4s, start margin=0.5s (0.2%), end margin=0.0s (0.0%)

## Arm 1 epoch counts and spacing (522 subject-session-label rows)

- Rows with fewer than 60 epochs (Hinss et al.'s figure): 275/522
- Rows with any epoch-start overlap (should be zero by construction - `make_fixed_length_epochs(overlap=0.0)`): 0/522
- Rows with any timing gap (dropped epochs breaking the regular 5s spacing): 403/522

| Label | Mean epochs | Min | Max | N below 60 |
|---|---:|---:|---:|---:|
| nback_0 | 63.3 | 58 | 78 | 3 |
| nback_1 | 63.9 | 58 | 80 | 8 |
| nback_2 | 64.5 | 59 | 87 | 3 |
| matb_easy | 56.5 | 54 | 59 | 87 |
| matb_med | 57.6 | 56 | 59 | 87 |
| matb_diff | 57.6 | 54 | 59 | 87 |

Subject-sessions below 60:
- matb_easy/sub-03/ses-S3: 54 epochs
- matb_easy/sub-12/ses-S2: 54 epochs
- matb_easy/sub-25/ses-S3: 54 epochs
- matb_easy/sub-24/ses-S2: 54 epochs
- matb_easy/sub-17/ses-S2: 54 epochs
- matb_easy/sub-27/ses-S2: 54 epochs
- matb_easy/sub-19/ses-S2: 54 epochs
- matb_easy/sub-03/ses-S2: 54 epochs
- matb_diff/sub-14/ses-S2: 54 epochs
- matb_easy/sub-08/ses-S2: 55 epochs
- matb_easy/sub-23/ses-S3: 55 epochs
- matb_easy/sub-15/ses-S2: 55 epochs
- matb_easy/sub-04/ses-S1: 55 epochs
- matb_easy/sub-27/ses-S1: 55 epochs
- matb_easy/sub-14/ses-S3: 55 epochs
- matb_easy/sub-01/ses-S3: 55 epochs
- matb_easy/sub-01/ses-S2: 55 epochs
- matb_easy/sub-23/ses-S2: 55 epochs
- matb_easy/sub-17/ses-S1: 55 epochs
- matb_easy/sub-11/ses-S2: 55 epochs

## Arm 2 epoch counts and spacing (522 subject-session-label rows)

- Rows with fewer than 60 epochs (Hinss et al.'s figure): 261/522
- Rows with any epoch-start overlap (should be zero by construction - `make_fixed_length_epochs(overlap=0.0)`): 0/522
- Rows with any timing gap (dropped epochs breaking the regular 5s spacing): 0/522

| Label | Mean epochs | Min | Max | N below 60 |
|---|---:|---:|---:|---:|
| nback_0 | 65.7 | 62 | 82 | 0 |
| nback_1 | 66.4 | 62 | 82 | 0 |
| nback_2 | 67.3 | 63 | 90 | 0 |
| matb_easy | 59.0 | 59 | 59 | 87 |
| matb_med | 59.0 | 59 | 59 | 87 |
| matb_diff | 59.0 | 59 | 59 | 87 |

Subject-sessions below 60:
- matb_easy/sub-03/ses-S3: 59 epochs
- matb_easy/sub-08/ses-S2: 59 epochs
- matb_easy/sub-23/ses-S3: 59 epochs
- matb_easy/sub-12/ses-S3: 59 epochs
- matb_easy/sub-16/ses-S3: 59 epochs
- matb_easy/sub-07/ses-S1: 59 epochs
- matb_easy/sub-26/ses-S1: 59 epochs
- matb_easy/sub-11/ses-S1: 59 epochs
- matb_easy/sub-15/ses-S2: 59 epochs
- matb_easy/sub-20/ses-S2: 59 epochs
- matb_easy/sub-13/ses-S3: 59 epochs
- matb_easy/sub-04/ses-S1: 59 epochs
- matb_easy/sub-15/ses-S3: 59 epochs
- matb_easy/sub-21/ses-S2: 59 epochs
- matb_easy/sub-27/ses-S1: 59 epochs
- matb_easy/sub-09/ses-S3: 59 epochs
- matb_easy/sub-20/ses-S1: 59 epochs
- matb_easy/sub-13/ses-S1: 59 epochs
- matb_easy/sub-02/ses-S2: 59 epochs
- matb_easy/sub-18/ses-S3: 59 epochs
