#!/bin/bash
# REVE T4 per-epoch-z random-init keys (worker 2 exited before reaching them)
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=10 MKL_NUM_THREADS=10 OPENBLAS_NUM_THREADS=10 THREADS=10
TAG=_w3 KEYS="rand:epochz:0,rand:epochz:1" nohup .venv/bin/python3 scripts/gate3p_smoke.py T4 reve > reports/phaseD/gate3p_T4_worker_reve_w3.log 2>&1 &
TAG=_w4 KEYS="rand:epochz:2" nohup .venv/bin/python3 scripts/gate3p_smoke.py T4 reve > reports/phaseD/gate3p_T4_worker_reve_w4.log 2>&1 &
