"""Цикл самоулучшения AgenticPrompt (по PROMPTS/SelfImprovingPrompt).

executor  — модель-исполнитель прогоняет текущую версию промпта (agy, Gemini Neon);
evaluator — этот скрипт: точность + калибровка уверенности;
critic + prompt_editor — модель Gemini Carbon: разбирает ошибки и предлагает
                         минимальные правки промпта (не результатов);
validator — этот скрипт: новая версия принимается, только если на отложенной
            выборке не хуже; иначе откат.
Глобальные правила (GLOBAL_RULES) правке не подлежат: их меняет только якорь (человек).

Запуск: python tools/self_improve.py [max_iterations] [init_prompt] [loop_dir]
Результаты: LOOP/ (версии промпта, прогоны, заметки о правках, кривая обучения).
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_examples import INSTRUCTION, SUFFIX  # noqa: E402
from evaluate import parse  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LOOP = ROOT / (sys.argv[3] if len(sys.argv) > 3 else "LOOP")
INIT_PROMPT = ROOT / (sys.argv[2] if len(sys.argv) > 2 else "PROMPTS/AgenticPrompt")
EXECUTOR_MODEL = "gemini-4-neon-medium"
EDITOR_MODEL = "gemini-4-carbon-medium"
PARALLEL = 4
AGY = shutil.which("agy")


def load_sets() -> tuple[list[dict], list[dict]]:
    new = json.loads((ROOT / "EXAMPLES" / "winograd_new.json").read_text(encoding="utf-8"))
    amb = json.loads((ROOT / "EXAMPLES" / "ambiguous.json").read_text(encoding="utf-8"))
    hard_f = ROOT / "EXAMPLES" / "hard.json"
    hard = json.loads(hard_f.read_text(encoding="utf-8")) if hard_f.exists() else []
    pool = new + amb + hard
    return [e for e in pool if e["split"] == "train"], [e for e in pool if e["split"] == "validation"]


def agy_call(prompt: str, model: str, timeout: int = 1800) -> str | None:
    with tempfile.TemporaryDirectory() as clean_dir:
        proc = subprocess.run(
            [AGY, "-p", prompt, "--model", model],
            cwd=clean_dir, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout,
        )
    if proc.returncode != 0 or not proc.stdout.strip():
        print(f"  agy fail rc={proc.returncode}: {proc.stderr[-300:]}")
        return None
    return proc.stdout


def run_version(version: int, prompt: str, examples: list[dict], split: str) -> dict[str, str]:
    out_dir = LOOP / f"v{version}" / split
    out_dir.mkdir(parents=True, exist_ok=True)

    def one(ex: dict) -> tuple[str, str | None]:
        f = out_dir / f"{ex['id']}.md"
        if f.exists():
            return ex["id"], f.read_text(encoding="utf-8")
        text = agy_call(INSTRUCTION + prompt.replace("{{input_sentence}}", ex["sentence"]) + SUFFIX, EXECUTOR_MODEL)
        if text:
            f.write_text(text, encoding="utf-8")
        return ex["id"], text

    with ThreadPoolExecutor(PARALLEL) as pool:
        results = dict(pool.map(one, examples))
    return {k: v for k, v in results.items() if v}


def score(ex: dict, text: str) -> tuple[int, str]:
    r = parse(text)
    answer = r["answer"] or ""
    conf = r["confidence"]
    if ex.get("ambiguous"):
        both = sum(any(c in answer for c in [cand]) for cand in ex["candidates"]) >= 2
        ok = conf == "low" or "ambig" in answer or "неоднознач" in answer or both
        return int(ok), f"answer={answer!r} confidence={conf} (gold: AMBIGUOUS -> expected low confidence / both referents)"
    golds = [g.lower() for g in ex.get("gold_any", [ex["gold"]])]
    right = any(g in answer for g in golds)
    ok = right and conf != "low"
    return int(ok), f"answer={answer!r} confidence={conf} (gold: {ex['gold']})"


def evaluate(examples: list[dict], outputs: dict[str, str]) -> tuple[float, list[dict]]:
    failures, total = [], 0
    for ex in examples:
        text = outputs.get(ex["id"])
        if text is None:
            continue
        ok, info = score(ex, text)
        total += ok
        if not ok:
            failures.append({"example": ex, "info": info, "text": text})
    n = sum(1 for ex in examples if ex["id"] in outputs)
    return (total / n if n else 0.0), failures


def result_section(text: str) -> str:
    idx = max(text.rfind("RESULT"), 0)
    return text[idx: idx + 3500]


def editor_prompt(prompt: str, failures: list[dict]) -> str:
    cases = []
    for f in failures:
        ex = f["example"]
        cases.append(
            f"### Example {ex['id']}\nSentence: {ex['sentence']}\nPronoun: {ex['pronoun']}\n"
            f"Evaluation: {f['info']}\nExecutor RESULT section:\n{result_section(f['text'])}\n"
        )
    return f"""You are the critic and prompt_editor of an AgentFlow self-improvement loop.

