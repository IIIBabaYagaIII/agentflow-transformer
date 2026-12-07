"""Тот же цикл самоулучшения (self_improve.py), но модели — через локальный шлюз моделей, без квот Antigravity.

Запуск: python tools/self_improve_gw.py [max_iterations] [init_prompt] [loop_dir]
Исполнитель — local-main (локальная Gemma, бесплатно), редактор — cloud-credits (gemini-flash).
Цель: проверить, учится ли программа на дешёвых моделях так же, как на Gemini Neon/Carbon.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import self_improve as si  # noqa: E402
from run_gateway import call  # noqa: E402

TIERS = {si.EXECUTOR_MODEL: "local-main", si.EDITOR_MODEL: "cloud-credits"}


def gateway_call(prompt: str, model: str, timeout: int = 1800) -> str | None:
    tier = TIERS[model]
    # 06.12.2026: шлюз перезапускают при слиянии кода (~1–3 мин недоступен) — повторы с паузами до ~10 мин
    for pause in (0, 30, 60, 120, 180, 240):
        if pause:
            time.sleep(pause)
        text, used, err = call(tier, prompt, 10000, timeout)
        if text and text.strip():
            return text
        print(f"  gateway fail ({tier}): {err}", flush=True)
    return None


si.agy_call = gateway_call
si.PARALLEL = 2  # локальная модель обслуживает запросы по очереди

if __name__ == "__main__":
    si.main()
