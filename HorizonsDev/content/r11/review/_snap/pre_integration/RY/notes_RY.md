# Batch RY - the Street (round 11 "Grandeur", thread STREET): notes

Author `r11-ry`, 2026-11-28. Generator `_work\gen_ry.py` (ONE table); checker `_work\verify_ry.py`; fact check
`_work\factcheck_RY.md`. Scout page `content\r11\scout\street.md`.

## 1. The list (written first; every name passed through `names_r11.py --mine RY`: all free)

Technologies (draft `must` rows, batch RY; no `spare` row is placed - the plan has no round-11 rows yet):

| tech | name | era | provisional cost_col |
|---|---|---|---|
| TECH_HZ_PLANNED_TOWNS | Planned Towns | Medieval | 45 |
| TECH_HZ_BOULEVARD_PLANNING | Boulevard Planning | Industrial | 67 |
| TECH_HZ_GARDEN_CITIES | Garden Cities | Industrial | 67 |
| TECH_HZ_NEW_TOWNS | New Towns | Atomic | 79 |
| TECH_HZ_SLUM_UPGRADING | Slum Upgrading | Information | 92 |
| TECH_HZ_ARCOLOGY_THEORY | Arcology Theory | Nanotech | 105 |
| TECH_HZ_SPACE_SETTLEMENT_DESIGN | Space Settlement Design | Nanotech | 105 |

Items (kind REG = ordinary building, WW = World Wonder, NW = National Wonder; space = orbital: CISLUNAR + SOLAR_SYSTEM):

| Type | name | kind | tech | gates | effect in one line |
|---|---|---|---|---|---|
| BUILDING_HZ_BASTIDE_SQUARE | Bastide Square | REG | Planned Towns | - | +1 trade route, +2 gold, +1 culture |
| BUILDING_HZ_MONPAZIER | Monpazier | WW | Planned Towns | Bastide Square in city | gold, culture, happiness; every Bastide Square +1 gold; Great Merchant points |
| UNIT_HZ_LOCATOR | Locator | unit (settler) | Planned Towns | - | a Settler that ignores terrain costs; Settler -> Locator -> Colonist |
| BUILDING_HZ_GRAND_BOULEVARD | Grand Boulevard | REG | Boulevard Planning | Sewer System in city | +2 happy, gold and culture, crime down, tourism |
| BUILDING_HZ_RINGSTRASSE | Ringstrasse | WW | Boulevard Planning | Grand Boulevard, pop | culture (doubling), happiness, every Grand Boulevard +1 gold +1 culture, Great Artist points |
| BUILDING_HZ_COTTAGE_ESTATE | Cottage Estate | REG | Garden Cities | - | +2 health, +1 happy, less air pollution |
| BUILDING_HZ_CAPSTONE_STREET | Town Planning Institute | NW capstone | Garden Cities | 2 Grand Boulevards, 2 Cottage Estates | every Bastide Square / Grand Boulevard / Cottage Estate stronger; Engineers; Tradition of the Street |
| BUILDING_HZ_DEVELOPMENT_CORPORATION | Development Corporation | REG | New Towns | - | food kept on growth, production, gold |
| BUILDING_HZ_BRASILIA_PILOT_PLAN | Pilot Plan of Brasilia | WW | New Towns | Development Corporation | culture, happiness, production share, every Development Corporation +2 gold +2 culture |
| UNIT_HZ_CANDANGOS | Candangos | unit (worker) | New Towns | - | Atomic worker, faster than the Modern Era Worker; upgrades to Robotic Work Crew |
| BUILDING_HZ_SETTLEMENT_UPGRADING_OFFICE | Settlement Upgrading Office | REG | Slum Upgrading | - | happy, health, production, gold, crime and disease down |
| BUILDING_HZ_METROCABLE_MEDELLIN | Metrocable of Medellin | WW | Slum Upgrading | Settlement Upgrading Office, pop | happiness, gold, culture, +1 trade route, every Upgrading Office stronger |
| BUILDING_HZ_ARCOLOGY_BLOCK | Arcology Block | REG space | Arcology Theory | Bernal Sphere hull, city above 40 while built | +8 production, +2 happy, +1 health, 1 Engineer slot |
| BUILDING_HZ_ARCOLOGY_UTILITY_SPINE | Arcology Utility Spine | REG space | Arcology Theory | Arcology Block in city | -5 percent maintenance, +10 gold, air and water pollution down |
| BUILDING_HZ_HABITAT_PLANNING_OFFICE | Habitat Planning Office | REG space | Space Settlement Design | Bernal Sphere hull (not the Stanford Torus: Orbital Flight, live 133, may come after this technology), city above 100 while built | happiness 2 percent of population, research and culture, 1 Engineer slot |

