# B14 diagnostic (EXPLORATORY: post hoc, CPU only, cannot change any registered reading)

Implementation notes item 18; `PROGRESS.md`, Blocker B14 'Resulting action' 3 (a) and (b). All numbers below are recomputed from the stored results and the epoch store; nothing registered is edited.

## (a) Systematic or minority? C1 (COG-BCI -> STEW), 34 target subjects, seed-averaged per-subject AUC

| view | mean AUC | subjects below 0.5 | of | exact two-sided sign test p | subjects equal to 0.5 |
|---|---|---|---|---|---|
| riem | 0.418 | 22 | 34 | 0.121 | 0 |
| spectral | 0.799 | 1 | 34 | 4.07e-09 | 0 |
| csp | 0.648 | 10 | 34 | 0.0243 | 0 |

Descriptive; the sign test treats subjects as independent, which the shared source-trained model does not guarantee (see the LOSO caveat in the pre-E3 report).

## (b) Direction check: Riemannian tangent-space logistic regression fitted separately on each dataset

Setup: 14 shared channels; OAS covariances; tangent space at each dataset's own Riemannian mean (per-dataset re-centering); features standardized; pyriemann feature order checked (first coordinates: diagonal AF3 then off-diagonal AF3xF7, AF3xF3: True). Samples: the capped all-subject samples of seed 0 (2900 COG-BCI epochs, 3093 STEW epochs).

Frozen C from C1 for seed 0: **10** (the three C1 seeds chose 10, 1, 0.01: the choice is unstable across seeds); the other two values are run as a stability check.

| C | Pearson r between the COG-BCI and STEW activation patterns | Pearson r between the weight vectors | Spearman rho of the patterns |
|---|---|---|---|
| 10 (frozen, seed 0) | +0.303 | +0.020 | +0.268 |
| 0.01 | +0.324 | +0.009 | +0.283 |
| 1 | +0.304 | +0.020 | +0.270 |

Five largest-|loading| features of each activation pattern (frozen C = 10); coordinate = tangent-space entry (diagonal = a channel, XxY = a channel pair) in the re-centered (whitened) space, so channel names are approximate; sign = direction towards the 'high workload' class:

| rank | COG-BCI pattern | loading | STEW pattern | loading |
|---|---|---|---|---|
| 1 | F7xAF4 | -0.703 | FC5xF8 | -2.004 |
| 2 | FC5xAF4 | -0.690 | FC6xF8 | +1.658 |
| 3 | T7xAF4 | -0.687 | F7xFC5 | +1.616 |
| 4 | AF3xF7 | -0.583 | F7xF8 | -1.594 |
| 5 | F7xT7 | +0.571 | F7xFC6 | -1.477 |

Share of the summed |diagonal loadings| that falls on the edge channels (AF3, AF4, F7, F8, T7, T8): COG-BCI 0.43, STEW 0.60 (6 of 14 channels = 0.43 if spread evenly).

## Spectral view as reference (linear logistic-regression surrogate of the registered RBF-SVM; same numeric C as the seed-0 C1 SVM = 0.1; features are band-major, as in `spectral_features`)

Pearson r between the COG-BCI and STEW activation patterns: **+0.881** (Spearman +0.850); weight vectors +0.294.

| rank | COG-BCI pattern | loading | STEW pattern | loading |
|---|---|---|---|---|
| 1 | T7 beta | -0.615 | O2 theta | +1.770 |
| 2 | FC5 delta | +0.589 | T8 beta | -1.443 |
| 3 | FC5 beta | -0.587 | T8 gamma | -1.399 |
| 4 | AF4 alpha | -0.577 | O1 theta | +1.365 |
| 5 | P7 alpha | -0.574 | T8 delta | +1.356 |

## Interpretation (Inference; exploratory; not used for any registered reading)
1. **(a) Majority, not unanimous.** 22 of 34 subjects (65%) are below 0.5 with the Riemannian view (exact sign test p = 0.12), against 1 of 34 for the spectral view. The below-chance mean (0.418) comes from a majority of subjects with large between-subject spread, not from all subjects; a 50/50 split cannot be rejected at 0.05.
2. **(b) The registered 'direction reversal' signature is not seen.** The Riemannian activation patterns of the two datasets correlate at **+0.30** (frozen C = 10; +0.32 and +0.30 for the other two C values), not negatively, while the spectral reference correlates at **+0.88**. The weight vectors themselves are essentially uncorrelated (r about 0.02), as expected for 105 strongly correlated tangent-space features.
3. **Edge channels.** The share of the summed |diagonal loadings| on the six edge channels is 0.60 in the STEW pattern against 0.43 in the COG-BCI pattern (0.43 = spread evenly). All five largest STEW features involve F7, F8 or the FC5/FC6 pairs, but two of the five largest COG-BCI features also involve F7, T7, AF3 or AF4. The edge-channel signature is stronger in STEW, not exclusive to it: compatible with a residual ocular or muscle contribution in STEW (EOG-proxy cleaning), but it does not establish one.
4. **Limit of the Riemannian comparison.** After per-dataset re-centering each dataset's tangent coordinates are expressed in its own whitened basis, so a low pattern correlation between the two datasets can reflect a basis mismatch as well as genuinely different discriminative directions; the spectral comparison is in physical channel-by-band coordinates and is therefore not like-for-like with it. A common-reference variant was not run.
5. **Net.** Neither pre-specified signature (negative Riemannian pattern correlation with positive spectral; edge-channel dominance in STEW only) is clearly present. The diagnostic does not identify the cause of the C1 reversal; the candidates 'construct-level difference' and 'acquisition and cleaning difference' remain open. Registered tables are unchanged.
