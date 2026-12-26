# Batch FR - round 17 "Mosaic", Renaissance (author r17-a3, 2026-12-19)

23 plan technologies (thin_techs_r17.tsv, batch FR), need 27, staged 27: 20 ordinary, 2 National Wonders, 5 World
Wonders (wonders 7 of 27 = 0.26). Ordinary with production 9 of 20 = 0.45. All texts and numbers live in
`_work\gen_fr.py` (one table; writer `_work\emit_r17.py`, a copy of FL's); never hand-edit the XML.

Checks (last run 2026-12-19): validator `ERRORS: 0  WARNINGS: 0` (23 rows met, owed 0); value tool `VALUE: 27
buildings, 0 flagged, production share 0.45`; cost check `0 PRICE / WEAK line(s)`; names `batch FR: 0 clash(es)`;
own `verify_fr.py` 0 faults.

## 1. The list (tech / col; Type; name; kind; gates; effect; real anchor)

| tech (col) | Type | name | kind | gates | effect (gen_fr summary) | anchor |
|---|---|---|---|---|---|---|
| Renaissance Lifestyle (63) | HZ_BOTTEGA | Bottega | ord | - | +3 prod, +4 culture, +2 gold, GA 1 | Verrocchio's workshop, Florence |
| Astronomy (65) | HZ_RUNDETAARN | Rundetaarn | WW | - | +6 research, culture 4, +1 happy, GSci 3, education 8, tourism 4 | Copenhagen, 1637-1642 |
| Leadership (65) | HZ_WAR_SCHOOL | War School | NW | - | +12 research, +2 culture, +3 XP, +25 pct GG rate (empire), GG 6, education 12 (reviewer: was research 10, GG 3, education 30) | Kriegsschule, Siegen 1616 |
| Political Philosophy (65) | HZ_LEVIATHAN | Leviathan | WW | - | culture 5, research 3, gold 2, +2 happy, GS 3, crime -3 | Hobbes, 1651 |
| Colonialism (66) | HZ_CABILDO | Cabildo | ord | - | +3 gold, +2 culture, +1 happy, -5 pct maintenance, crime -1 | Spanish colonial town council |
| Lead Glass (66) | HZ_FLINT_GLASS_WORKS | Flint Glass Works | ord | - | +4 prod, +3 gold, +2 culture | Ravenscroft, patent 1674 |
| Naval Cannon (66) | HZ_GUN_WHARF | Gun Wharf | ord | bWater | +4 prod, +2 gold, +15 pct ships, +3 XP ships | Portsmouth Gun Wharf 1706-1714 |
| Critical Thought (68) | HZ_ACADEMY_OF_EXPERIMENT | Academy of Experiment | ord | - | +5 research, +2 culture, GSci 1, education 5 | Accademia del Cimento 1657 |
| Heliocentrism (68) | HZ_LENS_GRINDERS_WORKSHOP | Lens Grinder's Workshop | ord | - | +3 prod, +4 research, +1 gold, education 2 | spectacle makers; telescope 1608 |
| Glasshouses (68) | HZ_PINERY | Pinery | ord | - | +2 food, +3 gold, +1 happy, +1 health | pineapple pits, Netherlands 1685 |
| Patent Rights (69) | HZ_MILLWRIGHTS_WORKSHOP | Millwright's Workshop | ord | - | +3 prod, +10 pct prod, +2 research, +1 gold, GE 1 | millwrights; Venice 1416/1474, Brunelleschi 1421 |
| Stock Brokering (69) | HZ_BROKERS_OFFICE | Brokers' Office | ord | - | +5 gold, +10 pct gold, +1 research, +10 pct trade | Jonathan's Coffee-House |
| Calculus (71) | HZ_NAVAL_ARCHITECTS_OFFICE | Naval Architects' Office | ord | bWater | +3 prod, +3 research, +20 pct ships, education 2 | Chapman (1768 / 1775) |
| Explosives (71) | HZ_POWDER_MILL | Powder Mill | ord | - | +6 prod, +3 gold, +2 XP siege, flammability 10 | powder mill process |
| Explosives (71) | HZ_ROYAL_GUNPOWDER_MILLS | Waltham Abbey Powder Mills | WW | - | +8 prod, +10 pct prod, gold 3, research 2, culture 3, GE 2, XP siege/gun | Waltham Abbey, mid-17th c |
| Artificial Cold (72) | HZ_YAKHCHAL | Yakhchal | ord | - | +2 health, +1 happy, food kept 10, +2 gold | Persian ice house; Akbar's ab-dar khana |
| Liberalism (72) | HZ_DEBATING_SOCIETY | Debating Society | ord | - | +3 culture, +3 research, +1 gold, +1 happy, education 3 | London debating societies, 18th c |
| Mine Warfare (72) | HZ_SAPPERS_SCHOOL | Sappers' School | ord | - | +4 prod, +1 gold, +1 research, +10 pct defence, +3 XP siege, preparedness 3 | sappers, Vauban |
| Mine Warfare (72) | HZ_BOCK_CASEMATES | Bock Casemates | WW | - | +50 pct defence, culture 4, prod 3, gold 2, +1 happy, GG 3, tourism 5, preparedness 8 | Luxembourg, casemates enlarged 1744 |
| Constitution (73) | HZ_LAW_LIBRARY | Law Library | ord | - | +3 research, +2 culture, +1 gold, crime -1, education 3 | Gray's Inn / Lincoln's Inn libraries |
| Elixirs and Tonics (73) | HZ_PUMP_ROOM | Pump Room | ord | - | +1 health, +1 happy, +3 gold, +1 culture | Bath Pump Room 1706 / 1795 |
| Rifling (73) | HZ_RIFLE_MAKERS_SHOP | Rifle Maker's Shop | ord | - | +5 prod, +3 gold, +2 XP gun | Kollner 1498, Kotter 1520, Baker 1800 |
| Rifling (73) | HZ_PROOF_HOUSE | Proof House | NW | - | +6 prod, +10 pct prod, +20 pct military prod, +3 gold, +3 XP gun, preparedness 5, crime -6 | Gunmakers' Company 1637, proof house 1657 |
| Representative Democracy (75) | HZ_BURGESSES_HALL | Burgesses' Hall | ord | - | +2 happy, +3 culture, +2 gold, crime -1 | House of Burgesses 1619 |
| Representative Democracy (75) | HZ_FANEUIL_HALL | Faneuil Hall | WW | - | +3 happy, gold 5, culture 5, +20 pct trade, GS 3, tourism 5 | Boston, opened 1742 |
| Political Parties (76) | HZ_HUSTINGS | Hustings | ord | - | +2 happy, +3 culture, +2 gold, +1 research | hustings platform (by 1719) |
| Mutual Aid (78) | HZ_BUILDING_SOCIETY | Building Society | ord | - | +4 gold, +1 happy, +1 health, crime -2 | Ketley's, Birmingham 1775 |

All Types and names claimed with `names_r17.py --mine FR` (free at claim time); `--batch FR` 0 clashes. Concepts
checked against live names (bgrep): dropped because taken or too close: Learned Journal Office (Learned Journal Press),
Customs House (core Customs Office), Muniment Room, Pamphlet Press, Inns of Court, Notary's Office, Subscription /
Circulating Library, Casa de Contratacion, Caucus Club (Political Club is live at Political Parties).

## 2. Wonders (decision 4.3)

- World Wonder dates in the Renaissance span (1450-1750): Rundetaarn 1637-1642; Leviathan 1651; Waltham Abbey Powder Mills
  (powder made from the mid-17th century; Crown purchase 1787 told as later history); Bock Casemates (Vauban 1684,
  casemates enlarged 1744); Faneuil Hall opened 1742.
- National Wonders: War School (the first military academy, Siegen 1616 - every nation could found one officers'
  school) and Proof House (the national gun-proving house, London 1637 / 1657).
- Need-2 rows: Explosives, Mine Warfare, Representative Democracy each get one ordinary + one World Wonder; Rifling one
  ordinary + one NW.
- Leviathan is a book as a World Wonder: core precedent of works as wonders (Almagest, Aesop's Fables, Hippocratic
  Oath).
- Faneuil Hall: the text says plainly that Peter Faneuil was a slave trader and the hall was funded in part by
  slave-trade profits (museum-label tone, as the source).
- No strong empire-wide effect: all effects are city-local (iExperience, iGreatGeneralRateModifier and
  iMilitaryProductionModifier are city tags; no Global* tag).
  REVIEWER r17-rev2: wrong for iGreatGeneralRateModifier - it is PLAYER-wide (engine c2cbuild21
  `CvPlayer.cpp:7572`, processBuilding; memory note c2c-xml-validation-gotchas). The War School's +25 percent Great
  General rate is therefore empire-wide; live precedents of the same era: Independence Hall (WW, Representative
  Democracy, 25), Srirangapatna Fort (WW, War Rockets, 20), Palaces of Abomey (WW, Military Tradition, 15), Royal
  Artillery College (WW, Gunnery, 15); a National Wonder at 25 also exists (Capstone Sword, General Staff). Kept.

## 3. Numbers (decision 4.4 / 4.5) and live neighbours

Prices are the house rule (cost tool, exact). Value per 1,000 iCost from `value_r17.py` (targets REN ordinary
13.1-30.3, NW 32.1-79.1, WW 9.2-14.8). Neighbour = live building of the same plan row with its audit value per 1,000
(`building_values.tsv`).

| item | iCost | per 1,000 | live neighbour (per 1,000) |
|---|---|---|---|
| Bottega | 395 | 24.2 | Journeymen's Hostel (11.1) |
| Rundetaarn | 2550 | 14.7 | Observatory (104.3), Copernicus' Observatory (WW 4.2) |
| War School | 850 | 32.8 | Guard Dog Trainer (39.6), Garrison (-5.0) |
| Leviathan | 2550 | 13.0 | Ain-i-Akbari (NW 11.4) |
| Cabildo | 440 | 24.3 | Yerba Mill (10.7) |
| Flint Glass Works | 440 | 18.2 | Murano Glassmakers (WW 10.3) |
| Gun Wharf | 440 | 17.5 | East India Company (WW 3.6) |
| Academy of Experiment | 455 | 23.1 | Museum Wormianum (WW 13.1) |
| Lens Grinder's Workshop | 455 | 19.7 | Rudolphine (WW 9.1) |
| Pinery | 455 | 21.5 | Orangery (15.9) |
| Millwright's Workshop | 475 | 24.1 | Patent Office (5.1) |
| Brokers' Office | 475 | 15.0 | Stock Market (-44.8), Wall Street (WW 3.4) |
| Naval Architects' Office | 495 | 16.1 | Kerala School of Mathematics (WW 24.9) |
| Powder Mill | 495 | 16.7 | Ammunitions Workshop (-0.4) |
| Waltham Abbey Powder Mills | 2970 | 11.9 | Ammunitions Workshop (-0.4) |
| Yakhchal | 515 | 19.6 | Sorbet House (10.4) |
| Debating Society | 515 | 19.4 | National Library Service (NW 79.1) |
| Sappers' School | 515 | 16.1 | Landmines (-8.1) |
| Bock Casemates | 3090 | 12.2 | Landmines (-8.1) |
| Law Library | 535 | 18.7 | Jail (141.6) |
| Pump Room | 535 | 15.7 | Surgeon's Office (127.8) |
| Rifle Maker's Shop | 535 | 15.6 | (row empty; Gunsmith at Matchlock) |
| Proof House | 1070 | 32.4 | (row empty) |
| Burgesses' Hall | 580 | 23.2 | Independence Hall (WW 5.5) |
| Faneuil Hall | 3480 | 11.5 | Independence Hall (WW 5.5) |
| Hustings | 580 | 18.5 | Political Club (9.2) |
| Building Society | 580 | 27.8 | Friendly Society Hall (37.6) |

Tuning history: Leviathan and Rundetaarn were ABOVE-1.6 (crime and research cut), Cabildo, Law Library, Pump Room,
Burgesses' Hall ABOVE-P75 (crime / maintenance / tourism cut - crime and tourism weigh heavily in the Renaissance
model), Powder Mill and Rifle Maker's Shop BELOW-MEDIAN (one production and one gold added), War School and Proof
House BELOW-MEDIAN as NW (research / education, crime raised; military effects are worth about zero in the model).