Re-home proposals (`rehome_RY.tsv`): Garden City (NW, New Urbanism) -> Garden Cities; Arcosanti (WW, Renewable Energy)
-> Arcology Theory; Kalpana One (WW, OW, Automated Urbanization) -> Space Settlement Design.

Quotas (guide 4.1, T = 7): ordinary 8 (>= T + 1, one on every technology), of them 3 space on the last two
technologies; World Wonders 4 = round(7 / 2), at most one per technology; capstone 1; units 2.

## 2. Technologies, the plan and PROVISIONAL prices

The generator reads `content\r11\TECH_PLAN_R11.tsv` at every run. At 05:01 on 2026-11-28 the architect had placed
only part of the tree: Planned Towns is in the plan (x_new 58, cost_col 49, OR Castle Building, AND Charters +
Surveying, required by Corporation); the six later technologies are not yet, so the generator prints
`PROVISIONAL: <type>` for them and prices their items at the middle cost_col of the live technologies of the draft
era (Industrial 67, Atomic 79, Information 92, Nanotech 105). A `must` row missing from a PARTIAL plan is not
treated as dropped (`our_techs()`): when the plan is complete, a dropped technology makes `main()` stop with
"technologies not matching" - then move its items to the nearest technology of the thread and delete its TECHS row
(ROUND11_GUIDE 4.2). A placed `spare` row of RY (Municipal Wards, Ideal Cities, Zoning) stops it the same way until
it has a TECHS row and one building. Tech strategy texts name the plan's `required_by` (else the draft's `to`); the
pedia texts mention the draft's historical neighbours (Colonialism, Public Parks, Building Codes, New Urbanism,
Megacities, Organic Cities, Colony Arcology, Deep Space Colonies), which stay true history whatever the final
arrows are.

Direct technology effects (2 of 7, PRIMER 3 whitelist): Boulevard Planning `iHappiness:1`, Garden Cities `iHealth:1`.

## 3. Re-homes (rehome_RY.tsv; rehome_check.py does not know round-11 technologies)

| Type | from | to | verdict |
|---|---|---|---|
| BUILDING_GARDEN_CITY (NW) | New Urbanism (cost col 83) | Garden Cities | proxy TECH_HZ_ELEVATORS (66): SAFE-EARLIER, nothing stranded; at a real cell after Public Parks (70.5) about -8 to -13, inside -15 |
| BUILDING_ARCOSANTI (WW) | Renewable Energy (88) | Arcology Theory | proxy TECH_NANO_ARCHITECTURE (100): SAFE-LATER, nothing stranded; about +17 at cost col 105: allowed for a World Wonder only (d >= 10) |
| BUILDING_HZ_KALPANA_ONE (WW, OW) | Automated Urbanization (104) | Space Settlement Design | proxy TECH_HZ_SPIN_GRAVITY (105): SAFE-LATER, nothing stranded; round-3 content: coordinator decides |

Not proposed: the Stanford Torus hull (OH chain with NewCityFree; must not move), Palmanova / Zoning Board / Empire
State Building (their technologies are unplaced spares). No new building duplicates a re-homed subject (a
Letchworth wonder was dropped because the Garden City NW is the garden city).

