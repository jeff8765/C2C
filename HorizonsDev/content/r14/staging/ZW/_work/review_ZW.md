# Review of batch ZW (21 sidegrades below column 120) - r14-rev-c, 2026-12-05

Pre-review generator kept as `_work\gen_zw.py.pre_review`; my changes are applied by `_work\rev_edit_zw.py` (exact replaces)
plus one follow-up (Right to Counsel crime -5 -> -6); every changed line carries `# r14-rev-c:`. Fact pages fetched by me:
`..\..\ZV\_work\rev_checks_zw*.txt` -> `..\..\ZV\_work\rev_src\`.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_zw.py` | byte-identical to the staged XML (md5 84497a19 / 5a475e6f) | regenerated (7fe67b31 / 2d530245) |
| `names_r14.py --batch ZW` | 0 clashes | 0 clashes |
| `validate_r14.py staging\ZW` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 0 buildings | same |
| `verify_civ_r14.py ZV ZW` | 0 errors | 0 errors |
| `side_r14.py ZW` | 21 SIDEGRADE (model) | 21 SIDEGRADE (one row went SIMPLY WORSE mid-review, fixed, below) |

Category counts (validator R14-RUNGS): Religion, Welfare, Workforce reach 21 of 21 with ZX; Immigration 20; none past 21.
Columns 42-119, nothing before 40. New Types only, no merge entry.

## 2. Engine

Every tag is read by `CvCivicInfo::read` (`CvInfos.cpp` 9201-9771) and is a civic tag that acts: `bStateReligion`,
`iStateReligionHappiness`, `iStateReligionBuildingProductionModifier`, `iLargestCityHappiness`, `iExtraHealth`,
`iCivicHappiness`, `iCivicPercentAnger`, `iPopulationgrowthratepercentage`, `iTradeRoutes`, `iForeignTradeRouteModifier`,
`iAttitudeShareMod`, `iImprovementUpgradeRateModifier`, `iDistanceMaintenanceModifier`, `iNumCitiesMaintenanceModifier`,
`iCorporationMaintenanceModifier`, `iMilitaryProductionModifier`, `iWarWearinessModifier`, `iFreeUnitUpkeepMilitaryPopPercent`,
`iGreatPeopleRateModifier`, Yield / TradeYield / Commerce / CapitalCommerce modifiers, `Hurrys`, `SpecialistValids`,
`BuildingHappinessChanges`, `BuildingProductionModifiers`, `ImprovementYieldChanges` (ImprovementType + ImprovementYields,
the shape Open-Field System uses), `CivicAttitudeChanges`, `PropertyManipulators`. No `iInflation`, `iLandmarkHappiness`,
`iCorporationSpreadRate`. The AI sees farm yields (`AI_civicValue`, improvement yield term) and the free military upkeep
(`getFreeUnitUpkeepMilitaryPopPercent() * pop / 300`). `CivicAttitudeChanges` acts on the AI that runs the civic (trap 15):
the Development Assistance text now says exactly that (donors think better of non-aligned states).

## 3. Sidegrades judged by hand (what the model cannot price)

| civic | finding | change |
|---|---|---|
| Sharecropping (60) | farm +1 food +1 commerce is flat per farm; at column 60 a city of 8-10 farms gains ~8-10 food and commerce, far above Agricultural Guilds' 2/2/3 percent and Private Owned's 5/3/3 - simply better in any farm empire for 1 happiness | farm line (1,0,1) -> (0,0,1): the landlord's half is rent. Now commerce + LOW upkeep vs Guilds' food / production and Private Owned's food, happiness (+2 swing) and growth. Flavours GOLD 3 / GROWTH 1; strategy text follows |
| Pay-as-You-Throw (117) | Recycled (109) beat it in happiness (2 swing), health, yields, research and pollution (-15/-15 against -5/-10); PAYT kept only +3 gold and a cheaper upkeep | happiness -1 -> 0, gold +8 -> +10: the cheap-gold civic (gold +5 over Recycled, MEDIUM vs HIGH) against Recycled's yields, health, clean air; against Debris Mitigation gold +13 vs research +6 and satellite happiness / health |
| Development Assistance (104) | Soft Power (103, same upkeep) beat it in great people, gold, research and culture; only +1 trade route and no military / espionage malus left | commerce 0/0/4/0 -> 2/0/6/0 (S16 4 -> 147, Soft Power still 1,130 - keeps its great people and research). Strategy: "donor states think better of one another and of non-aligned states" |
| Problem-Solving Courts (107) | Rehabilitative Justice (104, same upkeep) beat it in happiness, crime and education for 1 gold | health +1 -> +2: now health and disease against happiness and education |
| Right to Counsel (119) | weaker than Rehabilitative Justice in happiness, crime, education at equal gold and upkeep; after crime -5 the tool showed SIMPLY WORSE vs Restorative Justice (131) | crime -3 -> -6 (= Rehabilitative, above Restorative -5): flat +1 happiness, legal-aid offices and free lawyers (2 commerce, 1 espionage, statesman points, -1 crime each) against Restorative's anger, maintenance and upkeep; "crime falls a little" -> "crime falls" |