## 4. Gates and life (decisions 4.6 / 4.7)

- No religion / civic / corporation / resource gate. Coastal (`bWater`) only where ships are the point: Gun Wharf and
  Naval Architects' Office.
- No ObsoleteTech anywhere (ordinary stand beside their neighbours; wonders never obsolete). Stands beside: Bottega
  beside Journeymen's Hostel and the artists' guilds; Cabildo beside Courthouse; Flint Glass Works beside Glassblower /
  Murano; Gun Wharf beside Harbor / Drydock; Academy of Experiment beside University; Lens Grinder's Workshop beside
  Observatory and the later Optician's Shop; Pinery beside Orangery and the later Greenhouse; Millwright's Workshop
  beside Patent Office; Brokers' Office beside Stock Market; Naval Architects' Office beside Shipyard; Powder Mill
  beside Ammunitions Workshop; Yakhchal beside Sorbet House; Debating Society beside Coffee Shop; Sappers' School
  beside Landmines and Engineering School; Law Library beside Jail / Courthouse; Pump Room beside Health Spa and
  Surgeon's Office; Rifle Maker's Shop beside Gunsmith; Burgesses' Hall and Hustings beside Political Club; Building
  Society beside Friendly Society Hall. No requirement on a live building, so no replacement chain.
- Powder Mill and Waltham Abbey Powder Mills carry FLAMMABILITY 10 (one-time property) for the fire risk the texts describe.

