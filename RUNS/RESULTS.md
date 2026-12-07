# Results

## claude

| id | split | gold | answer | correct | confidence | leakage |
|---|---|---|---|---|---|---|
| w01a | train | trophy | trophy | yes | medium | 0 |
| w01b | train | suitcase | suitcase | yes | medium | 0 |
| w02a | train | councilmen | councilmen | yes | medium | 0 |
| w02b | train | demonstrators | demonstrators | yes | medium | 0 |
| w03a | validation | Susan | susan | yes | medium | 0 |
| w03b | validation | Joan | joan | yes | medium | 0 |
| w04a | validation | fish | fish | yes | medium | 0 |
| w04b | validation | worm | worm | yes | medium | 0 |
| u01a | train | ноутбук | ноутбук | yes | medium | 0 |
| u01b | train | рюкзак | рюкзак | yes | medium | 0 |
| u02a | train | Олена | олена; їх -> гроші | yes | None | 0 |
| u02b | train | Марія | марії (medium confidence; олена is the weaker alternative at about 039); їх -> гроші | yes | None | 0 |
| r01a | train | чемпион | чемпион | yes | medium | 0 |
| r01b | train | новичок | новичок (новичка) | yes | medium | 0 |
| u03a | validation | кіт | кіт | yes | medium | 0 |
| u03b | validation | щур | щура | yes | None | 0 |
| r02a | validation | мама | мама | yes | medium | 0 |
| r02b | validation | дочка | дочку | yes | None | 0 |
| r03a | validation | полка | полку | yes | medium | 0 |
| r03b | validation | стена | стену (стена; альтернатива: полку, confidence low) | yes | low | 0 |

- classic train: 4/4
- classic validation: 4/4
- new train: 6/6
- new validation: 6/6

## gemini

| id | split | gold | answer | correct | confidence | leakage |
|---|---|---|---|---|---|---|
| w01a | train | trophy | trophy | yes | high | 0 |
| w01b | train | suitcase | suitcase | yes | high | 0 |
| w02a | train | councilmen | the city councilmen | yes | high | 0 |
| w02b | train | demonstrators | the demonstrators | yes | None | 0 |
| w03a | validation | Susan | susan | yes | high | 0 |
| w03b | validation | Joan | joan | yes | high | 0 |
| w04a | validation | fish | fish | yes | None | 0 |
| w04b | validation | worm | worm | yes | high | 0 |
| u01a | train | ноутбук | ноутбук | yes | high | 0 |
| u01b | train | рюкзак | рюкзак | yes | high | 0 |
| u02a | train | Олена | олена | yes | high | 0 |
| u02b | train | Марія | марії | yes | high | 0 |
| r01a | train | чемпион | чемпион | yes | high | 0 |
| r01b | train | новичок | новичка | yes | high | 0 |
| u03a | validation | кіт | кіт | yes | high | 0 |
| u03b | validation | щур | щура | yes | high | 0 |
| r02a | validation | мама | мама | yes | high | 0 |
| r02b | validation | дочка | дочку | yes | high | 0 |
| r03a | validation | полка | полку | yes | high | 0 |
| r03b | validation | стена | стену | yes | high | 0 |
| h01 | train | арфа | арфа | yes | high | 0 |
| h02 | train | сестра | сестра | yes | high | 0 |
| h03 | train | Віктор | віктор | yes | high | 0 |
| h04 | validation | Андрей | андрей | yes | high | 0 |
| h05 | validation | скрипалька | скрипалька | yes | None | 0 |
| h06 | validation | директор | директор | yes | None | 0 |

- classic train: 4/4
- classic validation: 4/4
- new train: 6/6
- new validation: 6/6
- hard train: 3/3
- hard validation: 3/3

## gemini-flash

| id | split | gold | answer | correct | confidence | leakage |
|---|---|---|---|---|---|---|
| w01a | train | trophy | trophy | yes | high | 0 |
| w01b | train | suitcase | suitcase | yes | high | 0 |
| w02a | train | councilmen | city councilmen | yes | high | 0 |
| w02b | train | demonstrators | demonstrators | yes | high | 0 |
| w03a | validation | Susan | susan | yes | high | 0 |
| w03b | validation | Joan | joan | yes | high | 0 |
| w04a | validation | fish | the fish | yes | high | 0 |
| w04b | validation | worm | worm | yes | high | 0 |
| u01a | train | ноутбук | ноутбук | yes | high | 0 |
| u01b | train | рюкзак | рюкзак | yes | high | 0 |
| u02a | train | Олена | олена, їх -> гроші | yes | high | 0 |
| u02b | train | Марія | марія | yes | high | 0 |
| r01a | train | чемпион | чемпион | yes | high | 0 |
| r01b | train | новичок | новичка | yes | high | 0 |
| u03a | validation | кіт | кіт | yes | high | 0 |
| u03b | validation | щур | щур | yes | high | 0 |
| r02a | validation | мама | мама | yes | high | 0 |
| r02b | validation | дочка | дочку | yes | high | 0 |
| r03a | validation | полка | полку | yes | high | 0 |
| r03b | validation | стена | стену | yes | high | 0 |
| h01 | train | арфа | арфа | yes | high | 0 |
| h02 | train | сестра | сестра | yes | high | 0 |
| h03 | train | Віктор | віктора | yes | high | 0 |
| h04 | validation | Андрей | андрей | yes | high | 0 |
| h05 | validation | скрипалька | скрипалька | yes | high | 0 |
| h06 | validation | директор | директор | yes | high | 0 |

