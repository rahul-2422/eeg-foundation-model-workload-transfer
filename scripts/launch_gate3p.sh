#!/bin/bash
# Two resumable Gate 3P workers (global 2-worker cap): A = labram,cbramod,biot ; B = reve. Safe to kill and relaunch.
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=10 MKL_NUM_THREADS=10 OPENBLAS_NUM_THREADS=10 THREADS=10
nohup .venv/bin/python3 scripts/gate3p_smoke.py T3,T2,T1 labram,cbramod,biot > reports/phaseD/gate3p_workerA.log 2>&1 &
nohup .venv/bin/python3 scripts/gate3p_smoke.py T3,T2,T1 reve > reports/phaseD/gate3p_workerB.log 2>&1 &
