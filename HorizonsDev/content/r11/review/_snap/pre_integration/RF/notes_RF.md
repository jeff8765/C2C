# Batch RF - the Forum (round 11 "Grandeur", thread FORUM): notes

Author `r11-rf`, 2026-11-28. Generator `_work\gen_rf.py` (ONE table); checker `_work\verify_rf.py`; fact check
`_work\factcheck_RF.md`. Scout page `content\r11\scout\forum.md`.

**Reviewed 2026-11-28 by r11-rev-t1 on the FINAL plan - read `_work\review_RF.md` first; where this file disagrees
with it, the review holds** (the Pamphleteer is dropped - the thread has no unit; both re-homes accepted; capstone at
the capstone rule; Mass Petitions is Renaissance; four wonders brought inside 1-1.6 x their era medians; all eight
quotations read verbatim by the reviewer).

## 1. The list (written first; every name passed through `names_r11.py --mine RF`: all free)

Technologies (draft `must` rows of RF; the two spares Secret Ballot and Digital Deliberation are not placed):

| tech | name | era | plan (2026-11-28) |
|---|---|---|---|
| TECH_HZ_MIXED_CONSTITUTION | Mixed Constitution | Classical | x 41, cost_col 37 |
| TECH_HZ_THING_ASSEMBLIES | Thing Assemblies | Medieval | x 48, cost_col 42 |
| TECH_HZ_PAMPHLETEERING | Pamphleteering | Renaissance | x 74, cost_col 60 (placed while this batch was written) |
| TECH_HZ_POLITICAL_PARTIES | Political Parties | Renaissance | x 73, cost_col 60 |
| TECH_HZ_MASS_PETITIONS | Mass Petitions | Industrial | not placed: PROVISIONAL |
| TECH_HZ_OPINION_POLLING | Opinion Polling | Atomic | not placed: PROVISIONAL |
| TECH_HZ_CITIZENS_ASSEMBLIES | Citizens' Assemblies | Information | not placed: PROVISIONAL |
| TECH_HZ_INTERGENERATIONAL_REPRESENTATION | Intergenerational Representation | Transhuman | not placed: PROVISIONAL |

Items (REG = ordinary building, WW = World Wonder, NW = National Wonder; space = CISLUNAR + SOLAR_SYSTEM):

| Type | name | kind | tech | gates | effect in one line |
|---|---|---|---|---|---|
| BUILDING_HZ_COMITIUM | Comitium | REG | Mixed Constitution | - | happiness, culture, gold |
| BUILDING_HZ_CURIA_JULIA | Curia Julia | WW | Mixed Constitution | Comitium, pop | culture, gold, happiness, every Comitium stronger, Great Statesman points |
| BUILDING_HZ_THING_MOUND | Thing Mound | REG | Thing Assemblies | - | happiness, culture, less crime |
| BUILDING_HZ_TYNWALD_HILL | Tynwald Hill | WW | Thing Assemblies | Thing Mound | culture, every Thing Mound +1 happy, Great Statesman points |
| BUILDING_HZ_PAMPHLET_PRESS | Pamphlet Press | REG | Pamphleteering | - | culture, research, education |
| BUILDING_HZ_THOMASON_TRACTS | Thomason Tracts | WW | Pamphleteering | Pamphlet Press | research, culture, every Pamphlet Press stronger, Great Scientist points |
| UNIT_HZ_PAMPHLETEER | Pamphleteer | unit (entertainer line) | Pamphleteering | - | raises education where stationed; its Entertain action brings culture and shortens anarchy; upgrades to Celebrity |
| BUILDING_HZ_POLITICAL_CLUB | Political Club | REG | Political Parties | - | happiness, gold, culture, less war weariness |
| BUILDING_HZ_CAMPAIGN_COMMITTEE_ROOM | Campaign Committee Room | REG | Mass Petitions | - | happiness, culture |
| BUILDING_HZ_CAPSTONE_FORUM | Abolition Committee | NW capstone | Mass Petitions | 2 Pamphlet Presses, 2 Campaign Committee Rooms | every Pamphlet Press and Campaign Committee Room +1 culture; +3 culture, 1 Lawyer slot, Great Statesman points; Tradition of the Forum. Sized to the capstone rule (value 16.5 against 1.5 x iCost x median = 13.0; first draft 52, trimmed after the RP ruling of decision 10) |
| BUILDING_HZ_POLLING_INSTITUTE | Polling Institute | REG | Opinion Polling | - | gold, research, happiness |
| BUILDING_HZ_DELIBERATION_HALL | Deliberation Hall | REG | Citizens' Assemblies | - | happiness, culture, research |
| BUILDING_HZ_PALAIS_DIENA | Palais d'Iena | WW | Citizens' Assemblies | Deliberation Hall | culture, research, happiness, every Deliberation Hall stronger |
| BUILDING_HZ_FUTURE_DESIGN_COUNCIL | Future Design Council | REG space | Intergenerational Representation | Bernal Sphere, city above 60 while built | research, culture, happiness, 1 Lawyer slot |
| BUILDING_HZ_GENERATIONS_CHAMBER | Generations Chamber | REG space | Intergenerational Representation | Future Design Council | maintenance down, gold, health |

