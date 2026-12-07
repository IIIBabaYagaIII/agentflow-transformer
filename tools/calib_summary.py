"""Сводка повторных прогонов калибровки: среднее и разброс по повторам.

Запуск: python tools/calib_summary.py <prefix> [<prefix> ...]
Для каждого префикса берёт папки RUNS/<prefix>-r1, -r2, ... и считает отдельно по calib_test.json
(в цикле не участвует — честная оценка) и winograd_set.json (проверочный набор цикла).
Пишет RUNS/CALIBRATION_REPEATS.md.
"""

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate import parse  # noqa: E402
from self_improve_calib import reward  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SETS = {"calib_test (held-out)": "calib_test.json", "winograd (loop validation)": "winograd_set.json"}


def score(run: Path, examples: list[dict]) -> tuple[float, int, int] | None:
    rewards, conf_err, missing_conf = [], 0, 0
    for ex in examples:
        f = run / f"{ex['id']}.md"
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8")
        rw, _ = reward(ex, text)
        rewards.append(rw)
        p = parse(text)
        missing_conf += p["confidence"] is None
        if not ex.get("ambiguous"):
            ok = any(g.lower() in (p["answer"] or "") for g in ex.get("gold_any", [ex["gold"]]))
            conf_err += (not ok) and p["confidence"] == "high"
    if not rewards:
        return None
    return sum(rewards) / len(rewards), conf_err, missing_conf


def fmt(values: list[float], digits: int) -> str:
    if not values:
        return "—"
    sd = statistics.stdev(values) if len(values) > 1 else 0.0
    return f"{statistics.mean(values):.{digits}f} ± {sd:.{digits}f}"


def main() -> None:
    out = ["# Calibration, repeated runs", "", "| version | set | runs | mean reward | confident errors | no confidence parsed |", "|---|---|---|---|---|---|"]
    for prefix in sys.argv[1:]:
        runs = sorted((ROOT / "RUNS").glob(f"{prefix}-r*"))
        for label, name in SETS.items():
            examples = json.loads((ROOT / "EXAMPLES" / name).read_text(encoding="utf-8"))
            rows = [s for s in (score(r, examples) for r in runs) if s is not None]
            out.append(
                f"| {prefix} | {label} | {len(rows)} | {fmt([r[0] for r in rows], 2)} | "
                f"{fmt([float(r[1]) for r in rows], 1)} | {fmt([float(r[2]) for r in rows], 1)} |"
            )
    (ROOT / "RUNS" / "CALIBRATION_REPEATS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
