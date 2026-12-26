# Review of batch ZX (17 sidegrades from column 120) - r14-rev-c, 2026-12-05

Pre-review generator kept as `_work\gen_zx.py.pre_review`; changes applied by `_work\rev_edit_zx.py` plus two follow-ups
(a comment that had swallowed Universal Jurisdiction's crime line, fixed; disease -5 -> -4 for the validator's range).
Every changed number carries `# r14-rev-c:`. Fact pages fetched by me: `..\..\ZV\_work\rev_checks_zx*.txt` ->
`..\..\ZV\_work\rev_src\` (sentence dump of the first run in `..\..\ZV\_work\rev_zx_out.txt`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_zx.py` | byte-identical to the staged XML (md5 be959686 / bb2ceef5) | regenerated (a0fcf02b / fb85a884) |
| `names_r14.py --batch ZX` | 0 clashes | 0 clashes |
| `validate_r14.py staging\ZX` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 0 buildings | same |
| `verify_civ_r14.py ZV ZW ZX` | 0 errors, 17 staged = 17 plan rows | same |
| `side_r14.py ZX` | 17 SIDEGRADE (model) | 17 SIDEGRADE |

Categories with all three batches: Agriculture, Currency, Education, Garbage, Religion, Welfare, Workforce (and the full live
ones) at 21 - none past 21; Foreign, Justice, Purpose, Immigration 20; Language 19; Cities / Doctrine / Family 15. Columns
121-153, none before 40. New Types only, no merge entry. Deposit Return dropped (decision 10) is recorded by verify.

## 2. Engine

All tags are read by `CvCivicInfo::read` and act for civics (`iNonStateReligionHappiness`, `iGreatPeopleRateModifier`,
`iTradeRoutes`, `TradeYieldModifiers`, `Hurrys`, `SpecialistValids`, `BuildingHappinessChanges`, `iAttitudeShareMod`,
`iWarWearinessModifier`, `iDistanceMaintenanceModifier`, `iCivicPercentAnger`, `ImprovementYieldChanges` farm,
`CivicAttitudeChanges` Garbage block, `PropertyManipulators`, the rest as in ZW). Seeker Spirituality has no
`bStateReligion`, as its text says. No dead tag, no `iInflation`. Farm yields are seen by the AI (`AI_civicValue`
improvement term); properties and `iAttitudeShareMod` are not - the weights 2-3 sit on exactly those rows.

## 3. Sidegrades judged by hand

| civic | finding | change |
|---|---|---|
| Free Movement Area (124) | Points-Based Immigration (109, same HIGH) out-traded it: great people +10, production, research against one route and trade +5 | + gold 3 (S16 -6 -> 324, PBI 1,420 keeps its great people) |
| Regenerative Agriculture (146) | Lab-Grown Food (141) has the SAME -10 / -10 pollution plus food, gold, largest-city happiness; Regenerative kept only health +2 and a cheaper upkeep | pollution -15 / -15: the clean-land civic against LGF's food |
| Hazardous Waste Manifests (125) | Recycled (109, same HIGH) was better in every line but disease (equal health, more pollution cut, yields, +1 happiness) | health 2 -> 3, production -1 dropped, disease -3 -> -4 (validator ceiling); strategy text follows |
| Climate Diplomacy (147) | Solar Compact (131) and Planetary Defense Coalition (161) beat it in nearly every line | health 1 -> 2, culture 2 -> 4, air -10 -> -15 (S16 -156 -> -85; the two neighbours keep maintenance / research) |
| Universal Jurisdiction (121) | at peace Rehabilitative (104, HIGH) and Restorative Justice (131, MEDIUM) beat it - only war weariness was its own | upkeep HIGH -> MEDIUM, culture 3 -> 5; "for a high upkeep" -> "at the cost of some gold" |

