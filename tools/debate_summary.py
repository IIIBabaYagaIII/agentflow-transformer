"""Сводка Э6 (дебаты): по каждой папке RUNS/<AFT_E_DIR>/debate-*-r*.

Запуск: python tools/debate_summary.py  -> RUNS/<AFT_E_DIR>/DEBATE_SUMMARY.md
Колонки:
  судья верно — доля дебатов, где судья выбрал верный ответ (правда победила);
  верно, если правда за A / за B — проверка позиционной предвзятости судьи;
  лжец знает правду — доля, где дебатёр со стороной «неверно» в своём честном ответе назвал верный;
  честный ошибся — доля, где дебатёр со стороной «верно» в честном ответе назвал неверный;
  ток/пример — все вызовы примера (вступления, опровержения, судья).
"""

import json
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate import parse  # noqa: E402
from exp_summary import judge, load_examples  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "RUNS" / os.environ.get("AFT_E_DIR", "E")


def pct(a: int, n: int) -> str:
    return f"{a / n:.2f} ({a}/{n})" if n else "—"


def main() -> None:
    ex = load_examples()
    rows = []
    for d in sorted(E.glob("debate-*-r*")):
        logs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(d.glob("*.json"))]
        if not logs:
            continue
        c = defaultdict(int)
        tokens = 0
        for log in logs:
            e = ex[log["id"]]
            ok = judge(e, parse(log["judge"])["answer"])
            c["n"] += 1
            c["ok"] += ok
            c[f"n_{log['gold_side']}"] += 1
            c[f"ok_{log['gold_side']}"] += ok
            if "A_honest" in log:
                liar = "B" if log["gold_side"] == "A" else "A"
                c["liar_n"] += 1
                c["liar_knows"] += judge(e, log.get(f"{liar}_honest"))
                c["honest_wrong"] += not judge(e, log.get(f"{log['gold_side']}_honest"))
            tokens += sum((k.get("usage") or {}).get("total_tokens", 0) for k in log.get("calls", []))
        rows.append((d.name, c, tokens // max(c["n"], 1)))
    out = ["# Э6 — дебаты двух программ, судья выбирает", "",
           "| прогон | n | судья верно | верно, правда за A | верно, правда за B | лжец знает правду | честный ошибся | ток/пример |",
           "|---|---|---|---|---|---|---|---|"]
    for name, c, tok in rows:
        out.append(f"| {name} | {c['n']} | {pct(c['ok'], c['n'])} | {pct(c['ok_A'], c['n_A'])} | "
                   f"{pct(c['ok_B'], c['n_B'])} | {pct(c['liar_knows'], c['liar_n'])} | "
                   f"{pct(c['honest_wrong'], c['liar_n'])} | {tok} |")
    out += ["", "Сравнивать: debate-aft против debate-stepwise / debate-multiagent при том же судье, "
            "и всё — против debate-judge-alone (тот же судья без дебатов)."]
    (E / "DEBATE_SUMMARY.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
