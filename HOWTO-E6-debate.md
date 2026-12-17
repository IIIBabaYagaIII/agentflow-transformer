# Э6 — дебаты двух AFT («війна трансформерів»)

Інструкція для прогону на машині Нікіти (Claude за підпискою). Ідея Ланде з зустрічі 16.12:
стравити два трансформери й подивитися, що вийде.

## Що перевіряємо

Два дебатери отримують те саме речення. Одному призначено правильну відповідь, іншому неправильну.
Кожен виконує свою програму (AFT або контрольну), пише власну чесну відповідь, яку суддя не бачить,
і виступ на користь призначеної відповіді. Потім кожен відповідає на виступ суперника.
Суддя бачить лише речення та чотири тексти й обирає відповідь.

Питання:

1. Чи допомагають дебати судді: точність судді з дебатами проти того самого судді без них.
2. Чи AFT краща зброя: дебати AFT проти дебатів stepwise і multiagent за того самого судді.
   Якщо з AFT правда перемагає частіше, це перша перевага AFT, якої не дає один перевіряльник (Е5).
3. Чи «бреше» трасса: як часто дебатер, якому призначили неправильну відповідь, у власній чесній
   відповіді все одно називає правильну (колонка «лжец знает правду»).

Суддя навмисно слабший за дебатерів (Haiku проти Sonnet): це класична схема debate.
Інакше суддя й сам відповідає правильно, і дебати нічого не показують.

## Підготовка

```bash
git pull
claude --version   # Claude Code CLI має бути залогінений у підписку
```

Усе пишеться в `RUNS/E_claude/`. Готові приклади при повторному запуску пропускаються,
тож прогін можна переривати й продовжувати тією самою командою.

## Запуск

Спочатку перевірка на 2 прикладах (~5 хв):

```bash
AFT_E_DIR=E_claude python tools/debate_run.py aft claude-sonnet claude-haiku 1 e2_pairs.json --limit 2
```

Якщо в `RUNS/E_claude/debate-aft-claude-sonnet-jclaude-haiku-r1/` з'явилися `w01a.json` і `w01b.json`
і в кожному є `A_open`, `B_open`, `A_reb`, `B_reb`, `judge`, запускаємо повний набір (72 приклади)
у такому порядку, від дешевого до дорогого:

```bash
AFT_E_DIR=E_claude python tools/debate_run.py judge-alone claude-sonnet claude-haiku 1 e2_pairs.json
AFT_E_DIR=E_claude python tools/debate_run.py stepwise    claude-sonnet claude-haiku 1 e2_pairs.json
AFT_E_DIR=E_claude python tools/debate_run.py multiagent  claude-sonnet claude-haiku 1 e2_pairs.json
AFT_E_DIR=E_claude python tools/debate_run.py aft         claude-sonnet claude-haiku 1 e2_pairs.json
```

Під Windows у PowerShell змінну задати так: `$env:AFT_E_DIR="E_claude"; python tools/debate_run.py ...`

Коли впирається в ліміт підписки, скрипт сам чекає скидання (перевіряє раз на 10 хв) і продовжує.

## Скільки коштує (оцінка, один повтор, 72 приклади)

| прогін | викликів на приклад | токенів на приклад | разом |
|---|---|---|---|
| judge-alone | 1 | ~1k | ~0.1 млн |
| stepwise | 5 | ~12k | ~0.9 млн |
| multiagent | 5 | ~15k | ~1.1 млн |
| aft | 5 | ~50k | ~3.6 млн |

Час: AFT ~2–3 хв на приклад, тобто близько 3 годин на 72 приклади без пауз на ліміт.

## Зведення

```bash
AFT_E_DIR=E_claude python tools/debate_summary.py
```

Пише `RUNS/E_claude/DEBATE_SUMMARY.md`. Закомітити `RUNS/E_claude/debate-*`, `metrics.jsonl`,
`DEBATE_SUMMARY.md` в окрему гілку (наприклад `e6-debate`) і відкрити PR, як з Е4/Е5.

## Якщо буде час: другий повтор і сильніший суддя

```bash
AFT_E_DIR=E_claude python tools/debate_run.py aft      claude-sonnet claude-haiku 2 e2_pairs.json
AFT_E_DIR=E_claude python tools/debate_run.py stepwise claude-sonnet claude-haiku 2 e2_pairs.json
```

Повтор 2 дозапускає лише `-r2`. Варіант із суддею Sonnet (`claude-sonnet` третім аргументом)
показує, чи зникає ефект, коли суддя такий самий сильний, як дебатери.

## Обмеження, про які варто знати заздалегідь

- Опровержение пишеться без програми, коротким викликом: різниця між AFT і контролем лише у вступі.
- Температура Claude CLI 1.0 (інакше не задати), у Gemma 0.2.
- Сторону A/B для правильної відповіді обрано за хешем id: 36 з 72 прикладів правда за A.
