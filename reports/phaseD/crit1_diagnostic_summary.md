Repetitions per model in the null: 100 (reps 0-2 are the three repetitions of the original Gate 3P control).

### reve (STEW, pretrained native, mean pooling)
- original control: reps [0.51, 0.643, 0.507], 3-rep mean 0.553; reproduction: max |per-subject AUC difference| vs original run = 0.0e+00
- single-rep subject-mean AUC under the shuffle (n=100): mean 0.503, SD 0.051, 2.5/50/97.5 percentiles 0.409/0.506/0.608, min 0.396, max 0.647; fraction of reps >= 0.55: 0.14
- 3-rep mean null: non-overlapping triplets (n=33) mean 0.503 SD 0.030; random triplets (20,000 draws) SD 0.029; 97.5th percentile 0.562
- where the observed 3-rep mean 0.553 falls: percentile 95.4 of the random-triplet null (P[null >= observed] = 0.046); fraction of triplets with mean > 0.55: 0.056
- rep mean vs flip imbalance |flipped-17|: correlation +0.41 (flipped counts range 11-23 of 34)

### labram (STEW, pretrained native, mean pooling)
- original control: reps [0.539, 0.525, 0.505], 3-rep mean 0.523; reproduction: max |per-subject AUC difference| vs original run = 2.9e-03
- single-rep subject-mean AUC under the shuffle (n=100): mean 0.501, SD 0.041, 2.5/50/97.5 percentiles 0.423/0.504/0.579, min 0.414, max 0.594; fraction of reps >= 0.55: 0.15
- 3-rep mean null: non-overlapping triplets (n=33) mean 0.502 SD 0.022; random triplets (20,000 draws) SD 0.024; 97.5th percentile 0.548
- where the observed 3-rep mean 0.523 falls: percentile 81.0 of the random-triplet null (P[null >= observed] = 0.190); fraction of triplets with mean > 0.55: 0.020
- rep mean vs flip imbalance |flipped-17|: correlation +0.47 (flipped counts range 11-23 of 34)

### cbramod (STEW, pretrained native, mean pooling)
- original control: reps [0.497, 0.522, 0.491], 3-rep mean 0.504; reproduction: max |per-subject AUC difference| vs original run = 0.0e+00
- single-rep subject-mean AUC under the shuffle (n=100): mean 0.501, SD 0.033, 2.5/50/97.5 percentiles 0.439/0.498/0.579, min 0.413, max 0.584; fraction of reps >= 0.55: 0.06
- 3-rep mean null: non-overlapping triplets (n=33) mean 0.500 SD 0.018; random triplets (20,000 draws) SD 0.019; 97.5th percentile 0.539
- where the observed 3-rep mean 0.504 falls: percentile 55.5 of the random-triplet null (P[null >= observed] = 0.445); fraction of triplets with mean > 0.55: 0.005
- rep mean vs flip imbalance |flipped-17|: correlation +0.67 (flipped counts range 11-23 of 34)

### biot (STEW, pretrained native, mean pooling)
- original control: reps [0.545, 0.526, 0.442], 3-rep mean 0.504; reproduction: max |per-subject AUC difference| vs original run = 0.0e+00
- single-rep subject-mean AUC under the shuffle (n=100): mean 0.501, SD 0.041, 2.5/50/97.5 percentiles 0.426/0.501/0.577, min 0.371, max 0.590; fraction of reps >= 0.55: 0.12
- 3-rep mean null: non-overlapping triplets (n=33) mean 0.501 SD 0.024; random triplets (20,000 draws) SD 0.023; 97.5th percentile 0.546
- where the observed 3-rep mean 0.504 falls: percentile 54.7 of the random-triplet null (P[null >= observed] = 0.453); fraction of triplets with mean > 0.55: 0.017
- rep mean vs flip imbalance |flipped-17|: correlation +0.49 (flipped counts range 11-23 of 34)

### REVE per-subject AUCs under the shuffle (34 held-out subjects, the three original repetitions)
- rep 0 (flipped 16/34): subject-mean 0.510, SD across subjects 0.194, min 0.095, max 0.869
  AUCs: 0.60, 0.62, 0.75, 0.55, 0.32, 0.40, 0.85, 0.30, 0.34, 0.32, 0.36, 0.61, 0.23, 0.53, 0.52, 0.54, 0.49, 0.82, 0.23, 0.53, 0.53, 0.87, 0.80, 0.09, 0.52, 0.73, 0.52, 0.57, 0.36, 0.28, 0.44, 0.40, 0.58, 0.74
- rep 1 (flipped 13/34): subject-mean 0.643, SD across subjects 0.207, min 0.163, max 0.969
  AUCs: 0.69, 0.29, 0.52, 0.67, 0.67, 0.84, 0.39, 0.54, 0.57, 0.89, 0.83, 0.91, 0.75, 0.31, 0.58, 0.88, 0.78, 0.60, 0.58, 0.76, 0.37, 0.36, 0.46, 0.80, 0.80, 0.40, 0.59, 0.97, 0.88, 0.16, 0.86, 0.73, 0.68, 0.77
- rep 2 (flipped 16/34): subject-mean 0.507, SD across subjects 0.215, min 0.159, max 0.902
  AUCs: 0.90, 0.58, 0.21, 0.46, 0.61, 0.82, 0.21, 0.18, 0.22, 0.62, 0.66, 0.45, 0.63, 0.67, 0.30, 0.52, 0.58, 0.56, 0.77, 0.38, 0.26, 0.18, 0.44, 0.16, 0.53, 0.88, 0.44, 0.31, 0.84, 0.39, 0.56, 0.69, 0.51, 0.71