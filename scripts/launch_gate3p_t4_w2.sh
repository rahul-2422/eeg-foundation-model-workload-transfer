#!/bin/bash
# second REVE worker on T4 (keys disjoint from worker 1's remaining keys; worker 1 is stopped after it finishes rand:native:0)
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=10 MKL_NUM_THREADS=10 OPENBLAS_NUM_THREADS=10 THREADS=10
TAG=_w2 KEYS="rand:native:2,rand:native:1,rand:epochz:2,rand:epochz:1,rand:epochz:0" nohup .venv/bin/python3 scripts/gate3p_smoke.py T4 reve > reports/phaseD/gate3p_T4_worker_reve_w2.log 2>&1 &