Quotas (guide 4.1, T = 8): ordinary 9 (>= T + 1, one on every technology), 2 of them space on the latest
technology; World Wonders 4 = round(8 / 2), at most one per technology; capstone 1 (on Mass Petitions, index 4 of
0-7); units 1 (the task allows at most 2, "one or none" if no honest unit exists - section 5).

Re-home proposals (`rehome_RF.tsv`): The Althing (WW, HC, Parliaments) -> Thing Assemblies; National Citizens'
Assembly (NW, FW, Cybersocial Integration) -> Citizens' Assemblies.

## 2. Technologies, the plan and PROVISIONAL prices

`gen_rf.py` reads `content\r11\TECH_PLAN_R11.tsv` at every run (`weave\plan_by_thread_r11.tsv` did not exist on
2026-11-28). At the last run the plan held four RF rows: Mixed Constitution (x 41, cost_col 37, OR Historiography,
AND Democracy + Aristocracy, required by Constitution), Thing Assemblies (x 48, cost_col 42, OR Medieval Lifestyle,
required by Parliaments), Pamphleteering (x 74, cost_col 60, OR Representative Democracy, required by Journalism)
and Political Parties (x 74, cost_col 60, OR Representative Democracy, required by Communism and Fascism).
**PROVISIONAL** (priced at the middle cost_col of the live technologies of the draft era): Mass Petitions
(Industrial, 67), Opinion Polling (Atomic, 79), Citizens' Assemblies (Information, 92), Intergenerational
Representation (Transhuman, 115). No spare row of RF (Secret Ballot, Digital Deliberation) is placed; none dropped.
A dropped technology or a placed spare makes `main()` stop with "technologies not matching": then move its items
to the nearest RF technology / give the spare a TECHS row and one building (guide 4.2).

Pedia texts follow the plan's arrows: Mixed Constitution names only the Constitution as resting on it; Thing
Assemblies says local courts "fed" the common law (Common Law stands in the same column); Pamphleteering leads to
Journalism (Liberalism is earlier in the tree). Direct technology effects (2 of 8): Mixed Constitution and Mass
Petitions `iHappiness:1`.

## 3. Re-homes (rehome_check.py does not know round-11 technologies: proxies of the same cost column)

| Type | from | to | verdict |
|---|---|---|---|
| BUILDING_HZ_ALTHING (WW, HC) | Parliaments (cost col 48) | Thing Assemblies (42) | proxy TECH_CIVIL_SERVICE (42): SAFE-EARLIER, -6, nothing stranded; its ObsoleteTech Representative Democracy stays |
| BUILDING_HZ_CITIZENS_ASSEMBLY (NW, FW) | Cybersocial Integration (109) | Citizens' Assemblies | proxy TECH_MEGACITIES (95): SAFE-EARLIER, -14; at the provisional 92 it would be -17, OUTSIDE the -15 limit for a National Wonder: accept only if the plan gives Citizens' Assemblies cost_col 94 or later |

Not proposed: the Commissioner for Future Generations (FW NW, Gerontocracy): proxy TECH_NANOMORPHICS (118) says
SAFE-EARLIER (-13), but it needs a Centenarian Senate (Gerontocracy) in the city and would wait anyway. RF's
Intergenerational Representation content is space-only and does not repeat it. If the Althing moves, Thing
Assemblies holds two Thing wonders (the Althing and Tynwald Hill), different places; coordinator decides.

## 4. Space buildings and the round-9 caps (verify_rf.py section 5)

Both sit on Intergenerational Representation (Transhuman), under the Transhuman ORDINARY-building line of
ROUND9_GUIDE 5 (commerce <= 60, production <= 15, happiness + health <= 5, slots <= 2, one percent modifier <= 3,
maintenance -5):

