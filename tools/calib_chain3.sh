#!/usr/bin/env bash
# Калибровка, раунд 3 (06.12.2026): строка FINAL_CONFIDENCE, правило «трасса — гипотеза», по 3 повтора до/после.
cd "$(dirname "$0")/.." || exit 1
export PYTHONIOENCODING=utf-8
export AFT_FINAL_CONFIDENCE=1
LOG=calib3c_chain.log
log() { echo "$(date '+%H:%M:%S') $*" >> "$LOG"; }
gw_up() { python -I -c "import socket;socket.create_connection(('127.0.0.1',8765),3)" 2>/dev/null; }
for i in $(seq 1 60); do gw_up && break; log "gateway down, wait 1 min"; sleep 60; done
log "start: loop from LOOP_gw/v5"
for attempt in 1 2 3; do
  python -u tools/self_improve_calib.py 6 LOOP_gw/v5/AgenticPrompt LOOP_calib3c >> LOOP_calib3c_run.log 2>&1
  rc=$?; log "loop attempt $attempt rc=$rc"
  [ "$rc" -ne 2 ] && break
  sleep 300
done
best=$(python -I -c "import json;c=json.load(open('LOOP_calib3c/curve.json'));a=[x['candidate'] for x in c if x.get('decision')=='accept'];print(a[-1] if a else 0)")
log "best calib version v$best"
for r in 1 2 3; do
  AFT_PROMPT=LOOP_gw/v5/AgenticPrompt python -u tools/run_gateway.py local-main calib3c-before-r$r 10000 calib_test.json winograd_set.json >> calib3c_runs.log 2>&1
  AFT_PROMPT=LOOP_calib3c/v$best/AgenticPrompt python -u tools/run_gateway.py local-main calib3c-after-r$r 10000 calib_test.json winograd_set.json >> calib3c_runs.log 2>&1
  log "repeat $r done"
done
python -u tools/calib_summary.py calib3c-before calib3c-after >> "$LOG" 2>&1
log "done"
