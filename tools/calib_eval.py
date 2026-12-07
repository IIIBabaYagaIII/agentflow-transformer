"""Калибровка прогонов: средняя награда, точность и число уверенных ошибок.

Запуск: python tools/calib_eval.py <run_dir> [<run_dir> ...]   (папки внутри RUNS/)
Наборы: calib_test.json и winograd_set.json (оба не участвуют в обучении). Пишет RUNS/CALIBRATION.md.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from self_improve_calib import reward  # noqa: E402
from evaluate import parse  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SETS = ["calib_test.json", "winograd_set.json"]


def main() -> None:
    examples = []
    for name in SETS:
        examples += json.loads((ROOT / "EXAMPLES" / name).read_text(encoding="utf-8"))
    out = ["# Calibration", "", "| run | examples | mean reward | correct (unambiguous) | ambiguous handled | confident errors (wrong + high) |", "|---|---|---|---|---|---|"]
    details = []
    for d in sys.argv[1:]:
        rows, rw_sum, right, unamb, amb_ok, amb, conf_err = [], 0.0, 0, 0, 0, 0, 0
        for ex in examples:
            f = ROOT / "RUNS" / d / f"{ex['id']}.md"
            if not f.exists():
                continue
            text = f.read_text(encoding="utf-8")
            rw, info = reward(ex, text)
            rw_sum += rw
            rows.append(f"| {ex['id']} | {info} |")
            if ex.get("ambiguous"):
                amb += 1
                amb_ok += rw == 1.0
            else:
                unamb += 1
                ok = any(g.lower() in (parse(text)["answer"] or "") for g in ex.get("gold_any", [ex["gold"]]))
                right += ok
                conf_err += (not ok) and parse(text)["confidence"] == "high"
        n = len(rows)
        if n:
            out.append(f"| {d} | {n} | {rw_sum / n:.2f} | {right}/{unamb} | {amb_ok}/{amb} | {conf_err} |")
            details += ["", f"## {d}", "", "| id | evaluation |", "|---|---|"] + rows
    (ROOT / "RUNS" / "CALIBRATION.md").write_text("\n".join(out + details) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
