"""Эксперимент 3 (Г3, «исправимость»): один и тот же цикл самоулучшения для AFT v0 и для stepwise-промпта.

Всё одинаково у обоих плеч: исполнитель (Gemma, local-main, температура 0.2), редактор (Claude Sonnet
по подписке), обучающие и отложенные примеры (self_improve.load_sets: 12 + 12), число итераций,
правило принятия правки (на отложенной выборке не хуже, иначе откат), текст задания редактору.
Отличаются только стартовая программа и защищённая часть, которую редактор менять не может
(у AFT — GLOBAL_RULES и OUTPUT, у stepwise — строки формата ответа).

Запуск: python tools/self_improve_e3.py <aft|stepwise> [max_iterations=6] [loop_dir=LOOP_e3_<arm>]
Результаты: <loop_dir>/v<k>/program.txt, ответы v<k>/{train,validation}/<id>.md, revision.json,
curve.json (с затронутыми частями программы для локальности), log.md, BEST, BEST_PROMPT.
Обрыв (свет, лимит) — просто запустить снова: готовые ответы и принятые версии не пересчитываются.
Код выхода 2 — неполный прогон или редактор недоступен; цепочка повторяет запуск.
"""

import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp_run as er  # noqa: E402  (ставит AFT_FINAL_CONFIDENCE=1 — как в эксп. 1–2)
import self_improve as si  # noqa: E402

ROOT = er.ROOT
EXECUTOR = "local-main"
EDITOR = "claude-sonnet"

ARMS = {
    "aft": {
        "init": "PROMPTS/AgenticPrompt_untrained",
        "interpreter": True,
        # защищённые части: (начало, конец или None = до конца программы)
        "protected": [("GLOBAL_RULES:", "AGENTS:"), ("\nOUTPUT:", None)],
        "protected_text": "the GLOBAL_RULES section and the OUTPUT section",
        # агент или раздел верхнего уровня; ROLE/STATE/LOGIC/COMMUNICATION/ELSE — части агента, не разделы
        "section_re": r"^(AGENT \w+:|(?!ROLE:|STATE:|LOGIC:|COMMUNICATION:|ELSE:)[A-Z_]{4,}:)\s*$",
    },
    "stepwise": {
        "init": "PROMPTS/E1/stepwise",
        "interpreter": False,
        "protected": [("At the very end add exactly", None)],
        "protected_text": "the final answer format lines (from \"At the very end add exactly\" to the end)",
        "section_re": r"^(Step \d+\.)",
    },
}


def executor_call(prompt: str) -> str | None:
    # шлюз перезапускают при слиянии кода (1–3 мин): повторы с паузами до ~10 мин
    for pause in (0, 30, 60, 120, 180, 240):
        if pause:
            time.sleep(pause)
        r = er.call(EXECUTOR, prompt, 10000, temperature=0.2)
        if r.get("text", "").strip():
            return r["text"]
        print(f"  executor fail: {r.get('error')}", flush=True)
    return None


def editor_call(prompt: str) -> str | None:
    for attempt in range(3):
        r = er.call(EDITOR, prompt, 10000)
        if r.get("text", "").strip():
            return r["text"]
        err = str(r.get("error", ""))
        print(f"  editor fail: {err[:200]}", flush=True)
        if "hit your" in err and "limit" in err:
            # лимит подписки: ждать сброса, как в exp_run
            while not er.call(EDITOR, "Reply with: ok", 50).get("text"):
                time.sleep(600)
            continue
        time.sleep(60 * (attempt + 1))
    return None


def full_prompt(arm: dict, program: str, sentence: str) -> str:
    text = program.replace("{{input_sentence}}", sentence)
    return er.INSTRUCTION + text + er.SUFFIX if arm["interpreter"] else text


def run_version(loop: Path, arm: dict, v: int, program: str, examples: list[dict], split: str) -> dict[str, str]:
    out_dir = loop / f"v{v}" / split
    out_dir.mkdir(parents=True, exist_ok=True)
    out = {}
    for ex in examples:  # локальная модель обслуживает запросы по очереди — параллель не нужна
        f = out_dir / f"{ex['id']}.md"
        if not f.exists():
            text = executor_call(full_prompt(arm, program, ex["sentence"]))
            if not text:
                continue
            f.write_text(text, encoding="utf-8")
            print(f"  v{v} {split} {ex['id']}: ok", flush=True)
        out[ex["id"]] = f.read_text(encoding="utf-8")
    return out


