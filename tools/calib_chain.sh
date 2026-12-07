#!/usr/bin/env bash
# Эксперимент Б (06.12.2026): учим программу честной уверенности и сравниваем «до / после» на отложенных наборах.
cd "$(dirname "$0")/.." || exit 1
export PYTHONIOENCODING=utf-8
LOG=calib_chain.log
log() { echo "$(date '+%H:%M:%S') $*" >> "$LOG"; }
gw_up() { python -I -c "import socket;socket.create_connection(('127.0.0.1',8765),3)" 2>/dev/null; }
for i in $(seq 1 60); do gw_up && break; log "gateway down, wait 1 min"; sleep 60; done
log "start: loop from LOOP_gw/v5"
for attempt in 1 2 3; do
  python -u tools/self_improve_calib.py 6 LOOP_gw/v5/AgenticPrompt LOOP_calib2 >> LOOP_calib2_run.log 2>&1
  rc=$?; log "loop attempt $attempt rc=$rc"
  [ "$rc" -ne 2 ] && break
  sleep 300
done
best=$(python -I -c "import json;c=json.load(open('LOOP_calib2/curve.json'));a=[x['candidate'] for x in c if x.get('decision')=='accept'];print(a[-1] if a else 0)")
log "best calib version v$best"
AFT_PROMPT=LOOP_gw/v5/AgenticPrompt python -u tools/run_gateway.py local-main calib-before 10000 calib_test.json winograd_set.json >> calib_runs.log 2>&1
AFT_PROMPT=LOOP_calib2/v$best/AgenticPrompt python -u tools/run_gateway.py local-main calib-after 10000 calib_test.json winograd_set.json >> calib_runs.log 2>&1
log "test runs done"
python -u tools/calib_eval.py calib-before calib-after >> "$LOG" 2>&1
log "done"
