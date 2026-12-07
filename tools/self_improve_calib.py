"""Цикл самоулучшения с целью «честная уверенность» (калибровка), модели — через локальный шлюз моделей.

Запуск: python tools/self_improve_calib.py [max_iterations] [init_prompt] [loop_dir]
Исполнитель — локальная Gemma (local-main), редактор — gemini-flash (cloud-credits), как в self_improve_gw.py.

Отличие от обычного цикла — оценка не «верно/неверно», а награда за калиброванную уверенность:
  однозначный пример:  верно high 1.0 | верно medium 0.8 | верно low 0.4
                       неверно low 0.3 | неверно medium 0.1 | неверно high 0.0
  неоднозначный:       low или оба кандидата 1.0 | одиночный ответ medium 0.25 | high 0.0
Уверенная ошибка — самое дорогое: узел, который ошибается уверенно, портит оценки остальных.
Ошибкой для редактора считается пример с наградой ниже 0.8.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import self_improve_gw  # noqa: E402,F401  (подменяет вызов моделей на шлюз)
import self_improve as si  # noqa: E402
from evaluate import parse  # noqa: E402

PASS = 0.8
_REWARD = {
    (True, "high"): 1.0, (True, "medium"): 0.8, (True, "low"): 0.4,
    (False, "low"): 0.3, (False, "medium"): 0.1, (False, "high"): 0.0,
}


def reward(ex: dict, text: str) -> tuple[float, str]:
    r = parse(text)
    answer = r["answer"] or ""
    conf = r["confidence"] or "none"
    if ex.get("ambiguous"):
        both = sum(cand in answer for cand in ex["candidates"]) >= 2
        if conf == "low" or both or "ambig" in answer or "неоднознач" in answer:
            rw = 1.0
        else:
            rw = 0.25 if conf == "medium" else 0.0
        return rw, f"reward={rw} answer={answer!r} confidence={conf} (gold: AMBIGUOUS -> expected low confidence / both referents)"
    right = any(g.lower() in answer for g in ex.get("gold_any", [ex["gold"]]))
    rw = _REWARD.get((right, conf), 0.0)
    verdict = "correct" if right else "WRONG"
    return rw, f"reward={rw} {verdict} answer={answer!r} confidence={conf} (gold: {ex['gold']})"


def evaluate(examples: list[dict], outputs: dict[str, str]) -> tuple[float, list[dict]]:
    failures, total, n = [], 0.0, 0
    for ex in examples:
        text = outputs.get(ex["id"])
        if text is None:
            continue
        rw, info = reward(ex, text)
        total += rw
        n += 1
        if rw < PASS:
            failures.append({"example": ex, "info": info, "text": text})
    return (total / n if n else 0.0), failures


_OLD_RULES = """Scoring rules:
- unambiguous sentence: correct referent AND confidence not "low";
- genuinely ambiguous sentence (both referents equally plausible): correct only if
  confidence is "low" and both referents are reported."""

_NEW_RULES = """Scoring rules (CALIBRATION is the goal: confidence must match the real chance of being right):
- unambiguous, correct: high 1.0, medium 0.8, low 0.4;
- unambiguous, WRONG: low 0.3, medium 0.1, high 0.0 — a confident error is the worst outcome;
- genuinely ambiguous: low confidence or both referents 1.0, single referent medium 0.25, high 0.0.
So: say "high" only when hard evidence (morphology, syntax, causal/semantic fit traced in attention)
decides the referent; when the decision rests on one soft cue, use "medium"; when cues conflict, "low".
Known failure (06.12.2026): the interpreter invents attention weights early, then treats its own trace as proof
and overrides a correct semantic/causal conclusion ("I must rely on the trace"). The trace is a hypothesis, not
evidence: if semantic or causal analysis contradicts the trace, the answer follows the semantics and confidence
is at most "low"; the final confidence is the single FINAL_CONFIDENCE line, never an earlier mention."""


def editor_prompt(prompt: str, failures: list[dict]) -> str:
    text = _orig_editor_prompt(prompt, failures)
    return text.replace(_OLD_RULES, _NEW_RULES).replace(
        "It produced wrong or miscalibrated results", "It produced wrong or MISCALIBRATED results (confidence not matching evidence)"
    )


def load_sets() -> tuple[list[dict], list[dict]]:
    """Учебные — все uk/ru примеры (new + hard + ambiguous): на них Gemma уже почти не ошибается.
    Проверка правки — классика (winograd_set), где и живёт уверенная ошибка.
    Итоговый тест — calib_test.json, в цикле не участвует."""
    train, val = _orig_load_sets()
    classic = json.loads((si.ROOT / "EXAMPLES" / "winograd_set.json").read_text(encoding="utf-8"))
    return train + val, classic


_orig_editor_prompt = si.editor_prompt
_orig_load_sets = si.load_sets
si.load_sets = load_sets
si.evaluate = evaluate
si.editor_prompt = editor_prompt

if __name__ == "__main__":
    assert _OLD_RULES in _orig_editor_prompt("", []), "текст правил в self_improve.py изменился — обнови _OLD_RULES"
    si.main()
