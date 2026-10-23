#!/bin/bash
# E3 (item 17): two GPU workers (the standing 2-worker cap), cost monitor and heartbeat. Each worker runs F5 then F6 for its (model, init) blocks in order. Resumable; stops at reports/phaseE/E3_STOP.
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 THREADS=4
PY=.venv/bin/python3; L=reports/phaseE
run() { tag=$1; shift; for b in "$@"; do $PY scripts/pe_e3.py f5 $tag $b >> $L/e3_f5_$tag.log 2>&1 || exit 1; $PY scripts/pe_e3.py f6 $tag $b >> $L/e3_f6_$tag.log 2>&1 || exit 1; done; }
case "$1" in
  A) run wA reve:pre reve:rand biot:pre biot:rand ;;
  B) run wB cbramod:pre cbramod:rand labram:pre labram:rand ;;
  monitor) $PY scripts/pe_e3_monitor.py >> $L/e3_monitor.log 2>&1 ;;
  *) nohup setsid bash scripts/launch_e3.sh A > /dev/null 2>&1 &
     nohup setsid bash scripts/launch_e3.sh B > /dev/null 2>&1 &
     nohup setsid bash scripts/launch_e3.sh monitor > /dev/null 2>&1 &
     nohup setsid bash scripts/pe_status.sh > /dev/null 2>&1 & ;;
esac
