# Review of batch PG (wonders of the Americas and Oceania) - r11-rev-w2, 2026-11-28

Brief: `content\r11\REVIEW_BRIEF_R11.md`. All fixes made in `_work\gen_pg.py` and re-generated; `notes_PG.md` (row 21,
the true-home sentence, the source heading of item 21) updated by hand. `TECH_PLAN_R11.final` does NOT exist yet;
what must be re-run after the plan is in section 7.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_pg.py` | 24 written, no FALLBACK / PROVISIONAL (the plan holds TECH_HZ_THING_ASSEMBLIES: x48, cost_col 42) | same |
| `names_r11.py --batch PG` | 0 clashes | 0 clashes |
| `validate_r11.py staging\PG` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |
| `verify_pg.py` | ERRORS 0 | ERRORS 0 (it caught the rename until the notes' source heading followed) |

## 2. Rulings (decision 10 / the task + general)

- **Rothko Chapel** stays on the era-start technology `TECH_INFORMATION_LIFESTYLE` (allowed by the coordinator).
- **Potato Park and Guiana Space Centre** were 1.02 x and 1.01 x their era's median. Their technologies are live
  (round-7 pack / core), so no plan change moves their price; still, to stop a rounding or median re-tune from
  pushing them under the floor: Potato Park happiness +1 -> +2 (4.18 per 1,000, 1.20 x), Guiana gold 10 -> 14 (3.77,
  1.08 x). Re-checked after the change.
- **Value window**: all 20 World Wonders lie at 1.06-1.56 x the median (Guarani Missions 1.56 the highest; none above
  about 1.6).
- **Empire-wide effects**: only the Aerial Medical Service (National Wonder, Atomic) has one, `iGlobalHealth 1`; live
  precedents of its era: Human Rights Declaration (Atomic, +1 in every city), International Rice Research Institute
  (Atomic, +1). Everything else is local (`iTradeRoutes`, `iMaintenanceModifier`, `iWarWearinessModifier`, defence).
- Capstone, unit and re-home rulings: none in this batch.

## 3. Facts

Re-checked by a page-fetch helper (English Wikipedia, 2026-11-28, verbatim text):

| claim | finding | text now |
|---|---|---|
| Monte Alban: c. 500 BC, levelled ridge 400 m above the valley; 300 Danzantes; Building J arrow-shaped and askew, "perhaps to watch the sky"; Tomb 7, Caso 1932 | CONFIRMED (the astronomical reading only in the summarised part - the text already says "perhaps") | kept |
| Newark: leased to a country club from 1910; 1982 lunar alignment (18.6 years); World Heritage September 2023 | CONFIRMED; Hively and Horn and the day 19 not on Wikipedia but in the author's Ohio History Connection / NPS / DOI sources | kept |
| Citadelle: "some 900 metres above the plain" | page: the mountain is 900-910 m (altitude), not "above the plain" | "on the mountain called Bonnet a l'Eveque, some 900 metres high"; 1805-1820, Milot, never attacked, 1982 CONFIRMED |
| Las Lajas: deaf-mute Rosa; 1916-1949 | Rosa CONFIRMED; the page gives two end dates (1949 and 1953) | "begun on 1 January 1916 and took more than thirty years to build"; basilica 1954 CONFIRMED |
| Vostok: 16 December 1957, near the south geomagnetic pole, about 3,500 m, minus 89.2 C in July 1983 | CONFIRMED | kept |
| Rothko Chapel: de Menils 1964; Johnson, Barnstone, Aubry; 14 paintings; completed 1971; Broken Obelisk for King; Rothko died February 1970 | CONFIRMED | kept |
| Great Law of Peace: Peacemaker, Hiawatha, Jigonsaseh (Mother of Nations), Tadodaho, white pine Tree of Peace, Tuscarora 1722 | CONFIRMED; buried weapons, fifty chiefs and the clan mothers' role are not on Wikipedia but are in the author's two Haudenosaunee-made sources (Oneida Indian Nation page; NYSED unit written with Haudenosaunee educators) | kept, told as "the Haudenosaunee ... tell that" |
| Central Andean Railway: "In 1870"; Galera about 4,780 m; highest railway for more than a century | the page's intro says built 1871-1876, the January 1870 start only in its summarised part; Galera 4,783 CONFIRMED; "second highest" now CONFIRMED | "Around 1870"; kept the rest; "Many of its workers, many of them" -> "among them men from Chile and China" |
| Potato Park | the Wikipedia page does not exist (404); the author's ANDES and FAO pages (the communities' partners) stand; the text already avoids the disputed founding year ("around 2000") and area | kept |

The author's own two-source table (`factcheck_PG.md`) stands for everything else.

## 4. Text rules and living peoples

- **Rename**: "Haudenosaunee Grand Council" -> **"Great Law of Peace"** (display name only; Type and art id
  unchanged). The Grand Council is a living governing body that still meets (the pedia says so), and the round's
  rule forbids living organisations as item names. The Great Law of Peace is the Haudenosaunee's own name for the
  founding law the wonder celebrates (Oneida Indian Nation page title); name search: free. Pedia, strategy and art
  brief unchanged.
- Living traditions read with care: the Great Law pedia tells the story in the Haudenosaunee's own terms ("tell
  that") and gives the scholars' date range without a founding year; Pu'uhonua o Honaunau follows the National Park
  Service pages written with Hawaiian practitioners and describes the kapu without judgement; Pueblo Bonito says only
  that Pueblo and Navajo peoples hold Chaco as a sacred ancestral place; Potato Park follows the Quechua communities'
  partners (ANDES, FAO); Las Lajas is "by tradition"; the Guarani missions credit the Guarani's own art and language.
  Nothing to change.
- Other names kept: Aerial Medical Service (the historical name of 1928; today's service has another name), Royal
  Botanical Expedition (historical), Guiana Space Centre, Atacama Large Millimeter Array, Vostok Station, Snowy
  Mountains Scheme (places / facilities, like the core's Spaceport America or Amundsen-Scott); Rothko Chapel (a
  building).
- ASCII, no percent, no markup (asserted by the generator); no text ends on "leads to" or names an era; pedias
  128-160 words (Monte Alban and Las Lajas exactly 160, the top of the window); strategies without numbers.

## 5. Engine sense

Read against live neighbours (Amundsen-Scott South Pole Station for the `PrereqOrFeature` ice gate; core wonders with
`PrereqOrTerrain`): gates are live-used tags (`PrereqOrTerrain` hills / peaks / desert, `PrereqOrFeature` ice, `bWater`
+ `iMinAreaSize 10`, `bRiver`, `Bonus BONUS_POTATOES`); `bPower` (the wonder powers its city) on Snowy and Itaipu;
`MAPCATEGORY_EARTH`; no `ObsoleteTech`; WW `iConquestProb 100` + `bNukeImmune`, NW `iMaxPlayerInstances 1` +
`bNeverCapture`; prices = rule_WW / rule_NW at cost_col. Food: Puquios (5), Goldfields (4), Snowy (8) and Potato Park
(14) have per-turn food yields on Earth - an ordinary wonder yield (core wonders do the same), not a gift of food or
population; no space building here.

## 6. Art requests

48 rows; each brief names shape, material and setting; silhouettes all differ (platform, octagon, spiral well, basalt
islets, D-shaped house, adobe frieze, mission facade, lock, prow fortress, trestle, pipeline, church on a bridge,
crown of ribs, dam, ice core, octagon with obelisk, potato basket, buttressed dam, dish array, rocket, white pine,
lava wall, botanical plate, biplane). The two dams differ (curved dam in snowy mountains vs a buttressed wall with a
spillway chute). Nothing changed.

## 7. Open / to re-run after the plan is final

- **Great Law of Peace** (`BUILDING_HZ_HAUDENOSAUNEE_GRAND_COUNCIL`) sits on the round-11 technology
  `TECH_HZ_THING_ASSEMBLIES` (provisional cell x48, cost_col 42; National Wonder, no value floor). Re-run
  `gen_pg.py`, `verify_pg.py`, `validate_r11.py staging\PG` once the plan is final: the generator follows a moved
  cell and falls back to `TECH_PARLIAMENTS` by itself if the technology is dropped (it prints `FALLBACK:`).
- Everything else is on live technologies: nothing moves with the plan.
