#!/usr/bin/env bash
# Неделя 11–17.12, Claude Sonnet по подписке Дениса: эксп. 1 и дешёвая часть эксп. 2.
# Дорогие повторы AFT на Claude (aft2 r2..r5) — у Никиты (NOTES/nikita-howto.md).
cd "$(dirname "$0")/.." || exit 1
export PYTHONIOENCODING=utf-8 AFT_E_DIR=E_claude
LOG=RUNS/E_claude/week_chain.log
log() { echo "$(date '+%d.%m %H:%M:%S') [claude] $*" >> "$LOG"; }
E1="winograd_set.json winograd_new.json hard.json calib_test.json e1_new.json"
E2="e2_pairs.json"
run() { log "start $*"; python -u tools/exp_run.py "$@" >> RUNS/E_claude/runs_week.log 2>&1; log "done $1"; }

run e2s-wrong claude-sonnet 1 $E2
run e2m-wrong claude-sonnet 1 $E2
run e2s-right claude-sonnet 1 $E2
run e2m-right claude-sonnet 1 $E2
run e2-direct-hint-right claude-sonnet 1 $E2
log "exp1 done"
run direct-t7 claude-sonnet 5 $E1
run multiagent-t7 claude-sonnet 5 $E1
run stepwise-t7 claude-sonnet 5 $E1
log "all done"