Accepted as real trades (both neighbours): Megachurches (gold, state-religion production, largest-city content vs
culture / non-state happiness / anger); Mothers' Pensions (growth, cheap vs National Insurance health + happiness);
Negative Income Tax (commerce vs health or happiness); Monetary Union (foreign routes, attitude, MEDIUM vs Gold Standard
/ Credit yields); Flexitime (+2 content and commerce vs Collective Bargaining's production and union happiness, vs Remote
Work's research); Codetermination (anger -5 percent, no corporation surcharge vs CB's flat +1 and +1 production; small
cities prefer CB, large prefer it - S16 ~0 is the small-city side of that trade); Comprehensive Schools (education, cheap
vs great people); Family Reunification / Diaspora Bonds (growth or gold vs Points-Based great people); Municipal Refuse
Collection (health, disease vs Waste to Energy yields); Client Kingdoms, Capitulations (routes vs maintenance / gold);
Detente (war weariness -20 and free military upkeep for 20 percent of population - large for a big standing army - vs
Soft Power's culture); Probation (maintenance, cheap vs happiness / crime); Race to the Moon rates above Spirit of
Adventure in the model only through one-off building production on four buildings - by hand Spirit's great people +10,
culture +4 and 2-point happiness swing outweigh +2 research; Developmental State (production vs commerce).
Upkeep and anarchy follow each category (anarchy 0 in Welfare, Education, Immigration, Garbage). AI weights 2-4 only on
property / attitude rows.

## 4. Facts (pages fetched by me)

Confirmed: Hartford 2,000, Angelus Temple 1923 / 5,300, 350 in 1955-1992, 1980s-1990s, Yoido 830,000 in 2007, 2020 study
(70 percent multi-site, 7.6 services = "about seven"); Illinois 1911, 19th Amendment 1919, monthly maxima, ADC 1935;
Rhys-Williams / Beveridge, Friedman 1962, US experiments 1968-1982, Mincome closed 1979, Dauphin saturation site, 8.5
percent; LMU 23 December 1865, Greece 10 April 1867, Finland / Serbia / Bulgaria, coins only, 1926; SMU 5 May 1873, Norway
1875, "as good as"; Kammerer, 1971 trademark, core time; Montan law April 1951 / in force 7 June 1951, over 1,000,
full parity; 1976 act over 2,000, half, shareholder chairman; one third over 500; Holyhead 1949, Crosland 1965, Finland
1972-1977; Hart-Celler, national origins since the 1920s, seven categories, Statue of Liberty; Israel Bonds Ben-Gurion,
1951, 54 billion, 3 billion pension / treasury funds; sharecropping one half to two thirds, mezzadria / metayage =
halving, post-Black-Death, Reunion 2006, American South after the Civil War; Chadwick 1842, Act of 1875 drafted by Cross
under Disraeli, receptacle, destructors, Nottingham 1874; PAYT San Francisco 1932, 1970s states, 6,000 by 2000; Herod
client king, tax farming for the Senate, Second Temple; Juba II son of Juba I, Numidia then Mauretania 25 BC - AD 23;
capitulations 1569, 1500 / 1530s questioned, 1740, Britain / Holland / Naples / Denmark / Prussia, 8 September 1914, 1923;
Colombo January 1950 / 1 July 1951 / 72 billion; DAC ODA, UN 0.7 target 1970; hotline after 1962, Helsinki 1975,
Apollo-Soyuz July 1975, Afghanistan 1979; probation Boston 1830, Augustus cobbler 1841, Act 21 August 1907, 1948; Miami
1989, key components 1997, Kaye 1993-2008; Legal Aid 1949, 1930 act, "pillars"; Gideon Panama City poolroom 1961, 1963,
Sixth Amendment; Sputnik / R-7 4 October 1957, Gagarin 12 April 1961, Saturn V, July 1969, April 1972 ASTP agreement;
Chalmers Johnson, MITI, regulatory vs developmental.

Changed: Flexitime - Wilhelm Haller named; I could not confirm he is dead (decision 19), so the text now reads "credited in
part to Christel Kammerer, and in 1971 Flextime was registered as a trademark in Britain". Detente - "SALT I
... led to the ABM Treaty" was wrong: both were signed together in Moscow on 26 May 1972 (now said so). Sharecropping -
"one had land and the other labour but no land or cash" came from the page's Roman-freedmen sentence, not the Black Death
one; now "since free land was scarce". All other persons named are dead (Friedman, Rhys-Williams, Ben-Gurion, Kaye,
Chalmers Johnson, Crosland, Nixon, Brezhnev, Gagarin, Kennedy, Gideon, Chadwick, Cross, Disraeli, Augustus, L. Johnson,
Herod, Juba II, Selim II, Charles IX, Kammerer).

## 5. Text and art

ASCII, no percent sign, no ':' in a Description; strategies carry no numbers. Icons: no flag, no real face; the
Megachurch cross is white / gold on deep blue and the Problem-Solving Courts cross is green - neither is the protected
red-on-white emblem; the Ottoman tughra belongs to no living state.

## 6. Open

- Detente's free military upkeep and Race to the Moon vs Spirit of Adventure are hand judgements; the AI soak shows
  whether AIs over-pick either.