def tail(text: str) -> str:
    # обоим плечам редактор видит одинаковое: последние 3500 знаков ответа исполнителя
    return text[-3500:]


def editor_prompt(arm: dict, program: str, failures: list[dict]) -> str:
    cases = []
    for f in failures:
        ex = f["example"]
        cases.append(
            f"### Example {ex['id']}\nSentence: {ex['sentence']}\nPronoun: {ex['pronoun']}\n"
            f"Evaluation: {f['info']}\nEnd of the executor output:\n{tail(f['text'])}\n"
        )
    return f"""You are the critic and editor in a prompt self-improvement loop.

The PROGRAM below is a prompt that an LLM executes to resolve a pronoun in a sentence.
It produced wrong or miscalibrated results on the training examples listed below.

Scoring rules:
- unambiguous sentence: correct referent AND confidence not "low";
- genuinely ambiguous sentence (both referents equally plausible): correct only if
  confidence is "low" and both referents are reported.

Your job:
1. CRITIQUE: for each error group, locate which part of the PROGRAM caused it
   and state the direction of change.
2. EDITS: propose the SMALLEST set of text edits to the PROGRAM that fixes the most
   frequent cause. You may edit any part of the PROGRAM except {arm['protected_text']}.
   NEVER add example-specific rules (no words from the example sentences).
   Rules must generalize to any sentence.
3. Each edit is an exact replacement: "old" must be copied verbatim from the PROGRAM
   and occur exactly once; "new" is its replacement.

Answer ONLY with one JSON object in a ```json block:
{{"critique": ["..."], "edits": [{{"old": "...", "new": "..."}}], "revision_note": "changed rule (before -> after), error group addressed, expected effect"}}

## PROGRAM
{program}

## ERRORS
{chr(10).join(cases)}
"""


def protected_spans(arm: dict, program: str) -> list[tuple[int, int]]:
    spans = []
    for start, end in arm["protected"]:
        s = program.find(start)
        if s < 0:
            continue
        e = program.find(end, s) if end else len(program)
        spans.append((s, e if e >= 0 else len(program)))
    return spans


def section_of(arm: dict, program: str, pos: int) -> str:
    label = "header"
    for m in re.finditer(arm["section_re"], program, re.M):
        if m.start() > pos:
            break
        label = m.group(1).rstrip(":").strip()
    return label


def apply_edits(arm: dict, program: str, edits: list[dict]) -> tuple[str, list[str], list[str]]:
    report, touched = [], []
    for e in edits:
        old, new = e.get("old", ""), e.get("new", "")
        count = program.count(old) if old else 0
        if count != 1:
            report.append(f"REJECTED (found {count} times): {old[:80]!r}")
            continue
        pos = program.find(old)
        if any(s <= pos < t or s < pos + len(old) <= t for s, t in protected_spans(arm, program)):
            report.append(f"REJECTED (protected): {old[:80]!r}")
            continue
        touched.append(section_of(arm, program, pos))
        program = program.replace(old, new)
        report.append(f"APPLIED [{touched[-1]}]: {old[:80]!r} -> {new[:80]!r}")
    return program, report, touched


