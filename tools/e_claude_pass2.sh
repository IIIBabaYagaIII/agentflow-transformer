#!/usr/bin/env bash
# Ждёт конца обеих цепочек Claude (A и B), затем второй проход — догоняет примеры, пропущенные из-за лимита.
cd "$(dirname "$0")/.." || exit 1
LOG=RUNS/E_claude/chain.log
until grep -q "\[A\] chain done" "$LOG" && grep -q "\[B\] chain done" "$LOG"; do sleep 300; done
echo "$(date '+%d.%m %H:%M:%S') [pass2] start" >> "$LOG"
bash tools/e_claude.sh A & bash tools/e_claude.sh B & wait
export PYTHONIOENCODING=utf-8 AFT_E_DIR=E_claude
python -u tools/exp_summary.py aft2 >> "$LOG" 2>&1
echo "$(date '+%d.%m %H:%M:%S') [pass2] done" >> "$LOG"