The PROGRAM below is a no-code Transformer procedure executed by an LLM.
It produced wrong or miscalibrated results on the training examples listed below.

Scoring rules:
- unambiguous sentence: correct referent AND confidence not "low";
- genuinely ambiguous sentence (both referents equally plausible): correct only if
  confidence is "low" and both referents are reported.

Your job:
1. CRITIQUE: for each error group, locate which rule of the PROGRAM caused it
   (which agent, which step) and state the direction of change.
2. EDITS: propose the SMALLEST set of text edits to the PROGRAM that fixes the most
   frequent cause. Edit only head policies, ffn, normalizer or output_head logic.
   NEVER edit the GLOBAL_RULES section (only the human anchor may change it).
   NEVER add example-specific rules (no words from the example sentences).
   Rules must generalize to any sentence.
3. Each edit is an exact replacement: "old" must be copied verbatim from the PROGRAM
   and occur exactly once; "new" is its replacement.

Answer ONLY with one JSON object in a ```json block:
{{"critique": ["..."], "edits": [{{"old": "...", "new": "..."}}], "revision_note": "changed rule (before -> after), error group addressed, expected effect"}}

## PROGRAM
{prompt}

## ERRORS
{chr(10).join(cases)}
"""


def apply_edits(prompt: str, edits: list[dict]) -> tuple[str, list[str]]:
    report = []
    g_start = prompt.find("GLOBAL_RULES:")
    g_end = prompt.find("AGENTS:", g_start)
    for e in edits:
        old, new = e.get("old", ""), e.get("new", "")
        count = prompt.count(old) if old else 0
        if count != 1:
            report.append(f"REJECTED (found {count} times): {old[:80]!r}")
            continue
        pos = prompt.find(old)
        if g_start <= pos < g_end:
            report.append(f"REJECTED (GLOBAL_RULES is anchor-only): {old[:80]!r}")
            continue
        prompt = prompt.replace(old, new)
        report.append(f"APPLIED: {old[:80]!r} -> {new[:80]!r}")
    return prompt, report


def main() -> None:
    max_iter = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    LOOP.mkdir(exist_ok=True)
    train, val = load_sets()
    curve_file = LOOP / "curve.json"
    curve = json.loads(curve_file.read_text(encoding="utf-8")) if curve_file.exists() else []
    log = LOOP / "log.md"

    version = 0
    prompt_file = LOOP / "v0" / "AgenticPrompt"
    prompt_file.parent.mkdir(parents=True, exist_ok=True)
    if not prompt_file.exists():
        prompt_file.write_text(INIT_PROMPT.read_text(encoding="utf-8"), encoding="utf-8")
        # готовые прогоны v0 на новых схемах переиспользуем (только для исходной программы)
        for split, exs in (("train", train), ("validation", val)):
            d = LOOP / "v0" / split
            d.mkdir(parents=True, exist_ok=True)
            # при AFT_FINAL_CONFIDENCE формат ответа другой: старые ответы (это ответы Gemini) не годятся
            reuse = INIT_PROMPT.name == "AgenticPrompt" and not os.environ.get("AFT_FINAL_CONFIDENCE")
            for ex in (exs if reuse else []):
                src = ROOT / "RUNS" / "gemini" / f"{ex['id']}.md"
                if src.exists() and not (d / src.name).exists():
                    shutil.copy(src, d / src.name)
    # продолжение с места остановки: последняя принятая версия из curve.json
    best = 0
    next_v = 1
    for c in curve:
        if c.get("candidate"):
            next_v = max(next_v, c["candidate"] + 1)
        if c.get("decision") == "accept":
            best = c["candidate"]
    # номера версий не переиспользуем: папка брошенного кандидата могла остаться
    existing = [int(d.name[1:]) for d in LOOP.glob("v*") if d.name[1:].isdigit()]
    next_v = max([next_v] + [n + 1 for n in existing if n > best])
    if curve and str(curve[-1].get("decision", "")).startswith("stop"):
        print("loop already finished")
        return
    prompt = (LOOP / f"v{best}" / "AgenticPrompt").read_text(encoding="utf-8")

    for it in range(len(curve), max_iter):
        print(f"== iteration {it}: v{best}")
        tr_out = run_version(best, prompt, train, "train")
        va_out = run_version(best, prompt, val, "validation")
        if len(tr_out) < len(train) or len(va_out) < len(val):
            print("  incomplete runs (quota?) - stop without decision, rerun later to resume")
            sys.exit(2)
        tr_acc, failures = evaluate(train, tr_out)
        va_acc, _ = evaluate(val, va_out)
        print(f"  v{best}: train={tr_acc:.2f} val={va_acc:.2f} failures={len(failures)}")
        if not failures:
            curve.append({"iteration": it, "version": best, "train": tr_acc, "val": va_acc, "decision": "stop: no train errors"})
            break

        raw = agy_call(editor_prompt(prompt, failures), EDITOR_MODEL)
        m = re.search(r"```json\s*(\{.*\})\s*```", raw or "", re.S) or re.search(r"(\{.*\})", raw or "", re.S)
        if not m:
            if raw is None:
                # редактор не ответил (шлюз недоступен): не решение, а сбой — код 2, цепочка повторит цикл
                print("  editor unavailable - stop without decision, rerun later to resume")
                sys.exit(2)
            print("  editor gave no JSON; stop")
            break
        try:
            proposal = json.loads(m.group(1))
        except json.JSONDecodeError as exc:
            print(f"  bad JSON: {exc}; stop")
            break
        candidate, report = apply_edits(prompt, proposal.get("edits", []))
        cand_v = next_v
        next_v += 1
        (LOOP / f"v{cand_v}").mkdir(parents=True, exist_ok=True)
        (LOOP / f"v{cand_v}" / "AgenticPrompt").write_text(candidate, encoding="utf-8")
        (LOOP / f"v{cand_v}" / "revision.json").write_text(json.dumps(proposal, ensure_ascii=False, indent=2), encoding="utf-8")

        if candidate == prompt:
            decision = "reject: no valid edits"
            cva = va_acc
        else:
            cva_out = run_version(cand_v, candidate, val, "validation")
            if len(cva_out) < len(val):
                print("  incomplete candidate validation (quota?) - stop, rerun later to resume")
                sys.exit(2)
            cva, _ = evaluate(val, cva_out)
            decision = "accept" if cva >= va_acc else "reject (validation dropped) -> rollback"
        print(f"  candidate v{cand_v}: val={cva:.2f} -> {decision}")
        curve.append({"iteration": it, "version": best, "train": tr_acc, "val": va_acc,
                      "candidate": cand_v, "candidate_val": cva, "decision": decision})
        with log.open("a", encoding="utf-8") as fh:
            fh.write(f"\n## Iteration {it}: v{best} -> candidate v{cand_v}\n\n")
            fh.write(f"- train v{best}: {tr_acc:.2f}, validation v{best}: {va_acc:.2f}, validation v{cand_v}: {cva:.2f}\n")
            fh.write(f"- decision: {decision}\n")
            fh.write(f"- failures: {', '.join(f['example']['id'] for f in failures)}\n")
            fh.write("- critique:\n" + "".join(f"  - {c}\n" for c in proposal.get("critique", [])))
            fh.write(f"- revision note: {proposal.get('revision_note', '')}\n")
            fh.write("- edits:\n" + "".join(f"  - {r}\n" for r in report))
        if decision == "accept":
            best, prompt = cand_v, candidate
        curve_file.write_text(json.dumps(curve, ensure_ascii=False, indent=2), encoding="utf-8")

    curve_file.write_text(json.dumps(curve, ensure_ascii=False, indent=2), encoding="utf-8")
    (LOOP / "BEST").write_text(f"v{best}\n", encoding="utf-8")
    print(f"best: v{best}")


if __name__ == "__main__":
    main()
