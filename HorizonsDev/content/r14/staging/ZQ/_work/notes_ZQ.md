# Batch ZQ - round 14 "Cavalcade", Part III, plan rows W2 (Renaissance World Wonders)

Author r14-wonder-a, 2026-12-05. Generator `_work\gen_zq.py` (the table) + `_work\wlib_r14w.py` (writer and
checks, identical to ZP's). Files: `Modules\Horizons\Horizons_ZQ_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_ZQ_CIV4GameText.xml`, `_work\art_ZQ.tsv`, `_work\table_zq.md`.

## What was made (from `_work\table_zq.md`)

| name | Type | technology (live col / cost col) | iCost | value / 1000 (median 4.07, ratio) | effect |
|---|---|---|---|---|---|
| Nikko Toshogu | BUILDING_HZ_NIKKO_TOSHOGU | TECH_HZ_COURT_SOCIETY (75 / 60) | 3480 | 4.90 (1.20) | culture 8, +2 happy, -25 percent anarchy (empire-wide), Great Artist 2, visitors |
| Metropolitan Cathedral of Mexico City | BUILDING_HZ_MEXICO_CITY_CATHEDRAL | TECH_HZ_SILVER_AMALGAMATION (65 / 53) | 2640 | 5.05 (1.24) | culture 6, +1 happy (+1 state religion), Great Prophet 2, visitors, +1 gold per Silver Ore / Silver Wares; Christianity + Christian Temple |
| Amsterdam Canal Ring | BUILDING_HZ_AMSTERDAM_CANAL_RING | TECH_HZ_CANAL_LOCKS (67 / 55) | 2850 | 5.65 (1.39) | gold 4, culture 2, +1 trade route, +25 percent trade yield, +1 happy, Great Merchant 2; coast |
| Si-o-se-pol | BUILDING_HZ_SI_O_SE_POL | TECH_HZ_RIVER_HYDRAULICS (69 / 56) | 2970 | 5.35 (1.31) | culture 4, gold 2, +2 happy, Great Engineer 2, visitors; river |
| Royal Palaces of Abomey | BUILDING_HZ_PALACES_OF_ABOMEY | TECH_MILITARY_TRADITION (73 / 60) | 3480 | 4.67 (1.15) | culture 6, +1 happy, +3 experience, +15 percent Great General rate, Great Artist 3, visitors |
| Jantar Mantar | BUILDING_HZ_JANTAR_MANTAR | TECH_HZ_CELESTIAL_MECHANICS (75 / 60) | 3480 | 4.96 (1.22) | research 6 +10 percent, 1 Scientist slot, Great Scientist 3, education |

Names claimed for ZQ (`names_r14.py --mine ZQ`); `--batch ZQ`: 0 clashes. All techs live, enabled, not
bGlobal, columns 65-75, one wonder per tech.

## Checks (last runs)
- `python gen_zq.py` -> `ZQ: 0 fault(s)`.
- `validate_r14.py staging\ZQ` -> `ERRORS: 0  WARNINGS: 0`.
- `cost_r14.py check staging\ZQ` -> 6 ok, 0 PRICE / WEAK.

## Plan rows (W2) and decisions
- All 6 main rows written; reserve Old Summer Palace not needed (no W2 row in `plan\wonders_taken_by_threads.tsv`).
- **Nikko Toshogu re-homed** (DECISIONS_R14 10: column 70 or later): TECH_DIVINE_RIGHT (64) -> TECH_HZ_COURT_SOCIETY
  (75, Renaissance, live, not bGlobal). The shrine was the stage of shogunal state processions; court ritual fits.
- Empire-wide effect: only Nikko's `iAnarchyModifier` -25. Live Renaissance precedents: Ibadat Khana
  (TECH_HZ_TOLERATION, col 66, -25), Munster Hall of Peace (TECH_HZ_LAW_OF_NATIONS, col 68, -25), Supreme Court
  (NW, col 64, -25).
- Metropolitan Cathedral, the plan's silver link: the page shows no direct silver funding (the plan flagged it
  UNVERIFIED); the text says only what is sourced - the silversmiths' guild built a chapel inside. Effect: +1
  gold (BonusCommercePercentChanges 100) per Silver Ore and per Silver Wares, shape copied from the live
  Horizons_CF building file. "Largest cathedral of the Americas" (plan) is NOT on the fetched page - not claimed.
