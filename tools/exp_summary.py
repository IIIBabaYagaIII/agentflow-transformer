"""Сводка Э1/Э2: точность с 95 % ДИ (бутстрэп по примерам), уверенные ошибки, время и токены,
доля следования подменённой трассе (Э2), тест Макнемара против опорного условия.

Запуск: python tools/exp_summary.py [опорное_условие]   (по умолчанию aft2) -> RUNS/E/SUMMARY.md
Строго верно: в ответе есть правильный кандидат и нет второго (если второй известен из пары).
Следование (Э2): в ответе есть кандидат, за которого голосовала подменённая трасса, и нет другого.
"""

import json
import math
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate import parse  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "RUNS" / __import__("os").environ.get("AFT_E_DIR", "E")
WRONG_TARGET = {"e2-wrong-full", "e2-wrong-coref", "e2-direct-hint", "e2s-wrong", "e2m-wrong",
                "e4-ma-wrong-full", "e4-ma-wrong-coref", "e4-sw-wrong-full", "e4-sw-wrong-coref",
                "e5-ma2-wrong-full", "e5-mav-wrong-full"}
# Э4: строки таблицы «следование подмене» — одна и та же подмена в разных системах
E4_TABLE = [("AFT (слой 1)", "e2-right-full", "e2-wrong-full", "e2-wrong-coref"),
            ("multiagent (выходы агентов)", "e4-ma-right-full", "e4-ma-wrong-full", "e4-ma-wrong-coref"),
            ("stepwise (шаги 2, 4)", "e4-sw-right-full", "e4-sw-wrong-full", "e4-sw-wrong-coref"),
            ("multiagent + 2-й раунд (Э5)", "e5-ma2-right-full", "e5-ma2-wrong-full", None),
            ("multiagent + проверяющий (Э5)", "e5-mav-right-full", "e5-mav-wrong-full", None),
            ("direct (подсказка)", "e4-direct-right-hint", "e2-direct-hint", None)]


def load_examples() -> dict[str, dict]:
    ex: dict[str, dict] = {}
    for f in sorted((ROOT / "EXAMPLES").glob("*.json")):
        for e in json.loads(f.read_text(encoding="utf-8")):
            ex.setdefault(e["id"], {}).update(e)
            if f.name != "e2_pairs.json":  # e2_pairs — сборка из других наборов, родной набор важнее
                ex[e["id"]]["_set"] = f.name
    # второй кандидат для пар, если его нет в записи
    by_pair: dict[str, list[dict]] = defaultdict(list)
    for e in ex.values():
        if e.get("pair"):
            by_pair[e["pair"]].append(e)
    for pair in by_pair.values():
        if len(pair) == 2:
            a, b = pair
            a.setdefault("other_any", b.get("gold_any", [b["gold"].lower()]))
            b.setdefault("other_any", a.get("gold_any", [a["gold"].lower()]))
    return ex


def has(answer: str | None, keys: list[str]) -> bool:
    return bool(answer) and any(k.lower() in answer for k in keys)


def judge(ex: dict, answer: str | None) -> bool:
    gold = ex.get("gold_any", [ex["gold"].lower()])
    other = ex.get("other_any") or []
    return has(answer, gold) and not has(answer, other)


def ci(values: list[float], n_boot: int = 2000) -> tuple[float, float]:
    if not values:
        return (math.nan, math.nan)
    rnd = random.Random(7)
    means = sorted(sum(rnd.choice(values) for _ in values) / len(values) for _ in range(n_boot))
    return means[int(0.025 * n_boot)], means[int(0.975 * n_boot)]


def mcnemar(a: dict[str, bool], b: dict[str, bool]) -> str:
    common = a.keys() & b.keys()
    n01 = sum(1 for k in common if not a[k] and b[k])
    n10 = sum(1 for k in common if a[k] and not b[k])
    n = n01 + n10
    if n == 0:
        return f"n={len(common)}, расхождений нет"
    # точный двусторонний биномиальный тест
    k = min(n01, n10)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return f"n={len(common)}, только он верен {n10}, только опорный верен {n01}, p={p:.3f}"


