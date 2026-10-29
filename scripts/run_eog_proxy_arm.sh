#!/bin/bash
# "Sensitivity: EOG-proxy on COG-BCI" (implementation notes item 20 1 d). Waits for the re-cleaning (261 files), builds a separate epoch store, then reruns C1 and C2 at A0:
# 4 pretrained frozen FM probes (primary setting, seeds 0-2), 3 classical views, EEGNet ERM, and the balanced-flip controls of each. All outputs go to reports/phaseE/eog_proxy/ (PE_OUT); the primary results are untouched.
# Stops (exit 1) on any failure. Usage: bash scripts/run_eog_proxy_arm.sh
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 THREADS=4
export PE_OUT=reports/phaseE/eog_proxy EPOCH_STORE_DIR=data/epoch_store_eogproxy FAITHFUL_DIR_OVERRIDE=data/cogbci/stage1b_eogproxy_2s
PY=.venv/bin/python3; L=$PE_OUT; mkdir -p $L
stamp() { echo "[$(date '+%F %T')] $*" | tee -a $L/arm.log; }
while [ "$(ls data/cogbci/stage1b_eogproxy_2s/*/*.pkl 2>/dev/null | wc -l)" -lt 261 ] || pgrep -f "[c]ogbci_eogproxy_preprocess" >/dev/null; do sleep 30; done
stamp "re-cleaning complete: $(ls data/cogbci/stage1b_eogproxy_2s/*/*.pkl | wc -l) files"
$PY scripts/epoch_store.py T3 T2 >> $L/store.log 2>&1 || { stamp "STOP: store build failed"; exit 1; }
stamp "epoch store built: $(tail -n 2 $L/store.log | tr '\n' ' ')"
E1_PRIM_ONLY=1 INITS=pre $PY scripts/pe_e1.py wA labram,cbramod C1,C2 >> $L/e1_wA.log 2>&1 || { stamp "STOP: e1 wA failed"; exit 1; }
E1_PRIM_ONLY=1 INITS=pre $PY scripts/pe_e1.py wB biot,reve C1,C2 >> $L/e1_wB.log 2>&1 || { stamp "STOP: e1 wB failed"; exit 1; }
$PY scripts/pe_classical.py wA spectral,riem,csp C1,C2 >> $L/classical_wA.log 2>&1 || { stamp "STOP: classical failed"; exit 1; }
$PY scripts/pe_eegnet.py wB erm C1,C2 >> $L/eegnet_wB.log 2>&1 || { stamp "STOP: eegnet failed"; exit 1; }
stamp "main arm runs done; controls next"
$PY scripts/pe_controls.py fm fm:labram,fm:cbramod,fm:biot,fm:reve C1,C2 >> $L/controls_fm.log 2>&1 || { stamp "STOP: fm controls failed"; exit 1; }
$PY scripts/pe_controls.py cls cls:spectral,cls:riem,cls:csp C1,C2 >> $L/controls_cls.log 2>&1 || { stamp "STOP: classical controls failed"; exit 1; }
$PY scripts/pe_controls.py eegnet eegnet:erm C1,C2 >> $L/controls_eegnet.log 2>&1 || { stamp "STOP: eegnet controls failed"; exit 1; }
stamp "EOG-PROXY ARM COMPLETE"
