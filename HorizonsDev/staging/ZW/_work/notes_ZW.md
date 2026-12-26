# Batch ZW - round 14 civics V2: 21 sidegrades below column 120 (r14-civics, 2026-12-05)

Files (all from `_work\gen_zw.py`; writer `..\..\ZV\_work\civwriter_r14.py`): `Modules\Horizons\Horizons_ZW_CIV4CivicInfos.xml`
(21 civics), `XML\GameText\Modules\Horizons\Horizons_ZW_CIV4GameText.xml` (64 keys: 3 per civic + 1 attitude reason),
`_work\art_ZW.tsv` (21 icons), `_work\table_ZW.txt`, `_work\side_ZW.md` (the sidegrade test, full).
Checks: `validate_r14.py staging\ZW` -> `ERRORS: 0  WARNINGS: 0`; `names_r14.py --batch ZW` 0 clashes (21 claimed);
`ZV\_work\verify_civ_r14.py ZV ZW` 0 errors; `ZV\_work\side_r14.py ZW` 21 of 21 sidegrades against both live neighbours.

## 1. Plan rows: 24 -> 21

- Total Defence, Draft Lottery: NOT written (decision 11, Military is full).
- Deposit Return: DROPPED (decision 10). Garbage is 17 live + 3 V2 + 2 V3 = 22. Deposit Return is the weakest new row: its plan
  character ("pollution down, commerce slightly down; vs Recycled") repeats Recycled (109) and the live Producer
  Responsibility (131, the deposit / take-back institution), and it sat one column from Pay-as-You-Throw (117).
  Hazardous Waste Manifests (ZX) names it as its previous rung only in the plan.
- Decision 11's two optional replacement rows: not used in ZW (see notes_ZX.md).
- Tech homes: all as planned (live, column >= 40, not global, not disabled). Space Race shows its name as "Race to the Moon":
  "Space Race" is the exact name of the live core victory VICTORY_SPACE_RACE (names_r14 CLASH); Type stays CIVIC_HZ_SPACE_RACE.

## 2. The list

