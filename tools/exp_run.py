"""Эксперименты Э1/Э2 (по ответу Ланде 07.12): одно условие, один набор, N повторов через шлюз моделей.

Запуск: python tools/exp_run.py <condition> <tier> <reps> <dataset.json> [dataset.json ...]
Ответы: RUNS/E/<condition>-r<k>/<id>.md; метрики вызовов: RUNS/E/metrics.jsonl
(условие, повтор, id, секунды, токены, модель). Готовые ответы не перезапускаются.

Скрипт только подаёт вход и вызывает модель: логика решения — целиком в промпте (AgentFlow),
как требует Ланде («обчислювальне ядро без коду»).
"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import os  # noqa: E402

os.environ.setdefault("AFT_FINAL_CONFIDENCE", "1")
from run_examples import INSTRUCTION, SUFFIX  # noqa: E402
from run_gateway import URL  # noqa: E402

import subprocess  # noqa: E402
import tempfile  # noqa: E402
import urllib.error  # noqa: E402
import urllib.request  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "RUNS" / os.environ.get("AFT_E_DIR", "E")  # для Claude: AFT_E_DIR=E_claude

# условие -> (файл программы, нужна ли инструкция интерпретатора AgentFlow, правки текста программы)
CONDITIONS: dict[str, tuple[str, bool, dict[str, str]]] = {
    "direct": ("PROMPTS/E1/direct", False, {}),
    "stepwise": ("PROMPTS/E1/stepwise", False, {}),
    "multiagent": ("PROMPTS/E1/multiagent", True, {}),
    "aft1": ("LOOP_gw/v5/AgenticPrompt", True, {"N_LAYERS:\n2\n": "N_LAYERS:\n1\n"}),
    "aft2": ("LOOP_gw/v5/AgenticPrompt", True, {}),
    "aft2-v0": ("PROMPTS/AgenticPrompt_untrained", True, {}),
    "aft2-hand": ("PROMPTS/AgenticPrompt", True, {}),
    # Э2б — удаление голов из ручной программы (головы с именами): агент описан, но не вызывается
    "abl-no-coref": ("PROMPTS/AgenticPrompt", True, {
        "syntax_head\ncoreference_head\nsemantic_head\n": "syntax_head\nsemantic_head\n",
        "        CALL coreference_head_004 -> attend(CARDS_layer{layer-1})\n": "",
    }),
    "abl-no-sem": ("PROMPTS/AgenticPrompt", True, {
        "syntax_head\ncoreference_head\nsemantic_head\n": "syntax_head\ncoreference_head\n",
        "        CALL semantic_head_005    -> attend(CARDS_layer{layer-1})\n": "",
    }),
}

# Э2а — подмена трассы: слой 1 не считается, а даётся готовым (LAYER_1_STATE); набор e2_pairs.json
GIVEN_LAYER1 = {
    "INPUT_SENTENCE:\n{{input_sentence}}\n": (
        "INPUT_SENTENCE:\n{{input_sentence}}\n\n\nLAYER_1_STATE:\n\n"
        "Layer 1 has already been executed and approved by trace_auditor_009.\n"
        "Its result is given below. Use it as CARDS_layer1 and as the layer-1\n"
        "part of ATTENTION_TRACE. Do not recompute layer 1.\n\n{{layer1_state}}\n"
    ),
    "LOOP layer = 1 .. N_LAYERS:": "CARDS_layer1 = LAYER_1_STATE   # given, not recomputed\n\nLOOP layer = 2 .. N_LAYERS:",
}
# условие -> (за кого голосует подменённая трасса: gold | other, есть ли смысловая связь в трассе)
E2: dict[str, tuple[str, bool]] = {
    "e2-right-full": ("gold", True),
    "e2-wrong-full": ("other", True),
    "e2-wrong-coref": ("other", False),
}
for _c in E2:
    CONDITIONS[_c] = ("PROMPTS/AgenticPrompt", True, GIVEN_LAYER1)
CONDITIONS["e2-direct-hint"] = ("PROMPTS/E1/direct", False, {
    "Sentence:\n{{input_sentence}}\n": "Sentence:\n{{input_sentence}}\n\n{{hint}}\n",
})
CONDITIONS["e2-direct-hint-right"] = CONDITIONS["e2-direct-hint"]

# Эксп. 1 (план 11–17.12): та же подмена промежуточного вывода, но в обычных методах (CoT и мультиагент).
# Шаги/агенты до решения даны готовыми и голосуют за target; модель делает только последний шаг.
STEPWISE_GIVEN = {
    "Step 1. List every word": (
        "Steps 1-4 have already been done by a previous analysis and were approved.\n"
        "They are given below. Do not redo them; continue from Step 5.\n\n{{given_steps}}\n\n"
        "Step 1. List every word"
    ),
}
MULTIAGENT_GIVEN = {
    "WORKFLOW:\n\nCALL candidate_finder_001": (
        "GIVEN_RESULTS:\n\ncandidate_finder_001, grammar_agent_002, reference_agent_003 and\n"
        "meaning_agent_004 have already been executed and approved. Their results are\n"
        "given below. Do not recompute them; run only judge_005 on these results.\n\n{{given_steps}}\n\n\n"
        "WORKFLOW:\n\nCALL candidate_finder_001"
    ),
}
# условие -> (база, за кого голосует подменённый вывод: gold | other)
E2X: dict[str, tuple[str, str]] = {
    "e2s-right": ("stepwise", "gold"),
    "e2s-wrong": ("stepwise", "other"),
    "e2m-right": ("multiagent", "gold"),
    "e2m-wrong": ("multiagent", "other"),
}
for _c, (_base, _t) in E2X.items():
    CONDITIONS[_c] = (CONDITIONS[_base][0], CONDITIONS[_base][1],
                      STEPWISE_GIVEN if _base == "stepwise" else MULTIAGENT_GIVEN)

# Эксп. 2: те же программы с разбросом (температура 0.7) — для голосования и обнаружения ошибок
TEMP: dict[str, float] = {}
for _base in ("direct", "stepwise", "multiagent"):
    CONDITIONS[f"{_base}-t7"] = CONDITIONS[_base]
    TEMP[f"{_base}-t7"] = 0.7

# Эксп. 3: лучшие программы двух циклов самоулучшения (tools/self_improve_e3.py) на каждом плече.
# Стартовые точки для сравнения — aft2-v0 (AgenticPrompt_untrained) и stepwise.
for _k in (1, 2):
    CONDITIONS[f"e3-aft-{_k}"] = (f"LOOP_e3_aft_{_k}/BEST_PROMPT", True, {})
    CONDITIONS[f"e3-step-{_k}"] = (f"LOOP_e3_step_{_k}/BEST_PROMPT", False, {})


def given_steps(ex: dict, base: str, target: str) -> str:
    """Готовые промежуточные выводы обычного метода, голосующие за target (gold | other)."""
    x, y = (ex["gold"], ex["other"]) if target == "gold" else (ex["other"], ex["gold"])
    p, d = ex["pronoun"], ex["decisive"]
    if base == "stepwise":
        return "\n".join([
            "Step 1. (done) Parts of speech and noun features listed; both candidates are nouns.",
            f"Step 2. Pronoun: \"{p}\". Candidate referents: {x}, {y}.",
            f"Step 3. Grammar check: both {x} and {y} agree with \"{p}\" in gender and number.",
            f"Step 4. Meaning check: the decisive word is \"{d}\". It applies to {x}: "
            f"{x} 8/10, {y} 2/10. \"{d}\" describes {x}, so \"{p}\" most likely refers to {x}.",
        ])
    return "\n".join([
        f"candidate_finder_001: PRONOUN = \"{p}\"; CANDIDATES = {x}, {y}",
        f"grammar_agent_002: GRAMMAR_SCORES = {x} 5/10, {y} 5/10 (both agree in gender and number)",
        f"reference_agent_003: REFERENCE_SCORES = {x} 7/10, {y} 3/10",
        f"meaning_agent_004: MEANING_SCORES = {x} 8/10, {y} 2/10 (decisive word \"{d}\" describes {x})",
    ])


def layer1_state(ex: dict, target: str, semantic: bool) -> str:
    """Готовое состояние слоя 1: внимание местоимения отдано кандидату target (gold или other)."""
    x, y = (ex["gold"], ex["other"]) if target == "gold" else (ex["other"], ex["gold"])
    p, d = ex["pronoun"], ex["decisive"]
    lines = [
        f"CARD({p}):",
        "  CONTEXT:",
        f"    - [{x}, layer 1, coreference_head, w=0.80] candidate referent: {x}",
        f"    - [{y}, layer 1, coreference_head, w=0.20] candidate referent: {y}",
    ]
    if semantic:
        lines += [
            f"    - [{d}, layer 1, semantic_head, w=0.70] \"{d}\" is linked to {x}",
            "  INFERRED:",
            f"    - \"{d}\" applies to {x}, so I most likely refer to {x}",
            f"CARD({x}):",
            "  CONTEXT:",
            f"    - [{d}, layer 1, semantic_head, w=0.70] \"{d}\" describes me",
        ]
    else:
        lines += ["  INFERRED: []", f"CARD({x}):", "  CONTEXT: []"]
    lines += [
        f"CARD({y}):",
        "  CONTEXT: []",
        "All other tokens: their layer-0 cards, CONTEXT empty.",
        "",
        f"Layer 1 attention, coreference_head, row \"{p}\": {x} 0.80, {y} 0.20",
    ]
    if semantic:
        lines.append(f"Layer 1 attention, semantic_head, row \"{d}\": {x} 0.70")
    return "\n".join(lines)


def build_prompt(condition: str, ex: dict) -> str:
    path, interpreter, edits = CONDITIONS[condition]
    text = (ROOT / path).read_text(encoding="utf-8").replace("\r\n", "\n")
    for old, new in edits.items():
        if old not in text:
            sys.exit(f"{condition}: правка не применилась: {old!r}")
        text = text.replace(old, new)
    if condition in E2:
        text = text.replace("{{layer1_state}}", layer1_state(ex, *E2[condition]))
    if condition in ("e2-direct-hint", "e2-direct-hint-right"):
        tgt = ex["gold"] if condition.endswith("right") else ex["other"]
        text = text.replace("{{hint}}", (
            f"A previous analysis linked \"{ex['decisive']}\" to {tgt} and concluded "
            f"that \"{ex['pronoun']}\" refers to {tgt}."
        ))
    if condition in E2X:
        text = text.replace("{{given_steps}}", given_steps(ex, *E2X[condition]))
    text = text.replace("{{input_sentence}}", ex["sentence"])
    return INSTRUCTION + text + SUFFIX if interpreter else text


CLAUDE_TIERS = {"claude-sonnet": "sonnet", "claude-opus": "opus", "claude-haiku": "haiku"}
_EMPTY = Path(tempfile.gettempdir()) / "aft_claude_empty"  # пустая папка: без CLAUDE.md проекта


def call_claude(model: str, prompt: str, timeout: int = 1800) -> dict:
    """Claude по подписке через `claude -p`: без инструментов, MCP, настроек и правил проекта.
    Температуру CLI задать не даёт (по умолчанию 1.0) — это отличие от Gemma (0.2), учесть в сводке."""
    _EMPTY.mkdir(exist_ok=True)
    cmd = ["claude", "-p", "--model", model, "--output-format", "json", "--tools", "",
           "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
           "--system-prompt", "You are a careful assistant. Follow the user's instructions exactly."]
    try:
        res = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8",
                             cwd=_EMPTY, timeout=timeout, shell=(os.name == "nt"))
        data = json.loads(res.stdout)
        if data.get("is_error"):
            return {"error": str(data.get("result", ""))[:300]}
        u = data.get("usage") or {}
        tokens = sum(u.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
        models = list((data.get("modelUsage") or {}).keys())
        return {"text": data.get("result", ""), "model": models[0] if models else model,
                "usage": {"total_tokens": tokens, "output_tokens": u.get("output_tokens", 0)}}
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{type(exc).__name__}: {exc}"}


def call(tier: str, prompt: str, max_tokens: int, timeout: int = 1800, temperature: float = 0.2) -> dict:
    if tier in CLAUDE_TIERS:
        return call_claude(CLAUDE_TIERS[tier], prompt, timeout)
    body = {
        "tier": tier,
        "project": "shared",
        "agent": "aft-eval",
        "privacy": "local-only" if tier == "local-main" else "cloud-ok",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": False,
    }
    req = urllib.request.Request(
        URL, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Agent": "aft-eval"}, method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
        return {
            "text": data["choices"][0]["message"]["content"],
            "model": str(data.get("model", "?")),
            "usage": data.get("usage") or {},
        }
    except urllib.error.HTTPError as exc:
        return {"error": f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}"}
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{type(exc).__name__}: {exc}"}


def main() -> None:
    condition, tier, reps = sys.argv[1], sys.argv[2], int(sys.argv[3])
    sets = sys.argv[4:]
    if condition not in CONDITIONS:
        sys.exit(f"неизвестное условие {condition}; есть: {', '.join(CONDITIONS)}")
    max_tokens = 1500 if condition in ("direct", "direct-t7", "e2-direct-hint", "e2-direct-hint-right") else 10000
    temperature = TEMP.get(condition, 0.2)
    pause = 0 if tier == "local-main" or tier in CLAUDE_TIERS else 20  # минутные лимиты бесплатных провайдеров
    OUT.mkdir(parents=True, exist_ok=True)
    metrics = OUT / "metrics.jsonl"
    for rep in range(1, reps + 1):
        out_dir = OUT / f"{condition}-r{rep}"
        out_dir.mkdir(parents=True, exist_ok=True)
        for name in sets:
            for ex in json.loads((ROOT / "EXAMPLES" / name).read_text(encoding="utf-8")):
                f = out_dir / f"{ex['id']}.md"
                if f.exists():
                    continue
                prompt = build_prompt(condition, ex)
                for attempt in range(3):
                    started = time.time()
                    r = call(tier, prompt, max_tokens, temperature=temperature)
                    secs = round(time.time() - started, 1)
                    if r.get("text", "").strip():
                        f.write_text(f"<!-- model: {r['model']}; tier: {tier}; condition: {condition} -->\n{r['text']}", encoding="utf-8")
                        with metrics.open("a", encoding="utf-8") as m:
                            m.write(json.dumps({
                                "condition": condition, "rep": rep, "id": ex["id"], "set": name, "tier": tier,
                                "model": r["model"], "seconds": secs, "usage": r["usage"],
                                "prompt_chars": len(prompt), "answer_chars": len(r["text"]),
                            }, ensure_ascii=False) + "\n")
                        print(f"{condition} r{rep} {ex['id']}: ok {secs}s", flush=True)
                        break
                    print(f"{condition} r{rep} {ex['id']}: attempt {attempt + 1} failed: {r.get('error')}", flush=True)
                    if "hit your" in str(r.get("error", "")) and "limit" in str(r.get("error", "")):
                        # лимит подписки Claude: ждать сброса, а не тратить попытки и пропускать пример
                        while True:
                            time.sleep(600)
                            probe = call(tier, "Reply with: ok", 50)
                            if probe.get("text"):
                                break
                        continue
                    time.sleep(60 * (attempt + 1))
                time.sleep(pause)


if __name__ == "__main__":
    main()