| building | flat commerce | production | happy + health | slots | other |
|---|---|---|---|---|---|
| Future Design Council | 30 (15 research, 15 culture) | 0 | 2 | 1 Lawyer | gate Bernal Sphere + ONE-TIME population > 60 |
| Generations Chamber | 20 gold | 0 | 2 health | 0 | iMaintenanceModifier -5; air pollution -15 (10-35); gate Future Design Council |

No food, no per-citizen effect, no percent modifier, iHurryCostModifier 10000, ratings 1/1/1/1, iConquestProb 66,
categories exactly CISLUNAR + SOLAR_SYSTEM. Citizens' Assemblies (Information) gets no space building: the R9 caps
have no Information line and cislunar cities begin in the Nanotech era. Overlap checked against BC's Petition
Commons, Participatory Budget Council, Citizens' Jury Hall (the planning cell), Chamber of Lots, OH's Habitat
Council Hall and BG's Geodesic Moot / Forum Charter: none is a future-generations institution.

## 5. Units

- **Pamphleteer** (UNIT_HZ_PAMPHLETEER, Pamphleteering): clone of UNIT_ENTERTAINER (UNITCOMBAT_ENTERTAINER,
  UNITAI_PROPERTY_CONTROL; education +3 while stationed; MISSION_ENTERTAIN_CITY: culture and a shorter anarchy).
  Edits: Type, texts, PrereqTech, Capture itself, `Buildings` (the seven ritual dances) REMOVED, own button. Upgrades
  to UNIT_CELEBRITY like its clone (Mass Media, live column 92; Pamphleteering x 74: open for 18 columns). No edge
  into it (the Entertainer keeps its line), so no zDepend file and no live unit is hidden. Precedent for a parallel
  entertainer-line unit: UA's Vaudeville Troupe. Role scan by hand: its one edge equals the live Entertainer ->
  Celebrity edge; neither unit has a resource or building gate.
  **iCost 525, not the rule**: median_unit at cost_col 60 is 2,320 (a single military data point); 525 is that
  column's min_unit, between the Entertainer (250) and the Celebrity (886). Reviewer decides.
  DOUBT: the Entertain mission is the nearest honest mechanism (pamphlets were read aloud and sold in taverns and
  coffee-houses), but the button still says "Entertain". If the coordinator finds it not honest enough, drop the
  unit (the task allows none).