| Type | name | category | tech (col) | upkeep / anarchy / AI | lines |
|---|---|---|---|---|---|
| CIVIC_HZ_MEGACHURCHES | Megachurches | Religion | TECH_URBAN_CULTURE (112) | LOW / 1 / 0 | state religion; +1 happy state religion; +1 happy largest cities; state-religion buildings +15 production; C 3/-1/0/0 |
| CIVIC_HZ_MOTHERS_PENSIONS | Mothers' Pensions | Welfare | TECH_HZ_CHILD_PROTECTION (95) | MEDIUM / 0 / 2 | +1 health; C -3/0/0/0; orphanage +1 happy; growth -10 |
| CIVIC_HZ_NEGATIVE_INCOME_TAX | Negative Income Tax | Welfare | TECH_HZ_NATIONAL_ACCOUNTS (116) | HIGH / 0 / 2 | +1 happy; Y 0/0/1; C -3/0/0/0; crime -3 |
| CIVIC_HZ_MONETARY_UNION | Monetary Union | Currency | TECH_HZ_INTERNATIONAL_ORGANIZATIONS (88) | MEDIUM / 1 / 0 | +1 trade route; Y 0/0/2; trade Y 0/0/5; C 3/0/0/0; shared attitude +1; foreign routes +20; gold hurry |
| CIVIC_HZ_FLEXITIME | Flexitime | Workforce | TECH_HZ_TRAFFIC_CONTROL (111) | MEDIUM / 1 / 0 | +1 happy; +1 happy largest cities; Y 0/-2/3; modern specialists, free labour |
| CIVIC_HZ_CODETERMINATION | Codetermination | Workforce | TECH_HZ_OCCUPATIONAL_SAFETY (117) | HIGH / 1 / 0 | anger -5; Y 0/4/0; C -1/0/0/0; modern specialists, free labour |
| CIVIC_HZ_COMPREHENSIVE_SCHOOLS | Comprehensive Schools | Education | TECH_HZ_COGNITIVE_SCIENCE (115) | MEDIUM / 0 / 3 | GP -10; C 0/5/0/0; education +15; high school +20 production |
| CIVIC_HZ_FAMILY_REUNIFICATION | Family Reunification | Immigration | TECH_HZ_AIRLINES (113) | MEDIUM / 0 / 0 | +1 happy; C -2/0/0/0; growth -15 |
| CIVIC_HZ_DIASPORA_BONDS | Diaspora Bonds | Immigration | TECH_HZ_GUEST_WORK (116) | MEDIUM / 0 / 0 | C 5/0/0/0; foreign routes +15; growth +10 |
| CIVIC_HZ_SHARECROPPING | Sharecropping | Agriculture | TECH_HZ_PUTTING_OUT_SYSTEM (60) | LOW / 1 / 0 | farm +1 food +1 commerce; -1 happy; improvement upgrades -10 |
| CIVIC_HZ_MUNICIPAL_REFUSE_COLLECTION | Municipal Refuse Collection | Garbage | TECH_MODERN_SANITATION (83) | MEDIUM / 0 / 2 | +3 health; C -2/0/0/0; disease -4; waste compactor +20; Garbage attitude block |
| CIVIC_HZ_PAY_AS_YOU_THROW | Pay-as-You-Throw | Garbage | TECH_HZ_GAME_THEORY (117) | MEDIUM / 0 / 2 | -1 happy; C 8/0/0/0; air -5, water -10 pollution; recycling center +20; Garbage attitude block |
| CIVIC_HZ_CLIENT_KINGDOMS | Client Kingdoms | Foreign Affairs | TECH_HZ_PROVINCIAL_ADMINISTRATION (42) | MEDIUM / 1 / 0 | distance maint -10; WW -10; culture -2; capital gold +5 |
| CIVIC_HZ_CAPITULATIONS | Capitulations | Foreign Affairs | TECH_HZ_DIASPORAS (60) | LOW / 1 / 0 | +1 trade route; C -1/0/0/0; foreign routes +20 |
| CIVIC_HZ_DEVELOPMENT_ASSISTANCE | Development Assistance | Foreign Affairs | TECH_HZ_GREEN_REVOLUTION (104) | MEDIUM / 1 / 2 | +1 trade route; culture +4; shared attitude +1; +1 toward Non-Alignment (new reason key TXT_KEY_CIVIC_ATTITUDE_HZ_ZW_AID) |
| CIVIC_HZ_DETENTE | Detente | Foreign Affairs | TECH_HZ_OVERVIEW_IMAGERY (118) | MEDIUM / 1 / 0 | military production -5; WW -20; free military upkeep 20 per 100 pop; shared attitude +1; -1 toward Gunboat Diplomacy (live key) |
| CIVIC_HZ_PROBATION | Probation | Justice | TECH_PSYCHOLOGY (87) | MEDIUM / 1 / 4 | city maint -10; -1 happy; crime -6 |
| CIVIC_HZ_PROBLEM_SOLVING_COURTS | Problem-Solving Courts | Justice | TECH_COUNTERCULTURE (107) | HIGH / 1 / 4 | +1 health; C -2/0/0/0; crime -5, disease -2 |
| CIVIC_HZ_RIGHT_TO_COUNSEL | Right to Counsel | Justice | TECH_HZ_WELFARE_STATE (119) | HIGH / 1 / 3 | +1 happy; C -3/0/0/0; lawyers allowed; legal aid office +1 happy; crime -3 |
| CIVIC_HZ_SPACE_RACE | Race to the Moon | Purpose | TECH_ASTRONAUTICS (109) | LOW / 1 / 0 | -1 happy; research +4; aerospace agency, rocket fuel refinery, satellite earth station, space station +20 production |
| CIVIC_HZ_DEVELOPMENTAL_STATE | Developmental State | Purpose | TECH_HZ_NUMERICAL_CONTROL (116) | LOW / 1 / 0 | corporation maint -10; Y 0/5/0; C -4/2/0/0 |

## 3. How the numbers were set

- 2-4 lines + upkeep each (round 11's sidegrade size), on the plan's character; anarchy as the category: 0 in Welfare,
  Education, Immigration, Garbage, 1 elsewhere; upkeep in the range of the two neighbours. Conventions: Garbage = the live
  attitude block, Workforce = modern specialists + free-labour happiness, Currency = gold hurry (all verbatim from live civics).
- iAIWeight only where the main line is invisible to the AI (properties, attitude): 2-4, as the live Justice civics (2-10).
- Tags: all on the R7 whitelist; validator 0 warnings. Detente first used iMilitaryUnitUpkeepMod (not whitelisted) -> replaced
  by iFreeUnitUpkeepMilitaryPopPercent 20 (Collective Security has 30). Capitulations' foreign routes capped at 20.
- New tag kind for this pack's writer: ImprovementYieldChanges (Sharecropping; live in Agriculture on Open-Field System and
  Improving Landlords, and core Metals / Commodity Money).
