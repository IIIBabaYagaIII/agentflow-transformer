#!/usr/bin/env bash
# Эксп. 3 (Г3): два цикла самоулучшения на каждом плече (AFT v0, stepwise), затем проверка
# лучших программ и стартовых точек на отложенных наборах, 3 повтора. Исполнитель — Gemma.
# Ждёт, пока недельная цепочка Gemma (e_week_gemma.sh) закончит: Gemma обслуживает по очереди.
# После обрыва — просто запустить снова: готовое не пересчитывается.
cd "$(dirname "$0")/.." || exit 1
export PYTHONIOENCODING=utf-8
LOG=RUNS/E/e3_chain.log
mkdir -p RUNS/E
log() { echo "$(date '+%d.%m %H:%M:%S') [e3] $*" >> "$LOG"; }

until grep -q "all done" RUNS/E/week_chain.log 2>/dev/null; do sleep 300; done
until curl -s -o /dev/null -m 10 localhost:8080/health && curl -s -o /dev/null -m 10 localhost:8765/health; do sleep 60; done

loop() {  # loop <arm> <dir>: повторять, пока цикл не закончится (код 2 = обрыв, продолжить)
  for try in 1 2 3 4 5 6; do
    log "start loop $1 $2 (try $try)"
    python -u tools/self_improve_e3.py "$1" 6 "$2" >> "RUNS/E/e3_loops.log" 2>&1
    rc=$?
    log "loop $2 rc=$rc"
    [ $rc -eq 0 ] && return 0
    sleep 600
  done
}

loop stepwise LOOP_e3_step_1
loop aft LOOP_e3_aft_1
loop stepwise LOOP_e3_step_2
loop aft LOOP_e3_aft_2
log "loops done"

TEST="e1_new.json winograd_set.json calib_test.json"   # примеров цикла (winograd_new, ambiguous, hard) тут нет
for c in stepwise e3-step-1 e3-step-2 aft2-v0 e3-aft-1 e3-aft-2; do
  log "start test $c"
  python -u tools/exp_run.py "$c" local-main 3 $TEST >> RUNS/E/e3_test.log 2>&1
  log "done test $c"
done
log "all done"
