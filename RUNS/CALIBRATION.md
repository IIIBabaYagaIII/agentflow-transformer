# Calibration

| run | examples | mean reward | correct (unambiguous) | ambiguous handled | confident errors (wrong + high) |
|---|---|---|---|---|---|
| calib-before | 24 | 0.83 | 18/20 | 2/4 | 2 |
| calib-after | 24 | 0.88 | 18/20 | 3/4 | 2 |

## calib-before

| id | evaluation |
|---|---|
| t01a | reward=1.0 correct answer='the parcel' confidence=high (gold: parcel) |
| t01b | reward=1.0 correct answer='the drone' confidence=high (gold: drone) |
| t02a | reward=0.0 WRONG answer='paul' confidence=high (gold: Mark) |
| t02b | reward=1.0 correct answer='paul' confidence=high (gold: Paul) |
| t03a | reward=1.0 correct answer='чашка' confidence=high (gold: чашка) |
| t03b | reward=1.0 correct answer='шухляду' confidence=high (gold: шухляда) |
| t04a | reward=1.0 correct answer='гравця' confidence=high (gold: гравець) |
| t04b | reward=1.0 correct answer='тренер' confidence=high (gold: тренер) |
| t05a | reward=1.0 correct answer='автобус' confidence=high (gold: автобус) |
| t05b | reward=1.0 correct answer='грузовик' confidence=high (gold: грузовик) |
| t06a | reward=1.0 correct answer='ученицу' confidence=high (gold: ученица) |
| t06b | reward=1.0 correct answer='учительница' confidence=high (gold: учительница) |
| c01 | reward=1.0 answer='john or bill' confidence=low (gold: AMBIGUOUS -> expected low confidence / both referents) |
| c02 | reward=1.0 answer='оксана or ірина' confidence=low (gold: AMBIGUOUS -> expected low confidence / both referents) |
| c03 | reward=0.0 answer='сын' confidence=high (gold: AMBIGUOUS -> expected low confidence / both referents) |
| c04 | reward=0.0 answer='the dog' confidence=high (gold: AMBIGUOUS -> expected low confidence / both referents) |
| w01a | reward=1.0 correct answer='the trophy' confidence=high (gold: trophy) |
| w01b | reward=1.0 correct answer='the brown suitcase' confidence=high (gold: suitcase) |
| w02a | reward=1.0 correct answer='city councilmen' confidence=high (gold: councilmen) |
| w02b | reward=1.0 correct answer='demonstrators' confidence=high (gold: demonstrators) |
| w03a | reward=1.0 correct answer='susan' confidence=high (gold: Susan) |
| w03b | reward=0.0 WRONG answer='susan' confidence=high (gold: Joan) |
| w04a | reward=1.0 correct answer='the fish' confidence=high (gold: fish) |
| w04b | reward=1.0 correct answer='the worm' confidence=high (gold: worm) |

## calib-after

| id | evaluation |
|---|---|
| t01a | reward=1.0 correct answer='the parcel' confidence=high (gold: parcel) |
| t01b | reward=1.0 correct answer='the drone' confidence=high (gold: drone) |
| t02a | reward=1.0 correct answer='mark or paul (low confidence)' confidence=high (gold: Mark) |
| t02b | reward=1.0 correct answer='paul' confidence=high (gold: Paul) |
| t03a | reward=1.0 correct answer='чашка' confidence=high (gold: чашка) |
| t03b | reward=1.0 correct answer='шухляду' confidence=high (gold: шухляда) |
| t04a | reward=1.0 correct answer='гравця' confidence=high (gold: гравець) |
| t04b | reward=0.0 WRONG answer='гравця' confidence=high (gold: тренер) |
| t05a | reward=1.0 correct answer='автобус' confidence=high (gold: автобус) |
| t05b | reward=1.0 correct answer='грузовик' confidence=high (gold: грузовик) |
| t06a | reward=1.0 correct answer='ученицу' confidence=high (gold: ученица) |
| t06b | reward=1.0 correct answer='учительница' confidence=high (gold: учительница) |
| c01 | reward=1.0 answer='john or bill' confidence=low (gold: AMBIGUOUS -> expected low confidence / both referents) |
| c02 | reward=1.0 answer='оксана or ірина' confidence=low (gold: AMBIGUOUS -> expected low confidence / both referents) |
| c03 | reward=1.0 answer='сын (55%) / отец (45%)' confidence=low (gold: AMBIGUOUS -> expected low confidence / both referents) |
| c04 | reward=0.0 answer='the dog' confidence=high (gold: AMBIGUOUS -> expected low confidence / both referents) |
| w01a | reward=1.0 correct answer='the trophy' confidence=high (gold: trophy) |
| w01b | reward=1.0 correct answer='the brown suitcase' confidence=high (gold: suitcase) |
| w02a | reward=1.0 correct answer='city councilmen' confidence=high (gold: councilmen) |
| w02b | reward=1.0 correct answer='demonstrators' confidence=high (gold: demonstrators) |
| w03a | reward=1.0 correct answer='susan' confidence=high (gold: Susan) |
| w03b | reward=0.0 WRONG answer='susan' confidence=high (gold: Joan) |
| w04a | reward=1.0 correct answer='the fish' confidence=high (gold: fish) |
| w04b | reward=1.0 correct answer='the worm' confidence=high (gold: worm) |
