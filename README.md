# EEG foundation models vs task-specific methods for cross-dataset mental-workload decoding

> Curated from a private working repository. Commit dates are original. Files were edited for publication (wording, paths, and references to the private working logs, which are summarized in PLAN.md and PROGRESS.md, added in the final commit); the frozen pre-registration's content is otherwise as committed. AI coding assistance was used.

License: MIT for the code, documents and result files (see LICENSE); datasets and model weights are not included and keep their own licenses.

Research repository (gap-year portfolio project). This README contains only the repository map and the reproducibility instructions; the project description, protocol and results are in the documents listed below. **No dataset or model weight is redistributed here.**

## Where things are
| What | Where |
|---|---|
| Project rules, research question | `PLAN.md`, `PROTOCOL.md` |
| Frozen Phase E pre-registration (commit `d79e33a`) and every later decision | `reports/phaseE/PHASE_E_prereg.md`, `reports/phaseE/PHASE_E_implementation_notes.md` (items 1 to 21) |
| Results reports | `reports/phaseE/PRE_E3_REPORT.md` (frozen probes), `reports/phaseE/E3_REPORT.md` (F5, F6), `reports/phaseE/SECONDARY_METRICS.md`, `reports/phaseE/SENSITIVITY_tables.md` |
| Phase 5 analysis outputs | `reports/phase5/` (`RESULTS_MASTER.md`, `DEVIATIONS.md`, `figures/`) |
| Progress log and blockers | `PROGRESS.md` |
| Code | `scripts/` (`pe_*.py` = Phase E runners and report generators; `fm_adapter.py` = foundation-model input adapter) |
| Stored results (small pickles) | `reports/phaseE/*.pkl`, `reports/phaseD/*.pkl` |

## Environment
Python 3.11, locked in `uv.lock` (`pyproject.toml`). Main versions: torch 2.14.0 (CUDA 13.0 build), braindecode 1.8.1, MNE 1.13.2, mne-icalabel 0.10.0, pyriemann 0.12, scikit-learn 1.9.1, numpy 2.4.6, scipy 1.17.1.
```
uv sync            # creates .venv from uv.lock
PY=.venv/bin/python3
```
Hardware used: RTX 4060 Laptop GPU (8 GB), 32 GB RAM. Embeddings and fine-tuning run on the GPU; probes run on the CPU. A GPU is needed only to re-run the experiments, not to regenerate the tables.

## Data access (nothing is redistributed)
The scripts expect `data/` (git-ignored) with:
- **COG-BCI**: Zenodo record 7413650 (open access), 29 subjects. Place under `data/cogbci/raw/`.
- **STEW**: IEEE DataPort (Simultaneous Task EEG Workload); **requires an IEEE DataPort login**. Place the raw files under `data/stew/raw/STEW Dataset/`.
- **ds003838**: OpenNeuro (`ds003838`), 65 EEG subjects. Place under `data/ds003838/`.
- **Foundation-model weights** (`data/fm_weights/`): LaBraM, CBraMod, BIOT (`six-datasets-18chs` checkpoint) and REVE-Base with the REVE electrode positions, as named in `scripts/fm_adapter.py` and checked in `reports/phaseD/FM_SPEC_CHECK.md`. The CBraMod checkpoint's sha256 is recorded in `PROTOCOL.md` Sec. 17 (correction). Download them from the model authors' releases (the directory names follow the `braindecode` / `brain-bzh` Hugging Face repositories); respect each model's license.
Preprocessing to the epoch store (`data/epoch_store/`, float32, memory-mapped; built on first use by `scripts/epoch_store.py`) uses `scripts/stage1b_preprocess_faithful.py` (COG-BCI), `scripts/stew_anchor_preprocess.py` (STEW) and `scripts/ds003838_preprocess.py` (ds003838); see `PROTOCOL.md`.

