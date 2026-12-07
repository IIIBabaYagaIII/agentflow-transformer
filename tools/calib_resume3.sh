#!/usr/bin/env bash
# Дозапуск раунда calib3c после паузы 07.12.2026: только третий повтор (готовые примеры пропускаются) и сводка.
# Цикл улучшения не повторяется: он закончился 06.12 в 18:43, лучшая версия v0.
set -u
cd "$(dirname "$0")/.."
export AFT_FINAL_CONFIDENCE=1
LOG=calib3c_chain.log
log() { echo "$(date +%H:%M:%S) $*" >> "$LOG"; }
log "resume: repeat 3"
AFT_PROMPT=LOOP_gw/v5/AgenticPrompt python -u tools/run_gateway.py local-main calib3c-before-r3 10000 calib_test.json winograd_set.json >> calib3c_runs.log 2>&1
AFT_PROMPT=LOOP_calib3c/v0/AgenticPrompt python -u tools/run_gateway.py local-main calib3c-after-r3 10000 calib_test.json winograd_set.json >> calib3c_runs.log 2>&1
log "repeat 3 done"
python -u tools/calib_summary.py calib3c-before calib3c-after >> "$LOG" 2>&1
log "done"
