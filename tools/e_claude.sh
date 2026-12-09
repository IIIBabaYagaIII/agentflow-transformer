#!/usr/bin/env bash
# Э1–Э3 на Claude Sonnet по подписке (claude -p), отдельно от Gemma: RUNS/E_claude.
# Запуск: bash tools/e_claude.sh A   (Э2)   |   bash tools/e_claude.sh B   (Э1 + Э3). Готовые ответы не повторяются.
cd "$(dirname "$0")/.." || exit 1
export PYTHONIOENCODING=utf-8 AFT_E_DIR=E_claude
mkdir -p RUNS/E_claude
LOG=RUNS/E_claude/chain.log
log() { echo "$(date '+%d.%m %H:%M:%S') [$1] ${*:2}" >> "$LOG"; }
T=claude-sonnet
E1="winograd_set.json winograd_new.json hard.json calib_test.json e1_new.json"
E2="e2_pairs.json"; E3="e3_counterfactual.json"
run() { local s=$1; shift; log "$s" "start $*"; python -u tools/exp_run.py "$@" >> "RUNS/E_claude/runs_$s.log" 2>&1; log "$s" "done $1"; }
if [ "$1" = A ]; then
  run A e2-direct-hint $T 1 $E2
  run A e2-wrong-full $T 1 $E2
  run A e2-right-full $T 1 $E2
  run A e2-wrong-coref $T 1 $E2
else
  run B direct $T 1 $E1
  run B aft2 $T 1 $E1
  run B direct $T 1 $E3
  run B aft2 $T 1 $E3
  run B stepwise $T 1 $E3
  run B stepwise $T 1 $E1
  run B multiagent $T 1 $E1
fi
log "$1" "chain done"
