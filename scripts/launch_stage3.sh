#!/bin/bash
# Stage after E1: classical views + A1 methods (worker A) and EEGNet ERM/CORAL/DANN (worker B). Resumable; 2-worker cap.
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=10 MKL_NUM_THREADS=10 OPENBLAS_NUM_THREADS=10 THREADS=6
CELLS=C1,C2,D1,D2,C3,C4,S1,S2,S3,S4
nohup .venv/bin/python3 scripts/pe_classical.py wA spectral,riem,csp,ea_riem,ea_csp,recenter_riem,ea_labram,ea_cbramod,ea_biot,ea_reve $CELLS >> reports/phaseE/classical_wA.log 2>&1 &
nohup .venv/bin/python3 scripts/pe_eegnet.py wB erm,coral,dann $CELLS >> reports/phaseE/eegnet_wB.log 2>&1 &