- Buildings named (all live REG; era checked by the writer): ORPHANAGE 55, HIGH_SCHOOL 88, WASTE_COMPACTOR 83, RECYCLING_CENTER
  109, HZ_LEGAL_AID_OFFICE 104, NATIONAL_AEROSPACE_AGENCY 106 (NW), ROCKET_FUEL_REFINERY 100, HZ_SATELLITE_EARTH_STATION 107,
  SPACE_STATION 112 (three columns after Race to the Moon - a production bonus waiting for its tech).

## 4. Sidegrade test (`side_r14.py`, round-11 value model, player view; all valued at the new civic's era and column)

new / neighbour player value, gold-per-turn units; better / worse terms and the unpriced lines are in `side_ZW.md`.

| new civic | live neighbour below | S16 | L160 | live neighbour above | S16 | L160 |
|---|---|---|---|---|---|---|
| Megachurches | Interfaith Dialogue | 64 / -26 | -1,632 / -758 | Liberation Theology | 64 / -30 | -1,632 / -1,112 |
| Mothers' Pensions | Socialized | -28 / 334 | -3,393 / 7,140 | National Insurance | -28 / -5 | -3,393 / -3,948 |
| Negative Income Tax | National Insurance | 333 / -213 | 3,639 / -3,948 | Universal Basic Income | 333 / -364 | 3,639 / -5,680 |
| Monetary Union | Fiat Money | 708 / 2,372 | 18,972 / 64,594 | Credit | 708 / 699 | 18,972 / 18,098 |
| Flexitime | Collective Bargaining | 1,560 / 72 | 22,894 / -248 | Remote Work | 1,560 / 3,122 | 22,894 / 50,275 |
| Codetermination | Collective Bargaining | 0 / 72 | 467 / -248 | Remote Work | 0 / 3,805 | 467 / 50,275 |
| Comprehensive Schools | Mass Higher Education | 2,332 / 2,810 | 31,509 / 37,560 | Open Learning | 2,332 / 1,683 | 31,509 / 23,139 |
| Family Reunification | Points-Based Immigration | -2 / 1,253 | -1,952 / 18,296 | Climate Passport | -2 / -63 | -1,952 / -1,059 |
| Diaspora Bonds | Points-Based Immigration | 437 / 1,387 | 5,492 / 18,296 | Climate Passport | 437 / -63 | 5,492 / -1,059 |
| Sharecropping | Agricultural Guilds | -185 / 617 | -2,189 / 40,403 | Private Owned | -185 / 1,010 | -2,189 / 51,119 |
| Municipal Refuse Collection | Waste Importation | 100 / -161 | -1,357 / 13,645 | Waste to Energy | 100 / 2,123 | -1,357 / 63,769 |
| Pay-as-You-Throw | Recycled | 659 / 4,785 | 7,655 / 60,627 | Debris Mitigation | 659 / 2,519 | 7,655 / 33,517 |
| Client Kingdoms | Proxeny | 4 / 28 | -638 / -64 | Porto Franco | 4 / 12 | -638 / 3,038 |
| Capitulations | Proxeny | 5 / 26 | -1,374 / -64 | Porto Franco | 5 / 42 | -1,374 / 3,038 |
| Development Assistance | Soft Power | 4 / 1,130 | -452 / 22,652 | Solar Compact | 4 / 1,574 | -452 / 32,174 |
| Detente | Soft Power | -48 / 1,769 | -975 / 22,652 | Solar Compact | -48 / 2,445 | -975 / 32,174 |
| Probation | Penitentiaries | -185 / -14 | -2,379 / -1,327 | Rehabilitative Justice | -185 / 35 | -2,379 / -3,173 |
| Problem-Solving Courts | Rehabilitative Justice | -146 / -73 | -3,421 / -3,173 | Restorative Justice | -146 / -84 | -3,421 / -1,540 |
| Right to Counsel | Rehabilitative Justice | -227 / -165 | -3,800 / -3,173 | Restorative Justice | -227 / -176 | -3,800 / -1,540 |
| Race to the Moon | Great-Power Rivalry | 1,316 / 1,990 | 23,875 / 35,159 | Spirit of Adventure | 1,316 / 746 | 23,875 / 12,840 |
| Developmental State | Great-Power Rivalry | 596 / 2,579 | 8,275 / 35,159 | Spirit of Adventure | 596 / 967 | 8,275 / 12,840 |

