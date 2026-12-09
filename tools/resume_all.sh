#!/usr/bin/env bash
# Перезапуск всех цепочек после отключения света. Готовые ответы не повторяются.
cd "$(dirname "$0")/.." || exit 1
mkdir -p RUNS/E_claude
nohup bash tools/e_night.sh      > RUNS/E/resume_night.out 2>&1 &
nohup bash tools/e_repeat.sh     > RUNS/E/resume_repeat.out 2>&1 &
nohup bash tools/e_claude.sh A   > RUNS/E_claude/resume_A.out 2>&1 &
nohup bash tools/e_claude.sh B   > RUNS/E_claude/resume_B.out 2>&1 &
nohup bash tools/e_claude_pass2.sh > RUNS/E_claude/resume_pass2.out 2>&1 &
echo "$(date '+%d.%m %H:%M:%S') resume_all: запущены все цепочки" | tee -a RUNS/E/night_chain.log
