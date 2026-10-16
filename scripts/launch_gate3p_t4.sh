#!/bin/bash
# T4 (ds003838). usage: launch_gate3p_t4.sh <models> <log suffix>
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=10 MKL_NUM_THREADS=10 OPENBLAS_NUM_THREADS=10 THREADS=10
nohup .venv/bin/python3 scripts/gate3p_smoke.py T4 "$1" > "reports/phaseD/gate3p_T4_worker_$2.log" 2>&1 &
