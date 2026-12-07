"""Прогон AgenticPrompt на примерах через Antigravity CLI (agy).

Запуск: python tools/run_examples.py <model> [dataset.json] [id ...]
model: ключ из MODELS (gemini, claude) или полное имя модели agy.
Ответы пишутся в RUNS/<model>/<id>.md. Готовые ответы не перезапускаются.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = {
    "gemini": "gemini-4-neon-medium",
    "claude": "claude-sonnet-5-5-medium",
}
INSTRUCTION = (
    "You are the interpreter of the following AgentFlow-Transformer procedure. "
    "Execute it exactly as written, step by step, for the given input sentence. "
    "Do not use any tools and do not read or write files. "
    "Produce the output sections listed in OUTPUT, in Markdown. "
    "At the very end add one line in the form: FINAL_ANSWER: <pronoun> -> <referent>\n\n"
)
# Хвост промпта: добавляется после программы (пусто, если не включено).
SUFFIX = ""
if os.environ.get("AFT_FINAL_CONFIDENCE"):
    # калибровка (06.12.2026): уверенность отдельной последней строкой, чтобы разбор не брал промежуточную.
    # Только в начале промпта модель это теряет (400 строк программы) — поэтому ещё и в конце.
    INSTRUCTION = INSTRUCTION.replace(
        "<referent>\n\n", "<referent>\nand right after it one more line: FINAL_CONFIDENCE: <high|medium|low>\n\n"
    )
    SUFFIX = (
        "\n\nOUTPUT FORMAT REMINDER (mandatory): the answer must end with exactly these two lines:\n"
        "FINAL_ANSWER: <pronoun> -> <referent>\n"
        "FINAL_CONFIDENCE: <high|medium|low>\n"
        "FINAL_CONFIDENCE is your one final confidence; it overrides any confidence mentioned earlier.\n"
    )


def main() -> None:
    model_key = sys.argv[1]
    model = MODELS.get(model_key, model_key)
    args = sys.argv[2:]
    dataset = next((a for a in args if a.endswith(".json")), "winograd_set.json")
    only = {a for a in args if not a.endswith(".json")}
    prompt_template = (ROOT / "PROMPTS" / "AgenticPrompt").read_text(encoding="utf-8")
    examples = json.loads((ROOT / "EXAMPLES" / dataset).read_text(encoding="utf-8"))
    out_dir = ROOT / "RUNS" / model_key
    out_dir.mkdir(parents=True, exist_ok=True)
    agy = shutil.which("agy")
    if not agy:
        sys.exit("agy not found")
    for ex in examples:
        if only and ex["id"] not in only:
            continue
        out_file = out_dir / f"{ex['id']}.md"
        if out_file.exists():
            print(f"{ex['id']}: skip (exists)")
            continue
        prompt = INSTRUCTION + prompt_template.replace("{{input_sentence}}", ex["sentence"])
        started = time.time()
        # пустая временная папка: исполнитель не видит файлов проекта
        with tempfile.TemporaryDirectory() as clean_dir:
            proc = subprocess.run(
                [agy, "-p", prompt, "--model", model],
                cwd=clean_dir,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=1800,
            )
        elapsed = time.time() - started
        if proc.returncode != 0 or not proc.stdout.strip():
            print(f"{ex['id']}: FAIL rc={proc.returncode} {proc.stderr[-500:]}")
            continue
        out_file.write_text(proc.stdout, encoding="utf-8")
        print(f"{ex['id']}: ok {elapsed:.0f}s {len(proc.stdout)} chars")


if __name__ == "__main__":
    main()