Every pair has a priced or unpriced line better AND one worse (no "simply better / simply worse"). Tuning done on the way:
Megachurches research -3 -> -1 (it was 15 x below both neighbours); Negative Income Tax commerce yield 3 -> 1 (it was 7 x above
both); Monetary Union + Y 0/0/2 and gold 3; Codetermination gold -3 -> -1; Municipal Refuse Collection HIGH -> MEDIUM;
Pay-as-You-Throw gold 6 -> 8; Capitulations gold -2 -> -1; Development Assistance no gold line (the upkeep is its cost);
Detente military production -10 -> -5, WW -15 -> -20; Probation city maintenance -5 -> -10.
Known gaps, judged acceptable: the model does not price crime / disease / pollution / education, attitude, foreign routes,
free unit upkeep or farm yields - so the Justice and Foreign rows and Sharecropping read low (Sharecropping's farm line, about
+1 food +1 commerce on each farm, is worth more than Private Owned's percent lines in a farm-heavy empire). Where a new civic
sits far below a strong CORE neighbour (Fiat Money, Waste to Energy, Recycled, Remote Work) it is still above or near the
other neighbour; those core civics are the strongest of their categories already.

## 5. Text changes against the plan (dates were from memory; only fetched facts are used)

- Megachurches: "spreading from the 1970s" -> the page says 1950s onward, fastest in the 1980s-1990s (used).
- Mothers' Pensions: "40 US states by 1920" not on the page -> "other states followed".
- Monetary Union: Latin 1865 and Scandinavian 1873 confirmed (exact days used).
- Flexitime: "West Germany 1967" not found (en Flextime, de Gleitzeit) -> inventors Kammerer and Haller, Haller's 1971 company.
- Codetermination: Montan 1951 (de page, April / June 1951) and 1976 Act confirmed.
- Comprehensive Schools: "Sweden 1962" not found -> Holyhead 1949, Circular 10/65, Finland 1970s (sv Grundskola).
- Family Reunification: 1965 Act confirmed; "European family reunion rules 1970s" not found -> present-day European rules.
- Diaspora Bonds: Israel Bonds 1951 confirmed; India 1998 not fetched -> dropped.
- Sharecropping: mezzadria / metayage confirmed (no Tuscany date) -> post Black Death northern Italy and southeastern France.
- Municipal Refuse Collection: the Public Health Act 1875 page does not name refuse; the household "moveable receptacle" duty is
  from en Waste management (used, cited).
- Pay-as-You-Throw: "South Korea 1995" not on the page -> dropped; US 1970s confirmed, San Francisco 1932, 6,000 communities 2000.
- Client Kingdoms: Herod and Juba II confirmed (Juba 25 BC - AD 23).
- Capitulations: "Venice 15th c." not on the page -> 1569 France (first well documented), 1740, abrogated 1914, ended 1923.
- Development Assistance: Colombo Plan 1950 / 1 July 1951 and the 1970 0.7 target confirmed.
- Detente: 1969-79 and SALT I 26 May 1972 confirmed; "verified by satellites" not on the fetched pages -> dropped.
- Probation: "Massachusetts law 1878" not found -> Boston 1830 and John Augustus 1841; Act of 21 August 1907 confirmed.
- Problem-Solving Courts: Miami 1989 confirmed; "mental-health courts 1990s" -> Kaye 1993-2008 and the court types listed.
- Right to Counsel: 1949 Act and Gideon 1963 confirmed.
- Race to the Moon: 1957-1975 confirmed.
- Developmental State: "Johnson 1982" year not on the page -> book named without a year; Korea not named (East Asia).

## 6. Sources (Wikipedia plain-text extracts fetched 2026-12-05 into `..\..\ZV\_work\src\`; URL on line 1 of each file)

en: Megachurch; Mothers' pensions; Negative income tax; Mincome; Latin Monetary Union; Scandinavian Monetary Union; Flextime;
Codetermination in Germany; Comprehensive school; Circular 10/65; Education in Sweden; Family reunification; Hart-Celler Act;
Israel Bonds; Sharecropping; Metayage; Public Health Act 1875; Waste management; Pay as you throw; Client state; Herod the
Great; Juba II; Capitulations of the Ottoman Empire; Colombo Plan; Official development assistance; Detente; Strategic Arms
Limitation Talks; Probation; Probation of Offenders Act 1907; Drug court; Problem-solving courts in the United States; Legal
Aid and Advice Act 1949; Gideon v. Wainwright; Space Race; Developmental state. de: Gleitzeit; Montan-Mitbestimmungsgesetz.
sv: Grundskola.

## 7. Doubts for the coordinator

1. Deposit Return dropped for Garbage's 21 (decision 10) - the alternative would be dropping Zero Waste (ZX, col 147).
2. "Race to the Moon" as the display name (core victory owns "Space Race").
3. Development Assistance carries a new attitude reason key (TXT_KEY_CIVIC_ATTITUDE_HZ_ZW_AID) in the ZW GameText file.