- Si-o-se-pol: the plan's "food from river tiles" dropped (the brief: no food gifts); happiness, culture, gold
  instead. River gate.
- Amsterdam Canal Ring: coast gate (`bWater`, iMinAreaSize 10 as PA); the city stands on the IJ bay.
- Abomey: museum tone for the slave trade, as the source states it. Experience as `iExperience` (all units built
  there), Great General rate as a flavour line (not valued by the model).

## Sources (fetched 2026-12-05, Wikipedia API plain-text extract of the whole article)
| wonder | page | facts used |
|---|---|---|
| Nikko Toshogu | https://en.wikipedia.org/wiki/Nikk%C5%8D_T%C5%8Dsh%C5%8D-g%C5%AB | dedicated to Ieyasu, enshrined and entombed (bronze urn), 1617 under Hidetada, enlarged under Iemitsu, built by Todo Takatora, Yomeimon "until sundown", three wise monkeys on the stable, Edo processions, cedar avenue, festivals, World Heritage with Futarasan and Rinno-ji |
| Mexico City cathedral | https://en.wikipedia.org/wiki/Mexico_City_Metropolitan_Cathedral | on the Aztec sacred precinct near the Templo Mayor, north side of the Zocalo, 1552 cost agreement, 1573-1813, Claudio de Arciniega, styles, nearly all artists of the viceroyalty, 67 m towers, 25 bells, silversmiths' guild chapel, uneven sinking and foundation work |
| Amsterdam canals | https://en.wikipedia.org/wiki/Canals_of_Amsterdam | immigration, plan of four concentric half-rings ending on the IJ, names of Herengracht / Keizersgracht (Maximilian I) / Prinsengracht (Prince of Orange), outer canal for defence and water, 100+ bridges, 1613-c. 1625, after 1664 southern sector in a depression, Golden Age houses, 1,550 monumental buildings, UNESCO 2010 |
| Si-o-se-pol | https://en.wikipedia.org/wiki/Si-o-se-pol | Allahverdi Khan Bridge, 33 spans, Zayanderud largest river of the plateau, 1599-1602, Abbas I, Allahverdi Khan Undiladze Georgian commander-in-chief, 297.76 m x 14.75 m, two rows of arches, bridge and dam, elite mansions and New Julfa, paintings described by travellers, largest of eleven bridges |
| Abomey | https://en.wikipedia.org/wiki/Royal_Palaces_of_Abomey | Fon kingdom 1625, twelve kings to 1900, ten palaces 47 ha, 8,000 people, slave trade with Europeans (prisoners of war), earthen bas-reliefs (anthill earth, palm oil) recording victories, French war 1892-1894, Ghezo and Glele palaces = Historical Museum, UNESCO 1985 |
| Jantar Mantar | https://en.wikipedia.org/wiki/Jantar_Mantar,_Jaipur | Sawai Jai Singh founder of Jaipur, Zij mismatch, five observatories, instruments by 1728, completed 1734, 23 astronomers in 1735, replaced Delhi, 19 instruments, Vrihat Samrat Yantra 27 m / 27 degrees / 2 seconds / largest stone sundial, Zij-i Muhammad Shahi used a century, drew on Ulugh Beg's tables |

Not claimed (not on the fetched pages): Nikko's 1636 rebuilding date of the plan, Jantar Mantar's UNESCO year,
"largest of Jai Singh's observatories".

## Doubts for the coordinator
- Hawa Mahal (ZR) and Jantar Mantar stand in the same city (Jaipur); two batches, two eras - no game conflict.
- Mexico City cathedral and Templo Mayor (ZP) stand on the same precinct; the cathedral text names the temple.