- Only one unit: the other candidates have no honest game mechanism (Organiser, Consul, Pollster) or cut across
  other batches (Lictors across UB's Vigiles line; spies are UB's / UD's).

## 6. For other batches / the coordinator

- **Civics (ID / IE)** that could strengthen RF buildings: Free Press (Pamphleteering) -> Pamphlet Press;
  Two-Party System (Political Parties) -> Political Club; Universal Suffrage (Women's Suffrage) -> Campaign Committee
  Room; Deliberative Democracy (Citizens' Assemblies) -> Deliberation Hall and Comitium; Intergenerational Justice
  (Millennial Institutions) -> Generations Chamber and Future Design Council. The live round-8 civic Trustees of
  Posterity (VA) fits the Generations Chamber too.
- **NA**: PROMOTION_HZ_TRADITION_FORUM is staged in NA; the capstone carries its FreePromoTypes block (the
  generator checks at every run and leaves the block out if the promotion disappears).
- **Stories (EA EB EC)**: Tynwald Day petitions on the hill, the Putney Debates (1647), the sugar boycott, the
  Literary Digest poll (1936), a citizens' assembly weekend.
- **JB projects**: the Chartist Petition (1842, over three million signatures), a Thousand-Year Charter.
- **Spares** if placed: Secret Ballot -> Polling Station; Digital Deliberation -> Participation Platform (space).
- **Coordinator**: the two re-homes; the Pamphleteer's honesty and price (525 instead of the column median).

## Sources

Read 2026-11-28 directly from Wikipedia / Wikiquote / primary texts (the shared WebSearch budget was exhausted).

Technologies
- Mixed Constitution: Polybius VI.11 (Paton, Loeb 1923; LacusCurtius text, quote checked word for word); Cicero, De
  re publica 54-51 BC; Montesquieu 1748; US constitution 1787 (draft row, scout page forum.md; standard).
- Thing Assemblies: Althing 930 (Wikipedia "Tynwald"); Gulating, Tynwald, moots, Cortes of Leon 1188 (draft row,
  scout page); quote: Dasent's Njal's Saga (1861), sagadb.org text.
- Pamphleteering: Thomason collection over 22,000 items 1640-1661 (Wikipedia "Thomason Collection of Civil War
  Tracts"); Areopagitica 1644 (Dartmouth Milton Reading Room text); Putney 1647 (scout page); Common Sense 10 January
  1776 (Wikipedia "Common Sense"); Reformation pamphlets, censorship collapse 1641 (standard).
- Political Parties: Exclusion Crisis 1679-1681, Whigs and Tories (Wikipedia); Burke 1770, Michels 1911 (draft row);
  Federalist No. 10 (Avalon Project text).
- Mass Petitions: society founded 22 May 1787, twelve men, nine Quakers (Wikipedia "Society for Effecting the
  Abolition of the Slave Trade"); medallion and motto 1787 (Wikipedia "Wedgwood anti-slavery medallion"); 1807;
  Chartist petitions 1839 1.3 million, 1842 over three million (Wikipedia "Chartism"); New Zealand 1893 nearly 32,000
  (Wikipedia "Women's suffrage in New Zealand").
- Opinion Polling: Literary Digest 1936, ten million polled, 2.38 million replies, Landon; Gallup's sample of 50,000
  (Wikipedia "The Literary Digest"); Mass-Observation 1937 (Wikipedia); Lincoln quote: National Park Service text of
  the first debate, Ottawa, 21 August 1858.
- Citizens' Assemblies: deliberative poll described 1988 (Wikipedia "Deliberative opinion poll"); British Columbia
  2004, 160 drawn by lot plus a chair; Ireland 2016-2018 (Wikipedia); Convention citoyenne pour le climat, 150 by
  lot, October 2019, seven weekends, 149 proposals June 2020 (French Wikipedia); Thucydides II.40, Crawley (MIT
  Classics text).
- Intergenerational Representation: Finland's Committee for the Future (Wikipedia "Parliament of Finland"; 1993
  from VA notes, eduskunta.fi); Knesset 2001-2006 (VA notes, fdsd.org); Hungary 2008 (Wikipedia "Future
  generations"); Wales 2015 (Wikipedia "Future Generations Commissioner for Wales"); future design 2012, Yahaba
  (Japanese Wikipedia "Future Design"); UN Declaration on Future Generations 2024, A/RES/79/1 (un.org Summit of the
  Future page); Burke, Reflections 1790 (Wikisource text).

Buildings and unit
- Comitium: NW corner of the Forum, Rostra and the rams of Antium 338 BC, Cosa, Campus Martius (Wikipedia
  "Comitium", "Rostra").
- Curia Julia: 44 BC Caesar, 29 BC Augustus, fire 283, Diocletian, modern copies of the doors, 1930s (Wikipedia
  "Curia Julia"); Sant'Adriano, Honorius I, 630 (Wikipedia "Sant'Adriano al Foro").
- Thing Mound: functions of the thing (general; no place named).
- Tynwald Hill: four circular platforms, rush-strewn path to the chapel, Tynwald Day usually 5 July, laws in Manx
  and English, petitions, Lieutenant Governor, 979 by tradition, oldest continuous, millennium 1979 (Wikipedia
  "Tynwald", "Tynwald Day").
- Pamphlet Press: jobbing presses, quarto tracts, hawkers (general history of the book, no figure).
- Thomason Tracts: shop in St Paul's Churchyard, nearly 23,000 items, 1,983 volumes, chronological order, 1762 via
  Bute for George III (the biography page says 1761), British Museum, British Library (Wikipedia, both pages).
- Political Club: King's Head tavern, Chancery Lane, about 1675, Green Ribbon about 1679, election committee 1679
  (Wikipedia "Green Ribbon Club"); Breton Club, Dominican refectory, 152 clubs by 10 August 1790 (Wikipedia
  "Jacobins").
- Campaign Committee Room: local committees and petition sheets (abolition and Chartist pages above; general).
- Abolition Committee: 22 May 1787, James Phillips's shop at 2 George Yard, nine Quakers and three Anglicans, Sharp
  chairman, Clarkson (Wikipedia "Society for Effecting ...", "Granville Sharp"); seal; 1807.
- Polling Institute: survey method (general; no firm named).
- Deliberation Hall: assembly practice (BC, Ireland, France pages above).
- Palais d'Iena: Perret, 1937 Exposition, museum opened in a first wing 1939, one of three permanent buildings of
  1937, CESE seat since 1960 (French Wikipedia "Palais d'Iena"); the Convention (above).
- Future Design Council, Generations Chamber: extrapolations from future design and the offices above.
- Pamphleteer: Lilburne, Defoe, Swift, Paine (standard biography).
