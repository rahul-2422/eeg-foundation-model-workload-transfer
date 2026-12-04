# Supplementary data files

Plain CSV versions of the long supplementary tables (the same rows as results/tables/<name>.tex; footnote marks removed, intervals split into two columns, empty field for not applicable).
Values are those of the results tagged results-v1.2, at the precision stored there. Written by scripts/results_tables.py, checked by scripts/results_tables_check.py.
Cells: C1 COG-BCI to STEW; C2 STEW to COG-BCI; C3 COG-BCI MATB, 3-class; C4 ds003838, memory vs listening; D1 within COG-BCI; D2 within STEW; S1 to S4 secondary, construct-mismatched.

## supp_registered_readings.csv

Every registered comparison, families F1 to F6. 294 rows.

Sources: reports/phaseE/PRE_E3_tables.md (F1 to F4), E3_tables.md (F5, F6), CI_tables.md (intervals), reports/phase5/RESULTS_MASTER.md Part 4 (marginal flag); the two six-decimal upper endpoints are recomputed from the stored per-subject scores (e1_w*.pkl, classical_*.pkl).

| column | meaning |
|---|---|
| family | registered comparison family |
| cell | train and test cell |
| comparison | comparison, A minus B |
| n | number of paired subjects |
| mean_diff | mean AUC difference |
| ci_lower | 95% interval, lower end |
| ci_upper | 95% interval, upper end |
| mde | minimum detectable effect |
| p | paired Wilcoxon p |
| q | Benjamini-Hochberg q (empty: none stored) |
| reading | A > B, A < B or indistinguishable |
| marginal | yes: an A > B or A < B reading with absolute difference below 1.25 times its MDE (screening aid) |

## supp_descriptive_comparisons.csv

Descriptive paired comparisons, read by the MDE alone. 119 rows.

Sources: reports/phaseE/PRE_E3_tables.md (T8), E3_tables.md (T10, T12), CI_tables.md (intervals).

| column | meaning |
|---|---|
| set | descriptive table: named (frozen probe vs a named pipeline), init. (pretrained minus randomly initialized), fine-tuned (vs task-specific method); negative controls: control set |
| cell | train and test cell |
| comparison | comparison, A minus B |
| n | number of paired subjects |
| mean_diff | mean AUC difference |
| ci_lower | 95% interval, lower end |
| ci_upper | 95% interval, upper end |
| mde | minimum detectable effect |
| reading | A > B, A < B or indistinguishable |
| not_established | yes: result stated as not established |

## supp_secondary_metrics.csv

AUC and balanced accuracy per method. 186 rows.

Sources: reports/phaseE/SECONDARY_METRICS.md.

| column | meaning |
|---|---|
| cell | train and test cell |
| unit | method |
| access | target data used |
| auc | mean ROC-AUC |
| balanced_accuracy | mean balanced accuracy |
| auc_minus_balanced_accuracy | difference of the two |
| subjects | number of subjects |

## supp_calibration_means.csv

Mean AUC at every k of the calibration experiments. 144 rows.

Sources: results/tables/calibration_means.csv (from reports/phaseE/PRE_E3_tables.md T4, E3_tables.md T11 and the stored per-subject results p3_wB.pkl, e3_f6_w*.pkl).

| column | meaning |
|---|---|
| cell | train and test cell |
| model | model |
| initialization | pretrained or randomly initialized |
| mode | frozen probe, LoRA or full fine-tuning |
| adapter | personal, exchanged or target-only |
| auc_k0 | mean AUC at k = 0 |
| auc_k5 | mean AUC at k = 5 |
| auc_k10 | mean AUC at k = 10 |
| auc_k20 | mean AUC at k = 20 |
| auc_k50 | mean AUC at k = 50 (empty: not run) |
| k_not_in_earlier_table | k values read from the stored per-subject results, printed in no earlier results table |

## supp_negative_controls.csv

Negative controls with scrambled labels. 130 rows.

Sources: reports/phaseE/PRE_E3_audit.md, REBALANCED_control_results.md, SENSITIVITY_tables.md.

| column | meaning |
|---|---|
| set | descriptive table: named (frozen probe vs a named pipeline), init. (pretrained minus randomly initialized), fine-tuned (vs task-specific method); negative controls: control set |
| cell | train and test cell |
| method | method |
| mean_control_auc | mean control AUC |
| repetition_sd | SD over repetitions |
| passed | mean within 0.5 +/- 0.03 |

## supp_matched_cleaning.csv

Sensitivity analysis with matched cleaning. 80 rows.

Sources: reports/phaseE/SENSITIVITY_tables.md (S-A, S-A2), CI_tables.md (intervals).

| column | meaning |
|---|---|
| part | table part (matched cleaning: 1 unit change, 2 registered comparisons read again, 3 added family; grid: reselection or reading) |
| cell | train and test cell |
| comparison | comparison, A minus B |
| arm | primary or matched cleaning, or matched minus primary |
| primary_auc | AUC, primary cleaning |
| matched_auc | AUC, matched cleaning |
| n | number of paired subjects |
| mean_diff | mean AUC difference |
| ci_lower | 95% interval, lower end |
| ci_upper | 95% interval, upper end |
| mde | minimum detectable effect |
| q | Benjamini-Hochberg q (empty: none stored) |
| reading | A > B, A < B or indistinguishable |
| marginal | yes: an A > B or A < B reading with absolute difference below 1.25 times its MDE (screening aid) |

## supp_lr_grid_extension.csv

Sensitivity analysis with an extended learning-rate grid. 41 rows.

Sources: reports/phaseE/SENSITIVITY_tables.md (S-B), CI_tables.md (intervals and the six-value MDE).

| column | meaning |
|---|---|
| part | table part (matched cleaning: 1 unit change, 2 registered comparisons read again, 3 added family; grid: reselection or reading) |
| model | model |
| mode | frozen probe, LoRA or full fine-tuning |
| groups | fine-tuning groups |
| groups_best_differs | groups whose best of six learning rates differs from the registered choice |
| groups_new_value_wins | groups won by 3e-6 or 3e-3 |
| cell | train and test cell |
| versus | comparator |
| diff_4values | difference, four-value grid |
| reading_4values | reading, four-value grid |
| ci_lower_4values | interval, four values, lower |
| ci_upper_4values | interval, four values, upper |
| diff_6values | difference, six-value grid |
| reading_6values | reading, six-value grid |
| ci_lower_6values | interval, six values, lower |
| ci_upper_6values | interval, six values, upper |
| mde_6values | MDE, six-value grid |
| reading_changed | yes: the two readings differ |
