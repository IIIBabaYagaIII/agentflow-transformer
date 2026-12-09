#!/usr/bin/env bash
# Повторы ключевых условий (r2, r3) после основной цепочки e_night.sh — для доверительных интервалов.
# Ждёт строку «all done» в журнале основной цепочки, затем гоняет повторы. Готовые ответы не повторяет.
cd "$(dirname "$0")/.." || exit 1
export PYTHONIOENCODING=utf-8
LOG=RUNS/E/night_chain.log
log() { echo "$(date '+%d.%m %H:%M:%S') [repeat] $*" >> "$LOG"; }
E1="winograd_set.json winograd_new.json hard.json calib_test.json e1_new.json"
E2="e2_pairs.json"
run() { log "start $*"; python -u tools/exp_run.py "$@" >> RUNS/E/runs.log 2>&1; log "done $1"; }

log "waiting for main chain"
until grep -q "^.* all done$" "$LOG" 2>/dev/null; do sleep 300; done
until curl -s -m 5 http://127.0.0.1:8080/health >/dev/null && curl -s -m 5 http://127.0.0.1:8765/health >/dev/null; do sleep 60; done

run e2-direct-hint local-main 3 $E2
run e2-wrong-full local-main 3 $E2
run e2-wrong-coref local-main 3 $E2
run aft2 local-main 3 $E1
python -u tools/exp_summary.py aft2 >> "$LOG" 2>&1
log "repeats done"
