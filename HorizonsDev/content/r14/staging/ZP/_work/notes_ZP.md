# Batch ZP - round 14 "Cavalcade", Part III, plan rows W1 (Classical + Medieval World Wonders)

Author r14-wonder-a, 2026-12-05. Generator `_work\gen_zp.py` (the table) + `_work\wlib_r14w.py` (writer and
batch checks, identical copy in ZQ and ZR). Files: `Modules\Horizons\Horizons_ZP_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_ZP_CIV4GameText.xml`, `_work\art_ZP.tsv` (icon + splash per wonder),
`_work\table_zp.md`.

## What was made (copied from `_work\table_zp.md`)

| name | Type | technology (live col / cost col) | era | iCost | value / 1000 (median, ratio) | effect |
|---|---|---|---|---|---|---|
| Mouseion of Alexandria | BUILDING_HZ_MOUSEION_OF_ALEXANDRIA | TECH_HZ_ACADEMIES (40 / 36) | Classical | 1458 | 9.60 (7.97, 1.20) | salaried scholars: research 5 +10 percent, culture 2, 2 Scientist slots, Great Scientist 3, education |
| Ruwanwelisaya | BUILDING_HZ_RUWANWELISAYA | TECH_PHILOSOPHY (41 / 37) | Classical | 1512 | 9.27 (7.97, 1.16) | culture 6, gold 2, +2 happy (+1 state religion), +25 percent trade route yield, Great Prophet 2, pilgrims; Buddhism + Buddhist Temple |
| Great Wall of Gorgan | BUILDING_HZ_GREAT_WALL_OF_GORGAN | TECH_HZ_MILITARY_TREATISES (44 / 40) | Classical | 1680 | 9.43 (7.97, 1.18) | +50 percent defence here, +15 percent in every city, +25 bombard defence, +2 experience, +1 health, production 2, Great General 2 |
| Hieroglyphic Stairway of Copan | BUILDING_HZ_HIEROGLYPHIC_STAIRWAY | TECH_HERALDRY (51 / 45) | Medieval | 1992 | 7.86 (6.71, 1.17) | culture 8, +2 happy, Great Artist 3, visitors |
| University of al-Qarawiyyin | BUILDING_HZ_AL_QARAWIYYIN | TECH_EDUCATION (55 / 48) | Medieval | 2208 | 7.39 (6.71, 1.10) | research 6 +10 percent, culture 4, 1 Scientist 1 Priest slot, Great Scientist 2, education; Islam in the city |
| Templo Mayor | BUILDING_HZ_TEMPLO_MAYOR | TECH_HZ_CORONATION_RITES (57 / 49) | Medieval | 2280 | 7.12 (6.71, 1.06) | culture 8, production 2, +2 happy, Great Prophet 2, visitors; stone +50 percent toward it |
| Ulugh Beg Observatory | BUILDING_HZ_ULUGH_BEG_OBSERVATORY | TECH_HZ_NAKED_EYE_OBSERVATORIES (57 / 49) | Medieval | 2280 | 7.02 (6.71, 1.05) | research 6 +15 percent, 2 Scientist slots, Great Scientist 3, education |

All seven names claimed for ZP with `names_r14.py --mine ZP` (Type=name pairs); `--batch ZP`: 0 clashes.
Every tech is live, enabled, not bGlobal (checked by the generator against every `*TechInfos*.xml` of the game),
column 40-57; one wonder per tech. Shape: `HZ\staging\PA\_work\gen_pa.py` (MovieDefineTag for the splash,
cost ratings 2/0/1/2, iAsset 10, iConquestProb 100, bNukeImmune, culture CommerceChangeDoubleTimes 1000).

## Checks (last runs)
- `python gen_zp.py` -> `ZP: 0 fault(s)` (plan coverage, tech homes, price, strength 1.0-1.6 x median, texts).
- `validate_r14.py staging\ZP` -> `ERRORS: 0  WARNINGS: 0`.
- `cost_r14.py check staging\ZP` -> 7 ok, 0 PRICE / WEAK lines.

## Plan rows (W1) and decisions
- All 7 main rows written. Reserve Bayeux Tapestry not written: `plan\wonders_taken_by_threads.tsv` (52 rows,
  present at the last run) lists none of the W1 rows. The generator re-checks the file at every run.
- Ruwanweliseya -> written "Ruwanwelisaya", the spelling of the fetched page (the plan form is a variant).
- Empire-wide effect: only Gorgan's `iAllCityDefense` 15. Live Classical precedents: Heimdall Sanctuary
  (TECH_SHIP_BUILDING, col 36, 20) and Pir-e Naraki (TECH_SANITATION, col 43, 25). Everything else is local.