## Regenerate every table, report and figure from the stored results (no data or GPU needed)
Run from the repository root. Each command reads the stored result pickles in `reports/phaseE/` and writes the file named in the second column. (`pe_preE3_audit.py` also reads earlier run logs from git history, so run it inside a clone with full history.)
| Command | Output |
|---|---|
| `$PY scripts/pe_preE3_tables.py` | `reports/phaseE/PRE_E3_tables.md` (T0, F1, F2a, F2b, F2c, F3, T4, F4, T6, T7, T8) |
| `$PY scripts/pe_preE3_audit.py` | `reports/phaseE/PRE_E3_audit.md` (A1 negative controls, A2 retries, A3 CSP fallbacks, A4 compute, A5 pilot) |
| `cat reports/phaseE/pre_e3_head.md reports/phaseE/PRE_E3_tables.md reports/phaseE/PRE_E3_audit.md reports/phaseE/pre_e3_tail.md > reports/phaseE/PRE_E3_REPORT.md` | pre-E3 report |
| `$PY scripts/pe_rebal_report.py` | `reports/phaseE/REBALANCED_control_results.md` |
| `$PY scripts/pe_e3_report.py` | `reports/phaseE/E3_tables.md` (T9, F5, T10, T11, F6, T12, compute) |
| `cat reports/phaseE/e3_head.md reports/phaseE/E3_tables.md reports/phaseE/e3_tail.md > reports/phaseE/E3_REPORT.md` | E3 report |
| `$PY scripts/pe_e3_monitor.py --once` | `reports/phaseE/E3_projection.md` |
| `$PY scripts/pe_secondary_metrics.py` | `reports/phaseE/SECONDARY_METRICS.md` |
| `$PY scripts/pe_sensitivity_report.py` | `reports/phaseE/SENSITIVITY_tables.md` (EOG-proxy and learning-rate sensitivity) |
| `$PY scripts/phase5_figures.py` | `reports/phase5/figures/*.png` |
| `$PY scripts/phase5_results_master.py` | `reports/phase5/RESULTS_MASTER.md` |
The B14 diagnostic (`$PY scripts/pe_b14_diag.py`) additionally needs the epoch store.
Audit sections A2 to A4 of `pe_preE3_audit.py` read run logs that are not published; the stored `reports/phaseE/PRE_E3_audit.md` is the reference.

## Re-run the experiments (needs the data, the weights and a GPU)
Stages in the registered order; each runner is resumable (finished keys are skipped) and writes to `reports/phaseE/`. Thread settings used in the project: `OMP_NUM_THREADS=10 MKL_NUM_THREADS=10 OPENBLAS_NUM_THREADS=10 THREADS=6` for the CPU stages (`scripts/run_pipeline.sh`).
```
bash scripts/launch_e1.sh            # E1 frozen probes (all cells, both inits, 3 seeds)
bash scripts/launch_stage3.sh        # classical views, A1 methods, EEGNet ERM/CORAL/DANN
bash scripts/run_pipeline.sh         # E1b controls, E2 (P3), classical/A1/EEGNet controls, pilot; fails closed on any incomplete stage
bash scripts/launch_rebal.sh         # supplementary rebalanced control (D1, D2)
bash scripts/launch_e3.sh start      # E3: F5 and F6 (GPU), cost monitor, heartbeat; stops at reports/phaseE/E3_STOP
```
Sensitivity analyses (item 20): the EOG-proxy arm `bash scripts/run_eog_proxy_arm.sh` (first `SHARD=0/1 $PY scripts/cogbci_eogproxy_preprocess.py`; writes to `reports/phaseE/eog_proxy/`), the learning-rate grid extension `$PY scripts/pe_e3.py lrsens w reve:pre,reve:rand,cbramod:pre,cbramod:rand,labram:pre,labram:rand,biot:pre,biot:rand` plus `ERM_LRS=1e-4,3e-4,1e-3,3e-3,1e-2,3e-2 PE_OUT=reports/phaseE/lr_sens $PY scripts/pe_eegnet.py wB erm C1,C2`.
Tests: `$PY scripts/fm_adapter_test.py` (adapter and GPU-vs-CPU equivalence), `$PY scripts/pe_ft_test.py` (LoRA wrappers, forward and backward for all four models), `$PY scripts/pe_e0.py` (E0 checks).

## Reproducibility notes
- GPU training uses bf16 autocast and is not bit-reproducible; the stored per-fold results are the reference. One logistic-regression fit is thread-count sensitive (implementation notes item 14).
- No per-epoch predictions were stored; macro-F1 and some balanced-accuracy values therefore cannot be regenerated without re-running (`reports/phaseE/SECONDARY_METRICS.md`).
