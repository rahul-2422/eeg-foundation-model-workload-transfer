#!/bin/bash
# Unattended Phase E pipeline after E1: stage 3 -> controls(FM) + P3 -> controls(other) -> pilot + exploratory. Stops (exit 1) if a stage is incomplete or any fit failed to converge.
# Respects the 2-worker cap. Stop before E3. Resumable: rerun to continue (finished results are skipped).
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=10 MKL_NUM_THREADS=10 OPENBLAS_NUM_THREADS=10 THREADS=6
PY=.venv/bin/python3; CELLS=C1,C2,D1,D2,C3,C4,S1,S2,S3,S4; L=reports/phaseE
stamp() { echo "[$(date '+%F %T')] $*" | tee -a $L/pipeline.log; }
need() { $PY scripts/pe_check_complete.py $1 | tee -a $L/pipeline.log; [ ${PIPESTATUS[0]} -eq 0 ] || { stamp "STOP: stage $1 incomplete or non-converged; not continuing"; exit 1; }; }
while pgrep -f "scripts/pe_e1.py" >/dev/null; do sleep 60; done; need e1
while pgrep -f "scripts/pe_classical.py|scripts/pe_eegnet.py" >/dev/null; do sleep 60; done
stamp "stage 3: classical + A1 (A) || EEGNet ERM/CORAL/DANN (B)"
$PY scripts/pe_classical.py wA spectral,riem,csp,ea_riem,ea_csp,recenter_riem,ea_labram,ea_cbramod,ea_biot,ea_reve $CELLS >> $L/classical_wA.log 2>&1 & P1=$!
$PY scripts/pe_eegnet.py wB erm,coral,dann $CELLS >> $L/eegnet_wB.log 2>&1 & P2=$!
wait $P1; wait $P2; need classical; need eegnet
stamp "stage 4: E1b controls for the FMs (A) || E2 P3 label efficiency (B)"
$PY scripts/pe_controls.py fm fm:labram,fm:cbramod,fm:biot,fm:reve $CELLS >> $L/controls_fm.log 2>&1 & P1=$!
$PY scripts/pe_p3.py wB labram,cbramod,biot,reve C2,C3,D1 >> $L/p3_wB.log 2>&1 & P2=$!
wait $P1; wait $P2; need controls_fm; need p3
stamp "stage 5: controls for classical/A1 (A) || EEGNet/CORAL/DANN (B)"
$PY scripts/pe_controls.py cls cls:spectral,cls:riem,cls:csp,cls:ea_riem,cls:ea_csp,cls:recenter_riem,cls:ea_labram,cls:ea_cbramod,cls:ea_biot,cls:ea_reve $CELLS >> $L/controls_cls.log 2>&1 & P1=$!
$PY scripts/pe_controls.py eegnet eegnet:erm,eegnet:coral,eegnet:dann $CELLS >> $L/controls_eegnet.log 2>&1 & P2=$!
wait $P1; wait $P2; need controls_other
stamp "stage 6: E3/F6 GPU fine-tuning pilot, then the exploratory midline check (workers idle)"
rm -f $L/E3_pilot.md
$PY scripts/pe_ft_pilot.py >> $L/pilot.log 2>&1
[ "$(grep -c '^| \(labram\|cbramod\|biot\|reve\) | \(lora\|full\) |' $L/E3_pilot.md 2>/dev/null)" = 8 ] || { stamp "STOP: pilot did not produce the expected 8 rows in E3_pilot.md (see pilot.log); not complete"; exit 1; }
$PY scripts/ds003838_midline_check.py >> $L/midline_check.log 2>&1 || { stamp "STOP: midline check failed (see midline_check.log); not complete"; exit 1; }
stamp "PIPELINE COMPLETE: stop before E3"
