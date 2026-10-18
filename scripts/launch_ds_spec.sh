#!/bin/bash
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=10 MKL_NUM_THREADS=10 OPENBLAS_NUM_THREADS=10
SHARD=0/2 nohup .venv/bin/python3 scripts/ds003838_preprocess.py --spec > data/ds003838/spec_shard0.log 2>&1 &
SHARD=1/2 nohup .venv/bin/python3 scripts/ds003838_preprocess.py --spec > data/ds003838/spec_shard1.log 2>&1 &
