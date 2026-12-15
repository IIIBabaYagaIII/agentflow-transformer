"""Эксперимент 2 (Г2, «обнаружимость ошибок»): видно ли по разбросу повторов, где метод ошибся.

Для каждого условия с >= 3 повторами и для каждого примера: доля верных повторов, ответ большинства
(верен, если верна строгая половина+ повторов), единогласие (все повторы одинаково верны/неверны).
Метрики: точность одного прогона, точность голосования, охват единогласных примеров и точность на них,
AUROC «доля несогласных повторов -> ошибка большинства», доля ошибок, высказанных с уверенностью high.
Сравнение — только на общих примерах всех условий.

Запуск: python tools/exp_selective.py [условие ...]  (AFT_E_DIR=E | E_claude)  -> печать Markdown
"""

import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate import parse  # noqa: E402
from exp_summary import judge, load_examples  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "RUNS" / os.environ.get("AFT_E_DIR", "E")
DEFAULT = ["direct-t7", "stepwise-t7", "multiagent-t7", "aft2"]


def auroc(scores: list[float], labels: list[bool]) -> float:
    pos = [s for s, y in zip(scores, labels) if y]
    neg = [s for s, y in zip(scores, labels) if not y]
    if not pos or not neg:
        return float("nan")
    win = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return win / (len(pos) * len(neg))


def main() -> None:
    conds = sys.argv[1:] or DEFAULT
    ex = load_examples()
    data: dict[str, dict[str, list[tuple[bool, str | None]]]] = {}
    for c in conds:
        per: dict[str, list[tuple[bool, str | None]]] = defaultdict(list)
        for d in sorted(E.glob(f"{c}-r*")):
            if not re.fullmatch(re.escape(c) + r"-r\d+", d.name):
                continue
            for f in d.glob("*.md"):
                e = ex.get(f.stem)
                if not e or e.get("ambiguous") or e["gold"] == "AMBIGUOUS" or e.get("_set") == "e3_counterfactual.json":
                    continue
                r = parse(f.read_text(encoding="utf-8"))
                per[f.stem].append((judge(e, r["answer"]), r["confidence"]))
        data[c] = {k: v for k, v in per.items() if len(v) >= 3}
    common = set.intersection(*(set(v) for v in data.values())) if data else set()
    print(f"Набор: {E.name}, общих примеров: {len(common)}\n")
    print("| условие | повторов | один прогон | голосование | единогласно, охват | точность на единогласных | AUROC разброса | ошибок с high |")
    print("|---|---|---|---|---|---|---|---|")
    for c in conds:
        single, vote, unan, unan_ok, sc, lab, err, err_hi = [], [], 0, 0, [], [], 0, 0
        reps = 0
        for iid in sorted(common):
            v = data[c][iid]
            reps = max(reps, len(v))
            k = sum(ok for ok, _ in v)
            n = len(v)
            single.append(k / n)
            maj = k * 2 > n
            vote.append(maj)
            if k in (0, n):
                unan += 1
                unan_ok += k == n
            sc.append(min(k, n - k) / n)
            lab.append(not maj)
            for ok, conf in v:
                if not ok:
                    err += 1
                    err_hi += conf == "high"
        N = len(common)
        print(f"| {c} | {reps} | {sum(single)/N:.2f} | {sum(vote)/N:.2f} | {unan/N:.0%} | "
              f"{(unan_ok/unan if unan else float('nan')):.2f} | {auroc(sc, lab):.2f} | "
              f"{(f'{err_hi}/{err} ({err_hi/err:.0%})' if err else '—')} |")


if __name__ == "__main__":
    main()