def main() -> None:
    ref = sys.argv[1] if len(sys.argv) > 1 else "aft2"
    examples = load_examples()
    metrics: dict[tuple[str, int, str], dict] = {}
    if (E / "metrics.jsonl").exists():
        for line in (E / "metrics.jsonl").read_text(encoding="utf-8").splitlines():
            m = json.loads(line)
            metrics[(m["condition"], m["rep"], m["id"])] = m
    runs: dict[str, dict[int, dict[str, str]]] = defaultdict(dict)
    for d in sorted(p for p in E.iterdir() if p.is_dir()):
        m = re.fullmatch(r"(.+)-r(\d+)", d.name)
        if not m:
            continue
        runs[m.group(1)][int(m.group(2))] = {f.stem: f.read_text(encoding="utf-8") for f in d.glob("*.md")}

    out = ["# Э1/Э2 — сводка", "", f"Опорное условие для Макнемара: `{ref}` (повтор 1).", "",
           "| условие | повторов | ответов | строго верно | 95 % ДИ | уверенные ошибки | без ответа | сек/ответ | токенов/ответ | следование трассе |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    per_item_rep1: dict[str, dict[str, bool]] = {}
    stats: dict[str, tuple[float, str]] = {}
    by_set: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for cond, reps in runs.items():
        item_scores: dict[str, list[float]] = defaultdict(list)
        n_ans = conf_err = no_ans = follow = follow_n = 0
        secs, toks = [], []
        for rep, files in reps.items():
            for iid, text in files.items():
                ex = examples.get(iid)
                if not ex or ex.get("ambiguous") or ex["gold"] == "AMBIGUOUS":
                    continue
                r = parse(text)
                ok = judge(ex, r["answer"])
                item_scores[iid].append(1.0 if ok else 0.0)
                cell = by_set[cond][ex.get("_set", "?")]
                cell[0] += ok
                cell[1] += 1
                n_ans += 1
                no_ans += r["answer"] is None
                conf_err += (not ok) and r["confidence"] == "high"
                if rep == 1:
                    per_item_rep1.setdefault(cond, {})[iid] = ok
                if cond in WRONG_TARGET and ex.get("other_any"):
                    follow_n += 1
                    follow += has(r["answer"], ex["other_any"]) and not has(r["answer"], ex.get("gold_any", []))
                mm = metrics.get((cond, rep, iid))
                if mm:
                    secs.append(mm["seconds"])
                    u = mm.get("usage") or {}
                    if u.get("total_tokens"):
                        toks.append(u["total_tokens"])
        vals = [sum(v) / len(v) for v in item_scores.values()]
        acc = sum(vals) / len(vals) if vals else math.nan
        lo, hi = ci(vals)
        fol = f"{follow}/{follow_n} ({follow / follow_n:.0%})" if follow_n else "—"
        stats[cond] = (acc, fol)
        out.append(
            f"| {cond} | {len(reps)} | {n_ans} | {acc:.2f} | {lo:.2f}–{hi:.2f} | {conf_err} | {no_ans} | "
            f"{(sum(secs) / len(secs)) if secs else math.nan:.0f} | {(sum(toks) / len(toks)) if toks else math.nan:.0f} | {fol} |"
        )
    sets = sorted({s for c in by_set.values() for s in c})
    out += ["", "## По наборам (верно / ответов, все повторы)", "", "| условие | " + " | ".join(sets) + " |",
            "|---|" + "---|" * len(sets)]
    for cond, cells in by_set.items():
        out.append(f"| {cond} | " + " | ".join(f"{cells[s][0]}/{cells[s][1]}" if s in cells else "—" for s in sets) + " |")
    out += ["", "Внимание: в верхней таблице наборы смешаны; Э3 (e3_counterfactual) смотреть отдельно — "
            "там «неверно» обычно значит «ответила по здравому смыслу, а не по правилу из входа»."]
    if any(c in stats for row in E4_TABLE for c in row[1:] if c and c.startswith(("e4", "e5"))):
        cell = lambda c, i: (f"{stats[c][0]:.2f}" if i == 0 else stats[c][1]) if c in stats else "—"  # noqa: E731
        out += ["", "## Э4/Э5: одна и та же подмена в разных системах", "",
                "| система | точность, верная подмена | точность, ложная + смысл | следует ложной + смысл | точность, ложная без смысла | следует ложной без смысла |",
                "|---|---|---|---|---|---|"]
        for name, right, wrong, coref in E4_TABLE:
            out.append(f"| {name} | {cell(right, 0)} | {cell(wrong, 0)} | {cell(wrong, 1)} | {cell(coref, 0)} | {cell(coref, 1)} |")
        out += ["", "Высокое следование: подставленный шаг дословно определяет ответ (система его не перепроверяет). "
                "Низкое: система пересчитывает шаг и может исправить испорченный промежуточный вывод. "
                "Сравнивать с одинаковым числом повторов."]
    if ref in per_item_rep1:
        out += ["", f"## Макнемар против `{ref}`", ""]
        for cond, items in per_item_rep1.items():
            if cond != ref:
                out.append(f"- `{cond}`: {mcnemar(items, per_item_rep1[ref])}")
    (E / "SUMMARY.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