## 4. Space buildings and the round-9 caps (checked by hand in verify_ry.py section 5)

The validator does not check the R9 caps for round 11 (R11_TOOLS "does NOT know"). Each space building sits under
the Nanotech ORDINARY-building line of ROUND9_GUIDE 5:

| building | flat commerce (<= 40) | production (<= 10) | happy + health (<= 4) | slots (<= 2) | other |
|---|---|---|---|---|---|
| Arcology Block | 0 | 8 | 3 | 1 Engineer | gate Bernal Sphere + ONE-TIME population > 40 |
| Arcology Utility Spine | 10 | 0 | 0 | 0 | iMaintenanceModifier -5 (the ordinary value); air and water pollution -15 each (10-35) |
| Habitat Planning Office | 15 | 0 | 0 | 1 Engineer | iHappinessPercentPerPopulation 2 = the per-citizen exception round 9 gave batch BH (2 percent: +6 at 300 citizens, +9 at 450); gate Bernal Sphere + ONE-TIME population > 100 |

No food, no per-citizen yield or commerce, no free units / techs / population, iHurryCostModifier 10000, ratings
1/1/1/1, iConquestProb 66, map categories exactly CISLUNAR + SOLAR_SYSTEM. Engineer slots because the city governor
fills megacities with Engineers (ROUND3_GUIDE "Learned"). The Planning Office's per-citizen happiness is the one
item the coordinator must accept or reduce (fallback: flat +3 happiness). Scale: a cislunar city has about 1.09
unhappiness per citizen, so 2 percent of population covers about 2 percent of it - modest, as the caps intend.

## 5. Units

- **Locator** (UNIT_HZ_LOCATOR, Planned Towns): clone of UNIT_SETTLER (its BonusProductionModifiers kept) with
  `bIgnoreTerrainCost` 1 (as the Colonist has), upkeep 5, own button (clone of ART_DEF_UNIT_SETTLER_MALE). Upgrades
  to UNIT_COLONIST; merge edge UNIT_SETTLER -> UNIT_HZ_LOCATOR (validator exemption X4). Upgrade hiding (CvCity.cpp
  2301, PRIMER 4.4): the Settler stays trainable until BOTH Colonist and Locator are available (unchanged: until
  Colonialism); the Locator is hidden once the Colonist is available. DOUBT: with Planned Towns at live column 58
  and Colonialism at 59 the Locator's window is short unless the player delays Colonialism. No `iCost`, like its
  clone. The extra founding population of `CvEventManager.onCityBuilt` (`mapSettlerPop`: Colonist +1, Pioneer +2,
  Air Settler +4) does not know the Locator - it founds a size-1 city like the Settler (no Python change wanted).
- **Candangos** (UNIT_HZ_CANDANGOS, New Towns): clone of UNIT_WORKER_MODERN with the UNION of its live Builds (the
  core list plus the round-10 merge entries of GL, GS, WI - a clone of the core entry alone would lack them),
  iWorkRate 420 (Modern Era Worker 350), iCost = median_unit at the cost column (1150 provisional), upgrades to
  UNIT_HZ_ROBOTIC_WORK_CREW (live column 116, later than any New Towns cell), Capture itself, ObsoleteTech Personal
  Robots as its clone. No edge into it (the Modern Era Worker keeps its own line).
