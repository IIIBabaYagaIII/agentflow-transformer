#!/usr/bin/env bash
# Ночная цепочка Э1/Э2 на локальной Gemma (local-main). Порядок — от дешёвого и важного к дорогому.
# Готовые ответы не перезапускаются, поэтому цепочку можно оборвать и запустить снова.
cd "$(dirname "$0")/.." || exit 1
export PYTHONIOENCODING=utf-8
LOG=RUNS/E/night_chain.log
mkdir -p RUNS/E
log() { echo "$(date '+%d.%m %H:%M:%S') $*" >> "$LOG"; }
E1="winograd_set.json winograd_new.json hard.json calib_test.json e1_new.json"
E2="e2_pairs.json"
run() { log "start $*"; python -u tools/exp_run.py "$@" >> RUNS/E/runs.log 2>&1; log "done $1"; }

# ждём локальную Gemma (Денис включает стек кнопкой deck-up, когда не играет) и шлюз
log "waiting for gemma :8080 and gateway :8765"
until curl -s -m 5 http://127.0.0.1:8080/health >/dev/null && curl -s -m 5 http://127.0.0.1:8765/health >/dev/null; do sleep 60; done
log "stack is up"

run direct local-main 3 $E1
run stepwise local-main 1 $E1
run e2-direct-hint local-main 1 $E2
run e2-wrong-full local-main 1 $E2
run aft2 local-main 1 $E1
run e2-right-full local-main 1 $E2
run e2-wrong-coref local-main 1 $E2
run multiagent local-main 1 $E1
run aft1 local-main 1 $E1
python -u tools/exp_summary.py aft2 >> "$LOG" 2>&1
# Э3 — вымышленный мир: правила во входе противоречат здравому смыслу (16 примеров)
E3="e3_counterfactual.json"
run direct local-main 1 $E3
run stepwise local-main 1 $E3
run aft2 local-main 1 $E3
# Э2б — удаление голов (ручная программа с именованными головами), на парах Э2
run aft2-hand local-main 1 $E2
run abl-no-coref local-main 1 $E2
run abl-no-sem local-main 1 $E2
python -u tools/exp_summary.py aft2 >> "$LOG" 2>&1
log "all done"
