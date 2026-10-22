#!/bin/bash
# Supplementary rebalanced control (AMENDMENT_rebalanced_control_2026-10-22.md): D1 and D2, 16 units, 2 workers. Resumable.
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=10 MKL_NUM_THREADS=10 OPENBLAS_NUM_THREADS=10 THREADS=6 REBAL=1
nohup .venv/bin/python3 scripts/pe_controls.py fm fm:labram,fm:cbramod,fm:biot,fm:reve D1,D2 >> reports/phaseE/rebalanced_fm.log 2>&1 &
nohup .venv/bin/python3 scripts/pe_controls.py oth cls:spectral,cls:riem,cls:csp,eegnet:erm D1,D2 >> reports/phaseE/rebalanced_oth.log 2>&1 &
