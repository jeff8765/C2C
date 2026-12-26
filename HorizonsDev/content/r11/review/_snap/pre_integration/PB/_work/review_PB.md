# Review of batch PB - wonders of South and Southeast Asia (r11-rev-w1, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`; decision 10: "PB: accepted as handed back". Every change went through
`_work\gen_pb.py` (lines marked `review r11-rev-w1`); no generated file edited by hand; no Type or art id changed.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_pb.py` | 20 WW + 4 NW written, technology source `plan`, no PROVISIONAL line | same |
| `names_r11.py --batch PB` | 0 clash(es) | 0 clash(es) |
| `validate_r11.py staging\PB` (now with city names and space caps) | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `verify_pb.py` | VERIFY PB: ERRORS 0 WARNINGS 0 | VERIFY PB: ERRORS 0 WARNINGS 0 |

All 24 items stand on LIVE technologies (columns 35-117): nothing in this batch depends on the round-11 plan. The
re-run with the newer validator showed no new finding (the city-name clash "Ayutthaya" had already been fixed by
the author as "Port of Ayutthaya").

## 2. Rulings

- **Value window.** Every World Wonder lies between 1.02 x and 1.29 x its era's core median (after the edits:
  Kailasa 1.17, Ananda 1.28, Global Vipassana Pagoda 1.06).
- **Seven religious monuments must differ** (task). Before: Ajanta, Kailasa, Ananda were all "culture + happiness
  + Great Person points (+ visitors)", and the Global Vipassana Pagoda was the Istiqlal Mosque's effect plus two
  health. Now each has its own leading effect:

  | wonder | leading effect now | change |
  |---|---|---|
  | Ajanta Caves | culture with a culture bonus, Great Artist points (the murals) | none |
  | Kailasa Temple | culture, production, Great Engineer points (cut from one rock) | +1 happy -> production 3 |
  | Ananda Temple | happiness, 2 Priest slots, Great Prophet points (the monks of Bagan) | + 2 SPECIALIST_PRIEST |
  | Punakha Dzong | lower maintenance and defence (fortress, monastery, seat of government) | none |
  | Kuthodaw Pagoda | research and education with culture (the canon in stone) | none |
  | Istiqlal Mosque | the most happiness, culture, visitors (a congregation of over 100,000) | none |
  | Global Vipassana Pagoda | health, happiness and less crime (silent meditation) | culture 15 -> 10, +3 health (was 2), -15 crime per turn (live precedents: Magna Carta, Westminster Hall), tourism 10 -> 6 |

  Strategy texts of the three changed wonders rewritten to match.
- **Empire-wide effects** (both on National Wonders), precedents named in `notes_PB.md` 7: Hospitals of
  Jayavarman +1 health in all cities - Mansuri Bimaristan (round 7, the same TECH_HZ_INFIRMARIES) and Lazzaretto
  Vecchio (Medieval); Gross National Happiness +1 happiness in all cities - no Information-era building gives it,
  but five buildings of the Atomic era before it do (Amnesty International, Human Rights Declaration, Bird's Nest
  Stadium; Electronic Gaming League, Centers for Disease Control). Kept: a modest line already given one era
  earlier by cheaper buildings.
- **Traditional attributions** (Grand Anicut to Karikala, the Culavamsa's saying of Parakramabahu, Kailasa to
  Krishna I / "Elapura taken to be Ellora") stay worded as tradition, as the ruling asks.
- No capstone, unit or re-home in this batch.

## 3. Facts

The author's fact check (`factcheck_PB.md`) re-checked every claim of the 24 texts against two sources and marked
no line REVIEW / VERIFY / memory; the three ONE-SOURCE lines are worded with care (Culavamsa "puts into his
mouth", the 45 m dome for 1945, the Say Fong charter as a paraphrase). Re-read for claims outside that table:
none found. One new question, checked: whether Bhutan's Gross National Happiness Commission still exists
(helper report `content\r11\research\factfetch\fetch_060_a480de19e7.md`: Wikipedia still calls it "the body
charged with implementing GNH"; no dissolution found) - so an item NAMED after it would name a possibly living
body. Display name changed to "Gross National Happiness" (free in `names_r11.py`); the text keeps its history.

## 4. Quotations

None (wonder texts carry no quotation; the Bhutan constitution's Article 9 is paraphrased, not quoted).

## 5. Text rules

ASCII, no percent sign, no markup, no era names, no "leads to", Strategy texts without numbers. Living faiths
(Buddhist, Hindu, Islamic monuments) are described in their own terms. No living private person (S. N. Goenka d.
2013; the president who inaugurated the Vipassana pagoda and the Bhutanese kings are not named). Item names kept
that are or were bodies: "Planning Commission of India" (replaced in 2015 by a new body: historical name);
"Delhi Metro", "Marina Barrage", "Thumba Rocket Station" name works and places, not their operators.

## 6. Engine sense and art

The XML follows live wonders (pattern of the batch's own validated entries; `bRiver`, `bWater`, the one-time
`ConstructCondition` population gate of the Delhi Metro, `RiverPlotYieldChanges`, `iFoodKept`,
`PROPERTY_HZ_PREPAREDNESS` are all live). No space building, no food or population gift beyond the canal / tank
food yields that live irrigation wonders give. Art: every icon and splash brief starts with "era; place;" and
says shape, material and setting; the religious monuments differ in silhouette (cave window in a cliff / temple
in a pit / white terraced temple with gilded spire / white dzong between rivers / rows of shrines round a stupa /
dome with one minaret / golden bell pagoda). No change needed.

## 7. Open

Nothing. The batch does not depend on the plan; after `TECH_PLAN_R11.final` a plain re-run of `gen_pb.py`,
`validate_r11.py staging\PB` and `verify_pb.py` is enough (prices of live technologies do not move).