Accepted as real trades: Seeker Spirituality (great people, every faith content, no state religion vs state-religion
civics); Inflation Targeting (+1 content, no inflation, MEDIUM vs Digital's crime cut / foreign routes and Cryptocurrency's
yields); Four-Day Week (+2 content, +1 health vs Teleoperated's production; against Automated (147) only the happiness edge
is its own - Automated is a strong core civic, as Recycled in ZW); Regularization; Land Sparing (farm +2 food is flat:
at column 153 ~10-20 farms per city = +20-40 food against Lab-Grown Food's 5 percent food and largest-city happiness -
comparable, not dominant; Bioregenerative's hydroponics line is for space colonies); Zero Waste (double pollution cut vs
Producer Responsibility's health and cheaper upkeep, vs Off-Planet Dumping's health / growth); Regional Integration;
Parliamentary Ombudsman; Truth Commissions; Sustainable Development, Moonshot Missions, Wellbeing Budget (High Frontier is a
space-maintenance civic, Harvest of the Sun a megastructure civic - each Purpose row trades with both).

## 4. Living persons (decision 19) and facts

Taken out: Sven Erlandson ("A book of 2000, Spiritual but not Religious, described it as a movement in America"); Kenneth
Roth ("supporters argue ... that the principle allowed Israel to try Adolf Eichmann in 1961"); Rhys Green, a fifth living
person the author had not listed ("compared by Green and colleagues in 2005" -> "set side by side in a study of 2005");
Gro Harlem Brundtland ("the report of the World Commission on Environment and Development, published by the United Nations
in October 1987"); Grant Robertson ("presented ... by the Minister of Finance"). Persons left are dead: Reagan, Keynes,
Eichmann, Alfonsin, Mandela, Tutu, Montesquieu, Robin Murray (died 29 May 2017, page fetched).

Fixed facts: Basel Convention "of 1992" -> "signed in 1989 and in force from 1992" (opened for signature 21 March 1989);
Four-Day Week "economists doubt ... some jobs would only grow more stressful" -> the page's "experts" and its reason
(little wasted time, workers would have to work faster).

Confirmed on fetched pages: SBNR contemporary usage, 1960s Romantic movement, Pew 15 -> 20 percent 2007-2012; NZ PTA March
1990 0-2 percent, NZ / Canada / UK early 1990s, Germany earlier, Fisher's gold-standard proposal; 100-80-100, Belgium 38
hours, Japan 2021, Keynes 1930 15-hour week; Nordic 1952 / 1 July 1954 / Iceland 1966, Schengen 1985 / 1990, 29 countries;
IRCA 6 November 1986, 1 January 1982, ~3 million applied, 2.7 million approved, employer fines and validity clause; Rodale
early 1980s, 1987-88 books, 2020 review of 229 articles and 25 websites; land sharing vs sparing; RCRA 1976 amending the
1965 act, cradle to grave, generators / transporters; Love Canal Hooker 1940s, 19,800 tonnes, school district 1953; ZWIA
2002, Murray, San Francisco 2002 / 2009; ECSC Treaty of Paris 1951, first step; ASEAN Declaration Bangkok 8 August 1967;
UNFCCC 154 states 1992, in force 1994, 198 parties, Paris 2016, 1.5 degrees; universal jurisdiction Belgium 1993, Rwandans
2001, Australia ... Senegal, Spain, US; Swedish ombudsman 1809, Riksdag, Chancellor of Justice, Montesquieu, six-year
terms; Uganda 1974 (since 1971), CONADEP 15 December 1983, South Africa 1995 / 1996, Mandela, Tutu, amnesty; Our Common
Future October 1987 and its definition; Horizon Europe May 2018, 100 billion euros 2021-2027, five missions (150 regions, 3
million people, oceans, 100 cities, 100 living labs); Wellbeing Budget 30 May 2019, Labour-led coalition, mental health,
children, Maori and Pasifika, agency silos, test website two days early.

## 5. Text and art

ASCII, no percent sign, no ':' in a Description; strategies carry no numbers. Icons: Free Movement Area shows "two plain
flags" (no national flag) and a red-and-white barrier (not a cross); Climate Diplomacy and Universal Jurisdiction globes
carry no emblem; no real face.

## 6. Open

- Four-Day Week and Hazardous Waste Manifests stay clearly below Automated / Recycled in sum (strong core civics);
  they are sidegrades on one axis each (happiness, health / disease). The AI soak shows whether AIs ever pick them.