## 5. Sources (all fetched 2026-12-19, text kept under `_work\src\`)

Every date, place, name and number in the Civilopedia texts was checked against these files; claims not in a source
were cut (e.g. "picked marksmen", "schooling covered", the Lesegesellschaft idea).

- Bottega: https://en.wikipedia.org/wiki/Andrea_del_Verrocchio
- Rundetaarn: https://en.wikipedia.org/wiki/Rundetaarn
- War School: https://en.wikipedia.org/wiki/John_VII_of_Nassau-Siegen
- Leviathan: https://en.wikipedia.org/wiki/Leviathan_(Hobbes_book)
- Cabildo: https://en.wikipedia.org/wiki/Cabildo_(council)
- Flint Glass Works: https://en.wikipedia.org/wiki/Lead_glass , https://en.wikipedia.org/wiki/George_Ravenscroft
- Gun Wharf: https://en.wikipedia.org/wiki/Gunwharf_Quays
- Academy of Experiment: https://en.wikipedia.org/wiki/Accademia_del_Cimento
- Lens Grinder's Workshop: https://en.wikipedia.org/wiki/Lens (+ Optical manufacturing and testing)
- Pinery: https://en.wikipedia.org/wiki/Pineapple_pit
- Millwright's Workshop: https://en.wikipedia.org/wiki/Millwright , https://en.wikipedia.org/wiki/History_of_patent_law
- Brokers' Office: https://en.wikipedia.org/wiki/Jonathan%27s_Coffee-House
- Naval Architects' Office: https://en.wikipedia.org/wiki/Fredrik_Henrik_af_Chapman
- Powder Mill: https://en.wikipedia.org/wiki/Powder_mill
- Royal Gunpowder Mills: https://en.wikipedia.org/wiki/Waltham_Abbey_Royal_Gunpowder_Mills
- Yakhchal: https://en.wikipedia.org/wiki/Yakhch%C4%81l (+ Refrigeration)
- Debating Society: https://en.wikipedia.org/wiki/Debate (section on debating societies)
- Sappers' School: https://en.wikipedia.org/wiki/Sapper
- Bock Casemates: https://en.wikipedia.org/wiki/Bock_(Luxembourg)
- Law Library: https://en.wikipedia.org/wiki/Law_library
- Pump Room: https://en.wikipedia.org/wiki/Grand_Pump_Room
- Rifle Maker's Shop: https://en.wikipedia.org/wiki/Rifling , https://en.wikipedia.org/wiki/Baker_rifle
- Proof House: https://en.wikipedia.org/wiki/Worshipful_Company_of_Gunmakers
- Burgesses' Hall: https://en.wikipedia.org/wiki/House_of_Burgesses
- Faneuil Hall: https://en.wikipedia.org/wiki/Faneuil_Hall
- Hustings: https://en.wikipedia.org/wiki/Husting
- Building Society: https://en.wikipedia.org/wiki/Ketley%27s_Building_Society , https://en.wikipedia.org/wiki/Building_society
- Read but unused: Bottega (disambiguation), Pinery (disambiguation), Royal Gunpowder Mills (disambiguation), Ab Dar,
  Reading room, Subscription library, Ice house (building).

