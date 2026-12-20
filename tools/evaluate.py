"""Сводка прогонов: ответ, правильность, утечки, уверенность.

Запуск: python tools/evaluate.py [run_dir ...]   (по умолчанию все папки в RUNS/)
Пишет RUNS/RESULTS.md.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def parse(text: str) -> dict:
    text = text.replace("**", "").replace("→", "->")  # жирный шрифт и стрелка у Haiku-судьи
    answer = None
    m = re.findall(r"FINAL_ANSWER:\s*\S+\s*->\s*(.+)", text)
    if m:
        answer = re.sub(r"[`*_.]", "", m[-1]).strip().lower()
    leak = 0
    audit = text.split("AUDIT", 1)[-1].split("RESULT", 1)[0] if "AUDIT" in text else ""
    for row in re.findall(r"\|\s*(?:Layer\s*)?\d+\s*\|\s*(\d+)\s*\|", audit):
        leak += int(row)
    conf = None
    fc = re.findall(r"FINAL_CONFIDENCE:\s*\**`?(high|medium|low)", text, re.I)
    c = re.search(r"Confidence:?\**\s*:?\s*`?(high|medium|low)", text, re.I)
    if fc:
        conf = fc[-1].lower()  # явная итоговая строка (AFT_FINAL_CONFIDENCE) важнее промежуточных упоминаний
    elif c:
        conf = c.group(1).lower()
    return {"answer": answer, "leakage": leak, "confidence": conf}


def main() -> None:
    examples = []
    for name in ("winograd_set.json", "winograd_new.json", "hard.json"):
        f = ROOT / "EXAMPLES" / name
        if f.exists():
            examples += json.loads(f.read_text(encoding="utf-8"))
    runs_root = ROOT / "RUNS"
    dirs = [runs_root / d for d in sys.argv[1:]] or sorted(p for p in runs_root.iterdir() if p.is_dir())
    lines = ["# Results", ""]
    for d in dirs:
        lines += [f"## {d.name}", "", "| id | split | gold | answer | correct | confidence | leakage |", "|---|---|---|---|---|---|---|"]
        stats = {}
        for ex in examples:
            f = d / f"{ex['id']}.md"
            if not f.exists():
                continue
            r = parse(f.read_text(encoding="utf-8"))
            golds = [g.lower() for g in ex.get("gold_any", [ex["gold"]])]
            ok = r["answer"] is not None and any(g in r["answer"] for g in golds)
            key = {"u": "new ", "r": "new ", "h": "hard "}.get(ex["id"][0], "classic ") + ex["split"]
            stats.setdefault(key, [0, 0])
            stats[key][0] += ok
            stats[key][1] += 1
            lines.append(
                f"| {ex['id']} | {ex['split']} | {ex['gold']} | {r['answer']} | {'yes' if ok else 'NO'} | {r['confidence']} | {r['leakage']} |"
            )
        lines.append("")
        for split, (ok, n) in stats.items():
            if n:
                lines.append(f"- {split}: {ok}/{n}")
        lines.append("")
    out = runs_root / "RESULTS.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
