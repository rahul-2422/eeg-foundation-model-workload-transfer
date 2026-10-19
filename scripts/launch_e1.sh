#!/bin/bash
# E1 frozen probes: two resumable workers (2-worker cap). A = labram,cbramod ; B = biot,reve. Cells in priority order.
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=10 MKL_NUM_THREADS=10 OPENBLAS_NUM_THREADS=10 THREADS=6
CELLS=C1,C2,D1,D2,C3,C4,S1,S2,S3,S4
nohup .venv/bin/python3 scripts/pe_e1.py wA labram,cbramod $CELLS >> reports/phaseE/e1_wA.log 2>&1 &
nohup .venv/bin/python3 scripts/pe_e1.py wB biot,reve $CELLS >> reports/phaseE/e1_wB.log 2>&1 &