- Not made: Vigiles (planned by UB on Fire Brigades), a "Barefoot Engineer" (no sound historical name).
- Role scan (DECISIONS_R11 7.4 / 7.5), by hand: no standalone role-scan tool exists for thread units (the plan's
  scan is built into `units\_work\build_plan.py`; round 8's `role_scan.py` is not in `content\r8\review\_work`).
  Edges: Settler -> Locator (same UnitAIs UNITAI_SETTLE, same SubCombatTypes; the Settler's live target Colonist is
  kept), Locator -> Colonist (identical to the live Settler -> Colonist edge), Candangos -> Robotic Work Crew
  (identical to the live Modern Era Worker -> Robotic Work Crew edge of MD). Gates: none of Settler, Locator,
  Colonist, Modern Era Worker or Candangos has a resource or building prerequisite, so "available" is decided by
  technology alone; the Robotic Work Crew's gates are those of the live edge already in the game. A reviewer with a
  scan tool should re-run it.

## 6. For other batches / the coordinator

- **IB (civics "Cities")** could strengthen: Chartered Towns -> Bastide Square (gold or trade); Grand Boulevards ->
  Grand Boulevard (happiness, culture); Town and Country Planning -> Cottage Estate and Development Corporation
  (health, production); Compact City / Arcological Planning -> Arcology Block and Arcology Utility Spine; Habitat
  Zoning -> Habitat Planning Office.
- **NA**: PROMOTION_HZ_TRADITION_STREET is needed. Until it is staged the generator leaves the capstone's
  FreePromoTypes block out (the validator refuses an unknown identifier) and prints `TRADITION: ...`; re-run
  `gen_ry.py` after NA is staged. Tool gap: ROUND11_GUIDE 4.1 says "the validator knows it"; on 2026-11-28 it did not.
- **Tools (validator gap, 2026-11-28 ~05:10)**: `tools\hz_r11.py load_tech_plan()` uses ONLY the plan as soon as
  TECH_PLAN_R11.tsv holds any round-11 row, so while the architect is still placing eras every draft technology
  not yet placed becomes "unknown tech" (an ERROR). RY's last run: ERRORS 12, all of them `unknown tech` on the six
  unplaced RY technologies; the run against the draft only (before the plan had rows) was ERRORS 0. Fix belongs to
  the tools engineer (fall back to the draft row per technology); re-validate when the plan is complete.
- **WN / unit batches**: builds added to live workers by later merge entries do not reach the Candangos unless the
  merge names UNIT_HZ_CANDANGOS too (gen_ry.py unites the INSTALLED Builds only).
- **Stories (EA EB EC)**: the Ordinances of 1573, the Kampung Improvement Programme, a car-free Sunday, the opening
  of Line K (2004). **JB projects**: Sixtus V's straight streets of Rome (1585-90), Kampung Improvement.

## Sources

Technologies
- Planned Towns: Freiburg 1120, Bern 1191 (Zahringen); bastides incl. Monpazier 1284; Flint 1277, New Winchelsea
  1288; locators, Magdeburg and Lubeck law; Santo Domingo 1502; Ordinances of 1573 - scout page street.md,
  Encyclopaedia Britannica "bastide", "Ostsiedlung"; quote: legal proverb (techs_RY.tsv).
- Boulevard Planning: Haussmann prefect 1853-1870, Belgrand, Alphand, Buttes-Chaumont 1867, Ringstrasse decree 1857,
  Cerda 1859 / 1867, Plan of Chicago 1909 - Britannica "Haussmann", "Ringstrasse", "Ildefons Cerda", "Daniel
  Burnham"; Baudelaire, Les Fleurs du mal 1861, "Le Cygne".
- Garden Cities: Howard 1898 / 1902, 32,000, Letchworth 1903 (Parker and Unwin), Hampstead 1907, Welwyn 1920,
  Hellerau 1909, Radburn 1929 - Britannica "garden city"; wikiquote "Ebenezer Howard" (editions).
- New Towns: New Towns Act 1946, Stevenage November 1946, Milton Keynes 1967, Tapiola, Vallingby 1954, Chandigarh
  1951, Brasilia competition 1957, inauguration 21 April 1960, Athens Charter, Shenzhen 1980 - Britannica "new town",
  "Brasilia", "Chandigarh"; Lucio Costa, Relatorio do Plano Piloto (1957).
- Slum Upgrading: Kampung Improvement Programme 1969, Aga Khan Award 1980; Turner, Housing by People 1976; World Bank
  sites and services from 1972; Orangi Pilot Project 1980; Favela-Bairro 1994; Medellin 2004 - Aga Khan Award
  archive and World Bank histories (via the scout page); Metro de Medellin official page (Line K, 7 August 2004).
- Arcology Theory: Soleri, Arcology: The City in the Image of Man (MIT Press 1969), Arcosanti 1970, Masdar 2008 -
  Wikipedia "Arcology", MIT Press catalogue record.
- Space Settlement Design: O'Neill, Physics Today, September 1974; Ames-Stanford summer study 1975, NASA SP-413
  (1977, eds. Johnson and Holbrow), 1.8 km torus, 10,000 people, once a minute; Kalpana One 2007 - NTRS 19770014162,
  NSS "Stanford Torus", Wikipedia "Stanford torus"; quote: wikiquote "Gerard K. O'Neill" (Brand interview 1975).

Buildings and units
- Bastide Square: squares, arcades (cornieres), market halls - Britannica "bastide"; Monpazier,
  Villefranche-de-Rouergue, Mirepoix.
- Monpazier: agreement of 7 January 1284 (Jean de Grailly for Edward I, Pierre de Gontaut of Biron), square, halle -
  Wikipedia "Monpazier", Cornell bastides collection (one tourist page gives 1285).
- Grand Boulevard: Haussmann's boulevards over Belgrand's sewers; displacement and barricade critics - Britannica
  "Haussmann" (no figure stated).
- Ringstrasse: decree December 1857, opened 1 May 1865, Opera, Parliament, City Hall, University, Burgtheater,
  museums; UNESCO Historic Centre of Vienna - Britannica "Ringstrasse", UNESCO list.
- Cottage Estate: Unwin, Nothing Gained by Overcrowding! (1912), twelve houses to the acre; Tudor Walters Report 1918;
  Becontree begun 1921 - Britannica "Raymond Unwin", Wikipedia "Becontree".
- Town Planning Institute: council December 1913, Thomas Adams first president March 1914, articles September 1914,
  Adams first manager of Letchworth, royal charter 14 September 1959, Royal name 1971, Regional Plan of New York -
  RTPI centenary timeline, RTPI charter page, Charity Commission register, Canadian Encyclopedia "Thomas Adams".
- Development Corporation: New Towns Act 1946, Stevenage DC 1946, Milton Keynes DC 1967 - Wikipedia "New towns in
  the United Kingdom", "Milton Keynes Development Corporation".
- Pilot Plan of Brasilia: constitution of 1891, Kubitschek 1956, competition March 1957, Costa, Niemeyer, 21 April
  1960, UNESCO 1987 - Britannica "Brasilia", UNESCO list.
- Settlement Upgrading Office: KIP, Favela-Bairro, Orangi lane sewers - Aga Khan Award archive, Orangi Pilot Project
  reports (via the scout page).
- Metrocable of Medellin: Line K, 7 August 2004, about 2 km, four stations, Acevedo to Santo Domingo Savio, about
  nine to ten minutes, Spain Library Park 2007, Caracas and La Paz - Metro de Medellin official page, Wikipedia
  "Metrocable (Medellin)".
- Arcology Block, Arcology Utility Spine, Habitat Planning Office: extrapolations from Soleri 1969 and NASA SP-413
  (no claim that they were built).
- Locator: the Lokator of the Ostsiedlung (hereditary judge's office, free plots, mill and inn rights) - Britannica
  "Ostsiedlung", Wikipedia "Lokator".
- Candangos: workers of Brasilia 1956-1960, Cidade Livre / Nucleo Bandeirante, Bruno Giorgi's Os Candangos (1959) -
  Wikipedia "Candango", "Nucleo Bandeirante".

## Review (r11-rev-t4, 2026-11-28, final plan)

See `_work\review_RY.md`. Superseded above: the Locator is DROPPED (no merge file any more); the three re-homes are REFUSED on the final plan (distance rule); the capstone is trimmed to the capstone rule with bForceNoPrereqScaling; the Candangos cost 1020 and carry WN's six land builds; facts corrected as listed there.
