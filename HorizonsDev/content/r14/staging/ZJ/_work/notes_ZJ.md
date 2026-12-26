# Batch ZJ - round 14 "Cavalcade", Part II infill F2 (r14-infill-a, 2026-12-05)

15 ordinary Earth buildings on thin LIVE pack technologies, columns 65-77 (Renaissance, Industrial). Plan rows: code F2
of `plan\infill_r14.tsv`. Files: `Modules\Horizons\Horizons_ZJ_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_ZJ_CIV4GameText.xml`, `_work\art_ZJ.tsv`, all from `_work\gen_zj.py` (writer
`_work\emit_infill.py`, same as ZI). Checks: `validate_r14.py` ERRORS 0 WARNINGS 0; `cost_r14.py check` 0 lines;
`names_r14.py --batch ZJ` 0 clashes; `_work\verify_infill.py ZJ` 0 FAIL. Helper scripts live in `ZI\_work` (nb.py,
fetch.py, ex.py); source copies in `ZJ\_work\src\`.

## 1. The list (names claimed for ZJ)

| Type | name | tech (col, price) | gates | effects |
|---|---|---|---|---|
| BUILDING_HZ_CONSISTORY_COURT | Consistory Court | REFORMATION (65, 440) | - | crime -10, education 3, +1 culture, -1 happy |
| BUILDING_HZ_ASSAY_OFFICE | Assay Office | SILVER_AMALGAMATION (65, 440) | Silver or Gold Ingots | +3 gold, crime -2 |
| BUILDING_HZ_LEARNED_JOURNAL_PRESS | Learned Journal Press | SCIENTIFIC_SOCIETIES (68, 475) | Paper + Philosophical Society | +3 research +1 culture, GP scientist 1, education 4 |
| BUILDING_HZ_AIR_PUMP_LABORATORY | Air-Pump Laboratory | AIR_PRESSURE (68, 475) | Brass Wares | +3 research, education 3 |
| BUILDING_HZ_MORAL_TREATMENT_RETREAT | Moral Treatment Retreat | PSYCHIATRY (74, 580) | - | +1 health +1 happy -2 gold, crime -3 |
| BUILDING_HZ_WATCH_HOUSE | Watch House | MODERN_POLICING (74, 580) | - | crime -10, -1 gold; obsolete at TECH_DEPUTIZATION -> Sheriff's Office |
| BUILDING_HZ_HUE_AND_CRY_OFFICE | Hue and Cry Office | MODERN_POLICING (74, 580) | Paper | +3 espionage -1 gold, investigation 5, crime -5 |
| BUILDING_HZ_RIVER_POLICE_OFFICE | River Police Office | ENCLOSED_DOCKS (75, 580) | coastal | +2 gold, crime -8 |
| BUILDING_HZ_MASQUING_HOUSE | Masquing House | COURT_SOCIETY (75, 580) | - | +1 happy +3 culture, GP artist 1, tourism 2, flammability 3 once |
| BUILDING_HZ_BOARD_OF_LONGITUDE_OFFICE | Board of Longitude Office | CELESTIAL_MECHANICS (75, 580) | - | +3 research, education 3, DOMAIN_SEA free XP 2 |
| BUILDING_HZ_HORSE_INFIRMARY | Horse Infirmary | VETERINARY_SCHOOLS (76, 580) | Horse | mounted production +15 percent, animals heal 5, +1 research, disease -2 |
| BUILDING_HZ_MIRROR_SILVERING_WORKS | Mirror Silvering Works | PLATE_GLASS (76, 580) | Plate Glass Works | +3 gold +1 culture, water pollution 2 |
| BUILDING_HZ_BURIAL_CLUB | Burial Club | MUTUAL_AID (76, 580) | - | +1 happy +1 gold, disease -2 |
| BUILDING_HZ_LAMPLIGHTERS_DEPOT | Lamplighters' Depot | STREET_LIGHTING (76, 580) | Street Lanterns | +2 gold, crime -6, flammability 3 once; obsolete at TECH_HZ_ARC_LIGHTING -> Arc Light Station |
| BUILDING_HZ_RIVER_CONSERVANCY | River Conservancy | RIVER_REGULATION (77, 580) | river | +1 health, river tiles +1 commerce, preparedness 5 |

## 2. Chains (the plan names two)

- Watch House (plan: "obsoletes into the city police station, author picks"): `ObsoleteTech TECH_DEPUTIZATION` (live
  column 79), `ObsoletesToBuilding BUILDING_SHERIFFS_OFFICE` (a core XR target of `content\balance\replace\targets.tsv`,
  itself obsoleting into the Police Station), `ReplacementBuildings` = the whole live line SHERIFFS_OFFICE
  POLICE_STATION POLICE_PRECINCT. The Police Station itself (TECH_CRIMINOLOGY, needs Firearms + Ammunition) was not
  chosen as the free target: too large a gift for a 580-hammer building. COORDINATOR: per PRIMER 4.1 XR should fold
  the Watch House into the Sheriff's Office (`tools\replace_prep.py`, `replace_apply.py plan`) at stage B.
- Lamplighters' Depot (plan: needs Street Lanterns, obsoletes at Arc Lighting): `PrereqInCityBuildings
  BUILDING_HZ_STREET_LANTERNS` (live, never obsoletes); `ObsoleteTech TECH_HZ_ARC_LIGHTING`, `ObsoletesToBuilding` +
  `ReplacementBuildings BUILDING_HZ_ARC_LIGHT_STATION` (the live pack building of that tech, round 7). This is a PACK
  target, not a core XR target - chosen because no core replacement building fits street lighting; say if XR's rule
  must hold here (then drop ObsoletesToBuilding and keep only the ObsoleteTech).
- No building of ZJ is required by anything. Learned Journal Press needs the live BUILDING_HZ_PHILOSOPHICAL_SOCIETY and
  Mirror Silvering Works the live BUILDING_HZ_PLATE_GLASS_WORKS (both never obsolete).

## 3. Numbers and neighbours (nb.py)

Prices 440 / 475 / 580 = REG at cost_col. Live ordinary neighbours on the same tech: Parish School {0 2 1} edu 15;
Amalgamation Patio {3}+Silver Ingots; Philosophical Society {0 4 1} scientist, GP 1, edu 10; Barometer Maker {1 2} edu
3; Insane Asylum (core) health 1 happy 1 prod 3 gold -5, crime -5 disease -5; Police Radio Room (870, AND Radio)
espionage 3 crime -20 investigation 15; Noble Academy {0 3 2 1} edu 6; Wet Dock {2} sea +15 crime -10; Orrery Workshop
{2 1 1}; Veterinary College health 1 {0 2} animals heal 10; Plate Glass Works prod 3 {3} glassware; Friendly Society
Hall health 1 happy 1 crime -5; Street Lanterns happy 1 gold +5 percent crime -6. River Regulation has none: column 77
(Lighthouse Depot {0 2} trade +10; Mill Village prod 3 happy 1 crime -5). Every ZJ building is at or below these.
The Moral Treatment Retreat is the plan's "sidegrade to the Insane Asylum": smaller (no production, -2 gold instead of
-5), no exclusion tag (one-way PrereqNotInCityBuildings would be lopsided).

## 4. Doubts / changes against the plan

- River Police Office: the plan says "Thames River Police, 1798"; the page says Marine Police 1798, Thames River
  Police 1800 - the text says so.
- Masquing House: the 1637 Whitehall masquing house of the plan could not be confirmed on the fetched pages; the text
  speaks only of masques in the Whitehall banqueting houses (sourced) and never claims the 1637 building.
- Hue and Cry Office: the paper's 1772 title "Hue and Cry" is not on the fetched pages; the text says only that the
  Police Gazette of Great Britain and Ireland goes back to a paper first published in 1772 (disambiguation page) and
  tells the Fieldings' information system (Bow Street page). The name stays (the plan's).
- Board of Longitude Office: "naval movement" is not a building tag; used DomainFreeExperiences DOMAIN_SEA 2.
- Horse Infirmary: "food from horses" (plan) dropped - no food gifts.

## 5. Sources (fetched 2026-12-05; copies in `ZJ\_work\src\`; en.wikipedia.org/wiki/...)

Consistory_(Protestantism) (Calvin, Nov 1541, pastors + a dozen elders visiting households, excommunication 1555, one
adult in fifteen; Reformed consistory). Assay_office (definition, hallmark, Goldsmiths' Statute 1260 Boileau / Louis
IX); Hallmark (master's mark, late-medieval assayers, date mark). Philosophical_Transactions_of_the_Royal_Society
(6 March 1665, Oldenburg, second science journal after Journal des scavans, monthly order, own expense, 136 issues,
1677, full title). Robert_Boyle (Guericke 1657, Hooke, 1659 engine, desktop, candles mice birds bells, New Experiments
1660, two limitations). Moral_treatment (Tuke 1790 death of a fellow Quaker, York Retreat 1796, about 30 patients,
rest talk work, minimal restraint, Pussin 1797 Bicetre, Pinel, Samuel Tuke "moral treatment"). Watchman_(law_
enforcement) (13th-c. night watch, curfew bell, City householders' turn, watch fund 1663, act of 1705). Bow_Street_
Runners (1749 Henry Fielding, six men, John Fielding, information, newspapers); Police_Gazette (GB and Ireland, first
published 1772). Thames_River_Police (Pool of London theft, Harriott 1797, Colquhoun, Bentham, West India funds, Marine
Police 1798, 1800, Wapping, Marine Policing Unit). Masque; Banqueting_House (Masque of Queens 1609 turning seats,
Pocahontas 1617, Jones 1619-1622, Rubens 1630s). Board_of_Longitude (Shovell 1707, Act 1714, 24 commissioners,
1737 Harrison, Mayer's widow, Euler, prize never given, abolished 1828). Royal_Veterinary_College (Lyon 1762, 1791
Granville Penn, Earl Camden, Vial de St Bel, 4 students 1792, first horse 1793, Blaine and Clark, Beaumont hospital
1932, equine referral hospital). Silvering (Ptolemaic mirrors, tain 15th c., tin-mercury 16th c., Liebig 1835 / 1856,
Steinheil and Foucault 1856-57). Burial_society (friendly society, subscriptions, chevra kadisha, still exist);
Collegium_(ancient_Rome) (ZI src: burial societies). Lamplighter (pole, wick, hook, ladder, Winsor Pall Mall 1807,
automatic lights late 19th c., Zagreb and Wroclaw). Johann_Gottfried_Tulla (Linth 1807, director 1817, 200-250 m
channel, 355 -> 275 km, downstream flood risk, floodplain restoration).

Reviewed 2026-12-05 by r14-rev-f: see review_ZJ.md (Masquing House and Burial Club dropped as duplicates; Horse Infirmary made a Veterinary College add-on; River Police and Moral Treatment texts no longer retell live wonders).

