#!/bin/bash
# Heartbeat: every 5 minutes append one status line per running Phase E process (CPU seconds consumed, RSS, results saved) to reports/phaseE/status.log
cd "$(dirname "$0")/.."
while true; do
  for p in $(pgrep -f "scripts/pe_(e1|classical|eegnet|controls|p3)\.py|scripts/run_pipeline.sh|scripts/pe_ft_pilot.py|scripts/ds003838_midline"); do
    echo "$(date '+%F %T') pid $p $(ps -o etimes=,cputime=,rss= -p $p | awk '{printf "elapsed %ds cpu %s rss %dMB",$1,$2,$3/1024}') $(ps -o args= -p $p | cut -c1-70)"
  done >> reports/phaseE/status.log
  echo "$(date '+%F %T') saved results: e1_wA $(.venv/bin/python3 -c "import pickle;print(len(pickle.load(open('reports/phaseE/e1_wA.pkl','rb'))))" 2>/dev/null) | e1_wB $(.venv/bin/python3 -c "import pickle;print(len(pickle.load(open('reports/phaseE/e1_wB.pkl','rb'))))" 2>/dev/null) | classical $(.venv/bin/python3 -c "import pickle;print(len(pickle.load(open('reports/phaseE/classical_wA.pkl','rb'))))" 2>/dev/null) | eegnet $(.venv/bin/python3 -c "import pickle;print(len(pickle.load(open('reports/phaseE/eegnet_wB.pkl','rb'))))" 2>/dev/null)" >> reports/phaseE/status.log
  sleep 300
done
