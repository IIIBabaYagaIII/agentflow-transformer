#!/usr/bin/env bash
# Неделя 11–17.12, Gemma (local-main): эксп. 1 (подмена шага в CoT/мультиагенте) и эксп. 2 (повторы с разбросом).
# Ответы пишутся рядом с прежними (RUNS/E), готовые не повторяются — цепочку можно обрывать и запускать снова.
cd "$(dirname "$0")/.." || exit 1
export PYTHONIOENCODING=utf-8
LOG=RUNS/E/week_chain.log
log() { echo "$(date '+%d.%m %H:%M:%S') [gemma] $*" >> "$LOG"; }
E1="winograd_set.json winograd_new.json hard.json calib_test.json e1_new.json"
E2="e2_pairs.json"
run() { log "start $*"; python -u tools/exp_run.py "$@" >> RUNS/E/runs.log 2>&1; log "done $1"; }

until curl -s -m 5 http://127.0.0.1:8080/health >/dev/null && curl -s -m 5 http://127.0.0.1:8765/health >/dev/null; do sleep 60; done
# эксп. 1 — верность объяснения
run e2s-wrong local-main 3 $E2
run e2s-right local-main 1 $E2
run e2m-wrong local-main 3 $E2
run e2m-right local-main 1 $E2
run e2-direct-hint-right local-main 1 $E2
log "exp1 done"
# эксп. 2 — разброс и обнаружение ошибок
run direct-t7 local-main 5 $E1
run multiagent-t7 local-main 5 $E1
run stepwise-t7 local-main 5 $E1
run aft2 local-main 5 $E1
log "exp2 runs done"
python -u tools/exp_summary.py aft2 >> "$LOG" 2>&1
log "all done"