- Plan effects not taken, and why:
  - Ulugh Beg "free great scientist": no building tag grants a Great Person; given Great Scientist points 3 and a
    research bonus instead.
  - Qarawiyyin "cheaper universities / free university": `FreeBuilding` would give a University to EVERY city
    (too strong for Medieval, no precedent); local research / education instead. Gated on Islam only
    (`PrereqReligion`, no mosque needed), as round 11's Hejaz Railway: it was founded as a mosque.
  - Gorgan "fewer barbarian / animal spawns": no building tag for it; defence, bombard defence and experience.
    The canal is the +1 health.
  - Copan "legitimacy (less unhappiness from the palace's city)": no such tag; +2 happiness.
  - Ruwanwelisaya "gold from trade routes": +25 percent trade route yield + gold 2. Gated like round 11's
    religious wonders: `ReligionType` + `PrereqReligion` Buddhism + a Buddhist Temple in the city.
  - Templo Mayor: tech home TECH_HZ_CORONATION_RITES is the plan's (loose fit); the texts make no claim about
    coronations. Stone speeds its building (BonusProductionModifiers, as PA's Meroe).
- The strategy texts give no numbers; the effect column above is for the coordinator.

## Sources (all fetched 2026-12-05 through the Wikipedia API, plain-text extract of the whole article)
| wonder | page | facts used |
|---|---|---|
| Mouseion | https://en.wikipedia.org/wiki/Mouseion | Ptolemy I / II, "arguably included the Library", salaried + no taxes, Strabo (board, servants, walk, exedra, dining hall), Callimachus Pinakes, Eratosthenes circumference, Homer editions, Aurelian 272 |
| Ruwanwelisaya | https://en.wikipedia.org/wiki/Ruwanwelisaya | Maha Thupa, c. 140 BC, Dutugemunu after war with Elara, died of illness before completion, Mahavamsa account, relics, 55 m original, renovations, Chola damage, 19th-c. wilderness, 1902 society, 103 m / 290 m, 16 places of veneration |
| Gorgan | https://en.wikipedia.org/wiki/Great_Wall_of_Gorgan | 195 km, 30+ forts, Caspian / mountains narrowing, loess fired bricks and kilns, 5 m water ditch, garrison 15,000-36,000 (model), no ancient text, Alexander's Barrier, 2005 OSL + radiocarbon -> late 5th / 6th c., White Huns (probably), Red Snake |
| Copan stairway | https://en.wikipedia.org/wiki/Cop%C3%A1n | 62 steps, Structure 10L-26, ~2,200 glyphs = longest Maya text, built 710 by Uaxaclajuun Ub'aah K'awiil, his capture and decapitation 738 (Quirigua), renewal and reinstallation 755 by K'ak' Yipyaj Chan K'awiil, doubled, five seated statues, scrambled by collapse, World Heritage 1980 |
| al-Qarawiyyin | https://en.wikipedia.org/wiki/University_of_al-Qarawiyyin | Fatima al-Fihri 857/859 per Rawd al-Qirtas (Ibn Abi Zar), Kairouan family, doubt + Dawud ibn Idris inscription 877, teaching circles, library by Abu Inan 1349, Ibn Khaldun's copy 1396, state university 1963, UNESCO / Guinness claim and scholars' caveat |
| Templo Mayor | https://en.wikipedia.org/wiki/Templo_Mayor | Huey Teocalli, Huitzilopochtli + Tlaloc twin shrines, 100 x 80 m, after 1325, seven temples, Moctezuma I 1454, sixth temple / Ahuitzotl / commemoration stone 1487, destroyed 1521, stones reused, 21 Feb 1978 CFE workers and the Coyolxauhqui disk, 7,000+ objects |
| Ulugh Beg Observatory | https://en.wikipedia.org/wiki/Ulugh_Beg_Observatory | 1420s, finished c. 1428, al-Kashi / Qadi Zada / Qushji, over 60 invited, Fakhri sextant partly carved into rock, 70.2 cm per degree, Zij-i Sultani 1437 ~1,000 stars, year +25 s, assassination by his son c. 1449, destroyed, Vyatkin 1908 |

The plan's own source column is not used as evidence (decision 10).

## Doubts for the coordinator
- Templo Mayor on TECH_HZ_CORONATION_RITES and Copan on TECH_HERALDRY are the plan's loose homes; both stay
  (no closer live tech of the same columns was obvious). A reviewer may move them to the same or a later column.
- Three religious gates (Buddhism + temple; Islam) narrow who builds Ruwanwelisaya and al-Qarawiyyin - the
  round-11 house shape for faith buildings.
- Round 11's story event "The Sextant of Samarkand" (`EVENTTRIGGER_HZ_SA_STARS_C3`) is about the same
  observatory; a building of the same subject is a different kind, so no clash.
