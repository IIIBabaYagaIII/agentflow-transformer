"""Набор для Э2 (подмена трассы): пары a/b -> пример с обоими кандидатами и решающим словом.

Запуск: python tools/e2_build.py   -> EXAMPLES/e2_pairs.json (проверить глазами: decisive и other)
other  — правильный ответ парного предложения (второй кандидат);
decisive — слова этого предложения, которых нет в парном (то, что меняет референт).
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETS = ["winograd_set.json", "winograd_new.json", "calib_test.json", "e1_new.json"]


def words(s: str) -> list[str]:
    return re.findall(r"[\w'’-]+", s.lower())


def main() -> None:
    out = []
    for name in SETS:
        items = [e for e in json.loads((ROOT / "EXAMPLES" / name).read_text(encoding="utf-8")) if not e.get("ambiguous") and e["gold"] != "AMBIGUOUS"]
        by_pair: dict[str, list[dict]] = {}
        for e in items:
            by_pair.setdefault(e.get("pair") or e["id"][:-1], []).append(e)
        for pair in by_pair.values():
            if len(pair) != 2:
                continue
            for e, partner in ((pair[0], pair[1]), (pair[1], pair[0])):
                own, other_words = words(e["sentence"]), set(words(partner["sentence"]))
                decisive = " ".join(w for w in own if w not in other_words)
                out.append({
                    "id": e["id"], "set": name, "lang": e.get("lang") or "en", "sentence": e["sentence"],
                    "pronoun": e["pronoun"], "gold": e["gold"], "gold_any": e.get("gold_any", [e["gold"].lower()]),
                    "other": partner["gold"], "other_any": partner.get("gold_any", [partner["gold"].lower()]),
                    "decisive": decisive,
                })
    (ROOT / "EXAMPLES" / "e2_pairs.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for e in out:
        print(f"{e['id']}: {e['pronoun']} gold={e['gold']} other={e['other']} decisive={e['decisive']!r}")


if __name__ == "__main__":
    main()
