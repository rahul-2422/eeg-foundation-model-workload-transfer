| task | model | pooling | classes | folds | mean abs AUC diff | max | sklearn time | GPU time |
|---|---|---|---|---|---|---|---|---|
| T2 | labram | flat | 2 | 6 | 0.00034 | 0.00179 | 3 s | 4 s |
| T2 | reve | flat | 2 | 6 | 0.00000 | 0.00000 | 7 s | 4 s |
| T1 | labram | mean | 3 | 6 | 0.00005 | 0.00010 | 1 s | 8 s |
| T1 | biot | flat | 3 | 6 | 0.00004 | 0.00011 | 56 s | 150 s |
| T4 | cbramod | mean | 2 | 6 | 0.00036 | 0.00094 | 1 s | 11 s |

Acceptance (pre-registered): mean absolute AUC difference <= 0.002 in every cell: **PASS**