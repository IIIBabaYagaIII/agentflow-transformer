#!/usr/bin/env bash
# Калибровка на Gemini (кредиты Google): тот же до/после, что calib3c, но интерпретатор — уровень cloud-credits.
# Проверяем, переносится ли «честная уверенность» с локальной Gemma на сильную облачную модель.
cd "$(dirname "$0")/.." || exit 1
export PYTHONIOENCODING=utf-8
export AFT_FINAL_CONFIDENCE=1
LOG=calib_gemini_chain.log
log() { echo "$(date '+%H:%M:%S') $*" >> "$LOG"; }
best=$(python -I -c "import json;c=json.load(open('LOOP_calib3c/curve.json'));a=[x['candidate'] for x in c if x.get('decision')=='accept'];print(a[-1] if a else 0)")
log "start: calib3c v$best on cloud-credits"
for r in 1 2 3; do
  AFT_PROMPT=LOOP_gw/v5/AgenticPrompt python -u tools/run_gateway.py cloud-credits calibgem-before-r$r 10000 calib_test.json winograd_set.json >> calib_gemini_runs.log 2>&1
  AFT_PROMPT=LOOP_calib3c/v$best/AgenticPrompt python -u tools/run_gateway.py cloud-credits calibgem-after-r$r 10000 calib_test.json winograd_set.json >> calib_gemini_runs.log 2>&1
  log "repeat $r done"
done
python -u tools/calib_summary.py calibgem-before calibgem-after >> "$LOG" 2>&1
log "done"
