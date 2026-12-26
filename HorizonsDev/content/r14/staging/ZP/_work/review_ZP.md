# Review of batch ZP (reviewer r14-rev-w, 2026-12-05)

## 1. Rebuild and re-check
| check | before | after |
|---|---|---|
| `gen_zp.py` | `ZP: 0 fault(s)` (7 wonders, ratios 1.05-1.20) | unchanged (no edit) |
| `names_r14.py --batch ZP` | 0 clashes (near: UNIT_ULUGH_BEG, a great person - different kind, plan noted it) | same |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | same |
| `cost_r14.py check` | 7 ok, 0 PRICE / WEAK | same |

## 2. Against the plan (W1)
All 7 main rows present; reserve Bayeux Tapestry rightly unused (no W1 row in `wonders_taken_by_threads.tsv`).
Tech homes: live, enabled, not bGlobal, columns 40-57, one per tech; all are the plan's.
Loose homes (decision 13 - stay unless a better live home exists):
- Copan on TECH_HERALDRY (51): kept. The stairway is a royal genealogy in emblem glyphs - lineage is what
  heraldry records; no better live tech at 51+.
- Templo Mayor on TECH_HZ_CORONATION_RITES (57): kept. Columns 57-60 offer nothing closer (Pious Endowments,
  Planned Towns are weaker fits); the texts make no coronation claim, so nothing is untrue.

## 3. Facts (all re-fetched by me, en.wikipedia.org article pages, 2026-12-05)
Every date, name and number of the seven pedias was found on the page the notes name: Mouseion (Ptolemy I / II,
salaried and untaxed, Strabo's board and servants, peripatos / exedra / oikos, Callimachus' Pinakes, Eratosthenes,
Homer editions, Aurelian 272); Ruwanwelisaya (c. 140 BC, Dutugemunu, Elara, illness, Mahavamsa, relics, 55 m,
1902 society, 103 m / 290 m, sixteen places); Gorgan (195 km, 30+ forts, loess bricks and kilns, 5 m ditch,
15,000-36,000, no ancient text, Alexander's Barrier, 2005 OSL + radiocarbon, late 5th / 6th c., White Huns
probably, Red Snake); Copan (62 steps, 10L-26, 2,200 glyphs = longest Maya text, 710, 738 capture and beheading
by Quirigua, 755 reinstalled and doubled, five seated statues, scrambled by the facade collapse, WHS 1980);
al-Qarawiyyin (Rawd al-Qirtas, 857 or 859, Kairouan, inheritance, Dawud ibn Idris 877 cedar inscription, Abu Inan
1349, Ibn Khaldun 1396, 1963, UNESCO / Guinness and the scholars' caveat); Templo Mayor (Huey Teocalli, 100 x 80 m,
after 1325, seven stages, Moctezuma I 1454, commemoration stone 1487 with two tlatoque, 1521, stones reused,
21 Feb 1978 CFE workers, 7,000+ objects); Ulugh Beg (1420s, c. 1428, 60+ invited, al-Kashi / Qadi Zada / Qushji,
Fakhri sextant partly in rock, 70.2 cm per degree, Zij-i Sultani 1437, ~1,000 stars, +25 s year, son c. 1449,
Vyatkin 1908). No quotations in the batch. Nothing rewritten.

## 4. Text rules
ASCII, no percent sign, no colon in names, pedias 138-155 words, strategies 1-2 sentences without digits
(generator checks, re-run). Living faiths (Ruwanwelisaya, al-Qarawiyyin) told from their tradition with "holds"
and "says" - respectful; Templo Mayor plain on sacrifice-free facts. No living persons, no brands.

## 5. Engine sense and balance
- Shape against live neighbours (BUILDING_PIR_E_NARAKI printed with `content\r3\showb.py`; round 11's PA shape):
  same tag set; every tag passes the validator's live tag paths; `iProductonModifier` is the live (misspelt) tag.
- Values 1.05-1.20 x era median (band 1.0-1.6). No food, no population.
- **Gorgan +15 percent defence in every city** (`iAllCityDefense`): live precedents in and around its era are
  many and stronger - Chichen Itza 25 (col 24), Heimdall Sanctuary 20 (36), Archimedes' Workshop 10 (36),
  Pir-e Naraki 25 (43), Walls of Benin 15 (48), Seti Pir 15 (49), Alhambra 30 (64). 15 at col 44 is at the low
  end: accepted unchanged.
- Religious gates (Buddhism + Buddhist Temple; Islam only, as round 11's Hejaz Railway) - round-11 house shape,
  decision 13 allows: accepted.
- Substitutes for plan effects with no tag (Ulugh Beg's free Great Scientist -> GP points 3 + research; Gorgan's
  fewer spawns -> defence / bombard / experience; Copan's legitimacy -> happiness; Qarawiyyin's free university ->
  local research, no `FreeBuilding`): all sensible and local; accepted. (A free specialist tag,
  `FreeSpecialistCounts`, exists for the Mouseion's "free scholar"; the two Scientist slots are an acceptable
  reading - not changed.)
- Crowding: TECH_HZ_NAKED_EYE_OBSERVATORIES now carries three observatory wonders (Uraniborg, Maragheh, Ulugh Beg) -
  thematically right, noted only.

## 6. Art requests
14 rows (icon + splash each), each brief names shape, material, setting; silhouettes differ (colonnade, stupa dome,
brick wall + fort, carved stair, arcaded courtyard + minaret, twin-shrine pyramid, buried meridian arc). No
emblems, flags or likenesses (Copan's seated rulers are 8th-century statues). No change.

## Open
Nothing. The Mouseion sits beside the core Great Library (the Library of Alexandria in all but name) - the plan
chose it knowingly; a subject overlap, not a name clash.