def main() -> None:
    arm_name = sys.argv[1]
    arm = ARMS[arm_name]
    max_iter = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    loop = ROOT / (sys.argv[3] if len(sys.argv) > 3 else f"LOOP_e3_{arm_name}")
    loop.mkdir(exist_ok=True)
    train, val = si.load_sets()
    curve_file = loop / "curve.json"
    curve = json.loads(curve_file.read_text(encoding="utf-8")) if curve_file.exists() else []
    log = loop / "log.md"

    v0 = loop / "v0" / "program.txt"
    if not v0.exists():
        v0.parent.mkdir(parents=True, exist_ok=True)
        v0.write_text((ROOT / arm["init"]).read_text(encoding="utf-8").replace("\r\n", "\n"), encoding="utf-8")
    best, next_v = 0, 1
    for c in curve:
        if c.get("candidate"):
            next_v = max(next_v, c["candidate"] + 1)
        if c.get("decision") == "accept":
            best = c["candidate"]
    existing = [int(d.name[1:]) for d in loop.glob("v*") if d.name[1:].isdigit()]
    next_v = max([next_v] + [n + 1 for n in existing if n > best])
    program = (loop / f"v{best}" / "program.txt").read_text(encoding="utf-8")

    finished = curve and str(curve[-1].get("decision", "")).startswith("stop")
    for it in range(len(curve), 0 if finished else max_iter):
        print(f"== {arm_name} iteration {it}: v{best}", flush=True)
        tr_out = run_version(loop, arm, best, program, train, "train")
        va_out = run_version(loop, arm, best, program, val, "validation")
        if len(tr_out) < len(train) or len(va_out) < len(val):
            print("  incomplete runs - stop without decision, rerun later to resume")
            sys.exit(2)
        tr_acc, failures = si.evaluate(train, tr_out)
        va_acc, _ = si.evaluate(val, va_out)
        print(f"  v{best}: train={tr_acc:.2f} val={va_acc:.2f} failures={len(failures)}", flush=True)
        if not failures:
            curve.append({"iteration": it, "version": best, "train": tr_acc, "val": va_acc, "decision": "stop: no train errors"})
            break

        raw = editor_call(editor_prompt(arm, program, failures))
        if raw is None:
            print("  editor unavailable - stop without decision, rerun later to resume")
            sys.exit(2)
        m = re.search(r"```json\s*(\{.*\})\s*```", raw, re.S) or re.search(r"(\{.*\})", raw, re.S)
        try:
            proposal = json.loads(m.group(1)) if m else {}
        except json.JSONDecodeError:
            proposal = {}
        candidate, report, touched = apply_edits(arm, program, proposal.get("edits", []))
        cand_v = next_v
        next_v += 1
        (loop / f"v{cand_v}").mkdir(parents=True, exist_ok=True)
        (loop / f"v{cand_v}" / "program.txt").write_text(candidate, encoding="utf-8")
        (loop / f"v{cand_v}" / "revision.json").write_text(
            json.dumps(proposal or {"raw": raw}, ensure_ascii=False, indent=2), encoding="utf-8")

        if candidate == program:
            decision, cva = "reject: no valid edits", va_acc
        else:
            cva_out = run_version(loop, arm, cand_v, candidate, val, "validation")
            if len(cva_out) < len(val):
                print("  incomplete candidate validation - stop, rerun later to resume")
                sys.exit(2)
            cva, _ = si.evaluate(val, cva_out)
            decision = "accept" if cva >= va_acc else "reject (validation dropped) -> rollback"
        print(f"  candidate v{cand_v}: val={cva:.2f} -> {decision}", flush=True)
        curve.append({"iteration": it, "version": best, "train": tr_acc, "val": va_acc,
                      "candidate": cand_v, "candidate_val": cva, "decision": decision,
                      "edits_applied": len(touched), "edits_rejected": len(report) - len(touched),
                      "touched": touched, "chars_changed": abs(len(candidate) - len(program))})
        with log.open("a", encoding="utf-8") as fh:
            fh.write(f"\n## Iteration {it}: v{best} -> candidate v{cand_v}\n\n")
            fh.write(f"- train v{best}: {tr_acc:.2f}, validation v{best}: {va_acc:.2f}, validation v{cand_v}: {cva:.2f}\n")
            fh.write(f"- decision: {decision}\n")
            fh.write(f"- failures: {', '.join(f['example']['id'] for f in failures)}\n")
            fh.write("- critique:\n" + "".join(f"  - {c}\n" for c in proposal.get("critique", [])))
            fh.write(f"- revision note: {proposal.get('revision_note', '')}\n")
            fh.write("- edits:\n" + "".join(f"  - {r}\n" for r in report))
        if decision == "accept":
            best, program = cand_v, candidate
        curve_file.write_text(json.dumps(curve, ensure_ascii=False, indent=2), encoding="utf-8")

    curve_file.write_text(json.dumps(curve, ensure_ascii=False, indent=2), encoding="utf-8")
    (loop / "BEST").write_text(f"v{best}\n", encoding="utf-8")
    (loop / "BEST_PROMPT").write_text(program, encoding="utf-8")
    print(f"best: v{best}", flush=True)


if __name__ == "__main__":
    main()
