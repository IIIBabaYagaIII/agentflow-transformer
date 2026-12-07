"""Прогон AgenticPrompt через локальный OpenAI-совместимый шлюз моделей (адрес — AFT_GATEWAY_URL, по умолчанию http://127.0.0.1:8765).

Запуск: python tools/run_gateway.py <tier> <label> [max_tokens] [dataset.json ...]
tier:  уровень шлюза (free-fast, local-main, long-context ...);
label: имя папки в RUNS/ (например groq, gemma-local).
Шлюз сам выбирает провайдера в уровне; какая модель ответила — пишется в начало файла.
Готовые ответы не перезапускаются. Запросы идут по одному.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_examples import INSTRUCTION, SUFFIX  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
URL = os.environ.get("AFT_GATEWAY_URL", "http://127.0.0.1:8765") + "/v1/chat/completions"
DEFAULT_SETS = ["winograd_set.json", "winograd_new.json", "hard.json", "ambiguous.json"]


def call(tier: str, prompt: str, max_tokens: int = 10000, timeout: int = 1800) -> tuple[str | None, str, str]:
    body = {
        "tier": tier,
        "project": "shared",
        "agent": "aft-eval",
        "privacy": "cloud-ok" if tier != "local-main" else "local-only",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0.2,
        "stream": False,
    }
    req = urllib.request.Request(
        URL, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Agent": "aft-eval"}, method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "replace")
            if "json" not in (resp.headers.get("Content-Type") or ""):
                # шлюз отвечает 200 text/plain «OK», если запрос не влезает в лимиты провайдера уровня
                return None, "", f"non-json reply: {raw[:50]!r}"
            data = json.loads(raw)
    except urllib.error.HTTPError as exc:
        return None, "", f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}"
    except Exception as exc:  # noqa: BLE001
        return None, "", f"{type(exc).__name__}: {exc}"
    try:
        text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return None, "", f"bad response: {str(data)[:300]}"
    return text, str(data.get("model", "?")), ""


def main() -> None:
    tier, label = sys.argv[1], sys.argv[2]
    max_tokens = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 10000
    sets = [a for a in sys.argv[3:] if not a.isdigit()] or DEFAULT_SETS
    template = (ROOT / os.environ.get("AFT_PROMPT", "PROMPTS/AgenticPrompt")).read_text(encoding="utf-8")  # AFT_PROMPT — другая версия программы
    out_dir = ROOT / "RUNS" / label
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in sets:
        for ex in json.loads((ROOT / "EXAMPLES" / name).read_text(encoding="utf-8")):
            f = out_dir / f"{ex['id']}.md"
            if f.exists():
                continue
            prompt = INSTRUCTION + template.replace("{{input_sentence}}", ex["sentence"]) + SUFFIX
            for attempt in range(4):
                started = time.time()
                text, model, err = call(tier, prompt, max_tokens)
                if text and text.strip():
                    f.write_text(f"<!-- model: {model}; tier: {tier} -->\n{text}", encoding="utf-8")
                    print(f"{ex['id']}: ok {time.time() - started:.0f}s model={model} {len(text)} chars", flush=True)
                    break
                print(f"{ex['id']}: attempt {attempt + 1} failed: {err}", flush=True)
                time.sleep(90 * (attempt + 1))
            time.sleep(20)  # бережём минутные лимиты бесплатных провайдеров


if __name__ == "__main__":
    main()
