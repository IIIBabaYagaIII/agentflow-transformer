#!/usr/bin/env bash
# Перезапуск недельных цепочек после отключения света. Готовые ответы не повторяются.
cd "$(dirname "$0")/.." || exit 1
nohup bash tools/e_week_claude.sh > RUNS/E_claude/resume_week.out 2>&1 &
nohup bash tools/e_week_gemma.sh  > RUNS/E/resume_week.out 2>&1 &
echo "$(date '+%d.%m %H:%M:%S') resume_week: запущены обе цепочки" | tee -a RUNS/E/week_chain.log