- classic train: 4/4
- classic validation: 4/4
- new train: 6/6
- new validation: 6/6
- hard train: 3/3
- hard validation: 3/3

## gemma-local

| id | split | gold | answer | correct | confidence | leakage |
|---|---|---|---|---|---|---|
| w01a | train | trophy | suitcase | NO | low | 0 |
| w01b | train | suitcase | suitcase | yes | medium | 0 |
| w02a | train | councilmen | councilmen or demonstrators | yes | low | 0 |
| w02b | train | demonstrators | demonstrators | yes | low | 0 |
| w03a | validation | Susan | susan | yes | high | 0 |
| w03b | validation | Joan | susan | NO | medium | 0 |
| w04a | validation | fish | fish (05) / worm (05) | yes | low | 0 |
| w04b | validation | worm | the worm | yes | medium | 0 |
| u01a | train | ноутбук | ноутбук | yes | high | 0 |
| u01b | train | рюкзак | рюкзак | yes | high | 0 |
| u02a | train | Олена | олена or марія | yes | low | 0 |
| u02b | train | Марія | олена or марія | yes | low | 0 |
| r01a | train | чемпион | чемпион | yes | high | 0 |
| r01b | train | новичок | чемпион or новичка | yes | low | 0 |
| u03a | validation | кіт | щура (with low confidence due to competition with кіт) | yes | low | 0 |
| u03b | validation | щур | щура | yes | medium | 0 |
| r02a | validation | мама | мама | yes | medium | 0 |
| r02b | validation | дочка | дочка | yes | medium | 0 |
| r03a | validation | полка | полку / стену | yes | low | 0 |
| r03b | validation | стена | стену (primary) / полку (secondary) | yes | low | 0 |
| h01 | train | арфа | арфі | yes | medium | 0 |
| h02 | train | сестра | сестра / подруги | yes | low | 0 |
| h03 | train | Віктор | ігор or віктора | yes | low | 0 |
| h04 | validation | Андрей | андрей | yes | medium | 0 |
| h05 | validation | скрипалька | скрипалька | yes | high | 0 |
| h06 | validation | директор | директор or бухгалтер | yes | low | 0 |

- classic train: 3/4
- classic validation: 3/4
- new train: 6/6
- new validation: 6/6
- hard train: 3/3
- hard validation: 3/3

## gemma-v0

| id | split | gold | answer | correct | confidence | leakage |
|---|---|---|---|---|---|---|
| w01a | train | trophy | trophy | yes | medium | 0 |
| w01b | train | suitcase | trophy | NO | high | 0 |
| w02a | train | councilmen | councilmen (055) / demonstrators (045) | yes | medium | 0 |
| w02b | train | demonstrators | demonstrators | yes | high | 0 |
| w03a | validation | Susan | susan | yes | high | 0 |
| w03b | validation | Joan | susan | NO | high | 0 |
| w04a | validation | fish | the fish | yes | high | 0 |
| w04b | validation | worm | the worm | yes | high | 0 |

- classic train: 3/4
- classic validation: 3/4

## gemma-v5

| id | split | gold | answer | correct | confidence | leakage |
|---|---|---|---|---|---|---|
| w01a | train | trophy | the trophy | yes | high | 0 |
| w01b | train | suitcase | the brown suitcase | yes | high | 0 |
| w02a | train | councilmen | councilmen | yes | high | 0 |
| w02b | train | demonstrators | demonstrators | yes | high | 0 |
| w03a | validation | Susan | susan | yes | high | 0 |
| w03b | validation | Joan | susan | NO | high | 0 |
| w04a | validation | fish | the fish | yes | high | 0 |
| w04b | validation | worm | the worm | yes | high | 0 |

- classic train: 4/4
- classic validation: 3/4

## groq

| id | split | gold | answer | correct | confidence | leakage |
|---|---|---|---|---|---|---|

