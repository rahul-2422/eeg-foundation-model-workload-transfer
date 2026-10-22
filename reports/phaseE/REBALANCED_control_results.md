# Rebalanced control results (added after the escalation; see AMENDMENT_rebalanced_control_2026-10-22.md)

| cell | unit | true-label AUC (seed 0) | frozen control mean | frozen rep SD | REBALANCED mean | rebalanced rep SD | \|rebal - 0.5\| | CSP fallbacks |
|---|---|---|---|---|---|---|---|---|
| D1 | cls:csp | 0.6948 | 0.4909 | 0.0299 | 0.4994 | 0.0274 | 0.0006 | 0 |
| D1 | cls:riem | 0.7343 | 0.4891 | 0.0287 | 0.5012 | 0.0291 | 0.0012 | 0 |
| D1 | cls:spectral | 0.7329 | 0.4973 | 0.0423 | 0.5090 | 0.0402 | 0.0090 | 0 |
| D1 | eegnet:erm | 0.8055 | 0.4840 | 0.0249 | 0.4964 | 0.0226 | 0.0036 | 0 |
| D1 | fm:biot | 0.7246 | 0.4870 | 0.0298 | 0.5006 | 0.0300 | 0.0006 | 0 |
| D1 | fm:cbramod | 0.6169 | 0.4968 | 0.0149 | 0.5005 | 0.0144 | 0.0005 | 0 |
| D1 | fm:labram | 0.7216 | 0.4909 | 0.0214 | 0.5039 | 0.0207 | 0.0039 | 0 |
| D1 | fm:reve | 0.7921 | 0.4901 | 0.0309 | 0.5007 | 0.0320 | 0.0007 | 0 |
| D2 | cls:csp | 0.8395 | 0.4685 | 0.0590 | 0.4801 | 0.0529 | 0.0199 | 5 |
| D2 | cls:riem | 0.8098 | 0.4966 | 0.0525 | 0.5072 | 0.0517 | 0.0072 | 0 |
| D2 | cls:spectral | 0.8655 | 0.4666 | 0.0503 | 0.4934 | 0.0446 | 0.0066 | 0 |
| D2 | eegnet:erm | 0.8840 | 0.4906 | 0.0591 | 0.5037 | 0.0529 | 0.0037 | 0 |
| D2 | fm:biot | 0.8478 | 0.4809 | 0.0424 | 0.4980 | 0.0408 | 0.0020 | 0 |
| D2 | fm:cbramod | 0.6890 | 0.4995 | 0.0207 | 0.5051 | 0.0204 | 0.0051 | 0 |
| D2 | fm:labram | 0.8244 | 0.4742 | 0.0285 | 0.4929 | 0.0281 | 0.0071 | 0 |
| D2 | fm:reve | 0.8733 | 0.4896 | 0.0381 | 0.5060 | 0.0377 | 0.0060 | 0 |

Units: 16 (D1 and D2, 8 each). Correlation across units between true-label AUC and the FROZEN control's deviation from 0.5 (descriptive, no p-values):
- signed deviation (frozen mean - 0.5): Pearson r = -0.588, Spearman rho = -0.621
- absolute deviation: Pearson r = +0.588, Spearman rho = +0.621

Decision rule (fixed before running): every rebalanced unit within 0.5 +/- 0.03? **YES** (largest |rebalanced mean - 0.5| = 0.0199; crossing units: none).
Non-converged fits in rebalanced runs: 0; CSP fallbacks: 5.
