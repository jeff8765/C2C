# Review of batch ZQ (reviewer r14-rev-w, 2026-12-05)

## 1. Rebuild and re-check
| check | before | after |
|---|---|---|
| `gen_zq.py` | `ZQ: 0 fault(s)` (6 wonders, ratios 1.15-1.39) | `ZQ: 0 fault(s)`, same numbers |
| `names_r14.py --batch ZQ` | 0 clashes | 0 clashes |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 6 ok, 0 PRICE / WEAK | same |

## 2. Against the plan (W2)
All 6 main rows present; reserve Old Summer Palace rightly unused. Homes live, enabled, not bGlobal, columns
65-75, one per tech. Nikko Toshogu re-homed TECH_DIVINE_RIGHT (64) -> TECH_HZ_COURT_SOCIETY (75) as decision 10
orders (column 70 or later): accepted - a dynastic shrine reached by state processions is court ritual.

## 3. Facts (re-fetched by me, en.wikipedia.org article pages, 2026-12-05)
Confirmed on the pages: Nikko (Tochigi, Ieyasu enshrined and entombed, bronze urn, hundreds of steps through
cryptomeria, 1617 under Hidetada, Todo Takatora, enlarged under Iemitsu, Yomeimon "until sundown", three monkeys on
the sacred stable, Edo processions, cedar avenue, spring / autumn festivals, WHS with Futarasan and Rinno-ji);
Mexico City cathedral (Assumption, north side of the Zocalo on the sacred precinct near the Templo Mayor, 1552 cost
agreement Crown / comendadores / Indians, 1573-1813, Arciniega, "virtually all the main architects, painters,
sculptors, gilding masters" of the viceroyalty, four styles, 67 m, 25 bells, silversmiths' guild chapel (1648),
sinking clay soil and foundation work); Amsterdam (immigration, four concentric half-rings ending on the IJ,
Herengracht for the governing patricians, Prinsengracht for the Prince of Orange, outer canal for defence and water,
100+ bridges, 1613-c. 1625, after 1664 slowly in a depression, 1,550 monumental buildings, WHS 2010); Si-o-se-pol
(33 spans, largest of eleven bridges, Zayanderud, 1599-1602, Abbas I, Allahverdi Khan Undiladze of Georgian origin,
297.76 x 14.75 m, two rows of arches, bridge and dam, elite mansions and New Julfa, travellers on the paintings;
"capital of Safavid Iran" confirmed on the Isfahan page - capital from 1598); Abomey (Fon kingdom 1625, twelve
kings to 1900, ten palaces 47 ha, up to 8,000 people, prisoners of war sold to European slave traders, anthill-earth
and palm-oil bas-reliefs recording each king's victories, French war 1892-1894, Ghezo and Glele palaces = Historical
Museum, WHS 1985); Jantar Mantar (Jai Singh founder of Jaipur, Zij mismatch, five observatories, instruments by 1728,
completed 1734, 23 astronomers in 1735, replaced Delhi, nineteen instruments, naked eye, Vrihat Samrat Yantra 27 m at
the latitude angle, two seconds, largest stone sundial, Zij-i Muhammad Shahi used a century and built on Ulugh Beg's
tables). No quotations in the batch.

Changed (Amsterdam pedia, through `gen_zq.py`):
- "the Keizersgracht for the emperor Maximilian I" -> "the Keizersgracht or Emperor's Canal": the page tags the
  Maximilian naming "[unreliable source?]"; the text no longer depends on it.
- "Most of the canal houses were built in the Dutch Golden Age" -> "The three main canals were dug in the Dutch
  Golden Age": the page says "most" only of the houses on the Prinsengracht.

## 4. Text rules
ASCII, no percent sign, no colon in names, pedias 137-159 words, strategies without digits (generator checks).
Nikko (living Shinto shrine) and the cathedral (living church) respectful; Abomey's slave trade stated as the
source states it, museum tone. No living persons, no brands.

## 5. Engine sense and balance
- Shape as ZP (same writer, PA shape); every tag passes the validator. Values 1.15-1.39 x median 4.07; Amsterdam's
  1.39 is the highest, inside the band. No food (Si-o-se-pol's planned river food rightly dropped), no population.
- **Nikko -25 percent anarchy, empire-wide** (`iAnarchyModifier`): live precedents of the same era at the same
  size - Archive of the Crown of Aragon -20 (col 56), Supreme Court NW -25 (64), Ibadat Khana -25 (66), Munster Hall
  of Peace -25 (68); older ones are larger (Nara's Giant Buddha -50, col 30). Accepted unchanged.
- **Abomey +15 percent Great General rate**: this tag is PLAYER-wide (the notes call it a flavour line; the value
  model does not score it). Live precedents: Royal Artillery College 15 (col 75), Srirangapatna Fort 20 (76),
  Independence Hall 25 (73), Arc de Triomphe 25 (79). Accepted; the wonder passes the median without it.
- Mexico City cathedral: `BonusCommercePercentChanges` 100 = +1 gold (hundredths, `CvCity::getBuildingCommerce100`,
  CvCity.cpp 12028) while the city has Silver Ore / Silver Wares - the plan's silver link as an effect, the text
  claims no silver funding. Christianity + Christian Temple gate: house shape.
- Amsterdam's coast gate (`bWater` + `iMinAreaSize` 10) and Si-o-se-pol's `bRiver`: gates as core wonders.

## 6. Art requests
12 rows; shapes differ (lacquered gate, two-tower cathedral front, gabled canal houses, two-tier arch bridge, red
earth relief wall, triangular sundial). No protected emblems, flags or likenesses. No change.

## Open
Nothing.