## 6. Art

`_work\art_FR.tsv`: one icon row per building (27), one splash row per wonder (7). Wonder silhouettes differ: round
brick tower (Rundetaarn), castle hall with plans (War School), crowned giant of people (Leviathan), mill houses by a
canal (Royal Gunpowder Mills), cliff with gun ports (Bock), crowned GP mark on a barrel (Proof House), cupola with a
grasshopper vane (Faneuil Hall). Button art defines staged in `Modules\Horizons\Horizons_FR_CIV4ArtDefines_Building.xml`.

## 7. Doubts for the coordinator

- Royal Gunpowder Mills: production began mid-17th century, but the "Royal" status dates from 1787 (after the 1750
  era edge). The text tells both; the coordinator may prefer a different Explosives wonder.
- Bock Casemates is a fortification wonder at Mine Warfare (underground galleries); link to mines is by siege
  tunnelling, not explicit in the source.
- Naval Architects' Office anchor (Chapman, 1768 / 1775) is later than the Renaissance span; it is an ordinary
  building, so the WW date rule does not apply.
- War School value comes mostly from education 30 and research 10 (military effects score near zero).
- Reviewer, decision 11: display name changed to Waltham Abbey Powder Mills (the works' name before the Crown bought
  them in 1787); Type and art id unchanged; the pedia now says they became the Royal Gunpowder Mills only then.
