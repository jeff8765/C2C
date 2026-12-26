# Review of batch ST (round 16 "Sunward") - r16-rev-x, 2026-12-08

Validator before `ERRORS: 0  WARNINGS: 0`, after the same (nothing changed in ST).

33 buildings read from the staged XML with a parser: First Field 1, stage markers 5, research 8, industry 6 +
receivers 6, mirrors 5, feed ledger + feedstock 2. All iCost -1, bNeverCapture, bNukeImmune, no PrereqTech.

| check | verdict | source |
|---|---|---|
| research numbers | CommerceChanges research 600 x bit (B1 600 ... B128 76,800); GlobalCommerceModifiers research from B4 (1 %) to B128 (32 %) = floor(P / 4) percent - as plan D | XML |
| industry | RECTENNA_Bn: +80 x n hammers and +n % production; B1-B32 | XML |
| receivers / feedstock never on Earth | PROVEN: a FreeBuilding is put into a city only if `isValidBuildingLocation`, which checks the building's map categories against the city plot; the receivers and the feedstock list exactly the seven space categories | CvPlayer.cpp 13648-13672, CvCity.cpp `setFreeBuilding` / `isValidBuildingLocation` |
| a free building leaves when the marker goes | PROVEN: count 0 -> `setFreeBuilding(false)` in every city | CvPlayer.cpp 13664-13668 |
| commerce order | index 1 = research, 2 = culture (First Field +50 culture) | |
| texts | stage names with a dash (R13-COLON); facts (Goldstone 1975 ~30 kW at ~1.5 km; IKAROS 14 m square sail; Oberth 1923; Znamya 2 1993) match fetched pages | SF / MF `_work\web` |

Found: the Mirror Beam pedia tells Oberth 1923 and the Znamya 2 spot of 1993, which three live texts and SF's
"Mirrors over Mars" also told; I moved the STORY to other details (see review_SF), the marker pedia stays.

Open: whether `changeHasBuilding` from a FreeBuilding satisfies the Cohort's `PrereqAndBuildings` in every `canTrain`
path is FIXLIST R1 (r16-rev-py).
