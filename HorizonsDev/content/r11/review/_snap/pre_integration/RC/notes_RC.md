# Batch RC - "the Crown" (round 11 "Grandeur"): courts, dynasties, nations and their symbols

Author `r11-rc`, 2026-11-28. Generator `_work\gen_rc.py` (ONE table), checker `_work\verify_rc.py`.

**Reviewed 2026-11-28 by r11-rev-t1 on the FINAL plan - read `_work\review_RC.md` first; where this file disagrees
with it, the review holds** (capstone trimmed to the capstone rule; Digital Statehood is Transhuman; three
quotations now as a source prints them; both guard units keep their windows: Yeomen 9 columns, Musketeers 23).

## 1. The list (written first)

Technologies (`must` rows of TECH_DRAFT_R11.tsv, batch RC; T = 7):

| tech | era | content |
|---|---|---|
| TECH_HZ_COURT_CEREMONIAL Court Ceremonial | Classical | Office of Ceremonies; WW Magnaura (the throne hall of Constantinople) |
| TECH_HZ_CORONATION_RITES Coronation Rites | Medieval | Chapel Royal; WW Reims Cathedral; unit Yeomen of the Guard |
| TECH_HZ_ORDERS_OF_KNIGHTHOOD Orders of Knighthood | Medieval | Heralds' College; WW St George's Chapel (Windsor, the Garter chapel) |
| TECH_HZ_COURT_SOCIETY Court Society | Renaissance | Noble Academy; capstone NW Crown Jewels (BUILDING_HZ_CAPSTONE_CROWN); unit Musketeers of the Guard |
| TECH_HZ_NATIONAL_SYMBOLS National Symbols | Industrial | Hall of Flags; WW Altar of the Fatherland (Rome) |
| TECH_HZ_SELF_DETERMINATION Self-Determination | Atomic | Independence Square (PF's WW Tallinn Song Festival Grounds also sits here - not ours) |
| TECH_HZ_DIGITAL_STATEHOOD Digital Statehood | Nanotech | space: State Data Exchange, Digital Citizenship Office |

Counts: 8 ordinary buildings (6 Earth + 2 orbital), 4 World Wonders, 1 capstone National Wonder, 2 units.

Effects (one line each; the generator's summary table is authoritative):
- Office of Ceremonies: culture, happiness, a little gold.
- Magnaura: culture (doubles), gold, happiness, Great Statesman points, tourism; needs the Office of Ceremonies.
- Chapel Royal: culture, happiness, Great Artist points (the court's singers).
- Reims Cathedral: culture (doubles), happiness, Great Prophet points, tourism; needs a Chapel Royal.
- Heralds' College: culture, gold, espionage, Great General rate.
- St George's Chapel: culture, happiness, experience, Great General rate and points; needs a Heralds' College.
- Noble Academy: research, culture, a little espionage, education (no riding effect: the Saddle's Riding Academies follow Court Society in the plan).
- Crown Jewels (capstone): strengthens every Office of Ceremonies and Heralds' College; culture, gold, happiness, Tradition of the Crown.
- Hall of Flags: culture, happiness, less war weariness.
- Altar of the Fatherland: culture (doubles), happiness, less war weariness, experience, tourism; needs a Hall of Flags.
- Independence Square: culture, happiness, less war weariness.
- State Data Exchange (orbital): research, gold, espionage, espionage defence.
- Digital Citizenship Office (orbital): gold, culture, a Merchant slot; needs a State Data Exchange.

Units: Yeomen of the Guard (clone UNIT_EARLY_IMP_GUARD -> UNIT_REN_IMP_GUARD), Musketeers of the Guard (clone
UNIT_REN_IMP_GUARD -> UNIT_MODERN_IMP_GUARD); both household guards of real courts, one per player, need the Palace
as their clones do.

Names: every display name above passed `tools\names_r11.py --mine RC` (free; `--batch RC`: 0 clashes). Rejected
because taken: "Audience Hall" (CD), "Hall of Audience" (same thing as CD's), "Aachen Cathedral" (core), "Orangery"
(CG), "Pantheon" (special building), "Independence Hall" (core), "Data Embassy" (round-8 Estonian Data Embassy and
the core Digital Embassy - too close). Avoided on purpose: Versailles, Throne Room, Apadana, Forbidden Palace,
Westminster Hall / Abbey, Court Chaplain's Office, Court Theatre, El Escorial, Topkapi, Kremlin, Potala (all live);
Pluvinel's riding academy (RH's Riding Academies text), Peterhof (left for a wonder batch - Court Society carries the capstone); royal manufactories (decision 4: the
Jewel); PB's Jatiya Sangsad Bhaban and PG / RY's Brasilia items (new-nation buildings already staged).

## Plan status

2026-11-28 (hand-back): `TECH_PLAN_R11.tsv` holds round-11 rows for 3 of the 7 RC technologies (Court Ceremonial
x45 cost_col 40, Coronation Rites x57 cc49, Orders of Knighthood x58 cc49, Court Society x75 cc60 - its arrow now from Zoological Gardens, leading to Lawn Sports, Riding Academies, Royal Manufactories, Plate Glass); `weave\plan_by_thread_r11.tsv` does not
exist yet. National Symbols, Self-Determination and Digital Statehood are PROVISIONAL (gen_rc.py
prints `PROVISIONAL:` and uses the middle cost_col of the draft era: Renaissance 55, Industrial 66, Atomic 78,
Nanotech 104; Court Society, provisional at writing, is now priced from the plan). No spare RC row is placed. Re-run `python _work\gen_rc.py` and `python _work\verify_rc.py` when the
plan is complete: prices, "leads to" sentences and the unit windows follow. A dropped technology: move its
buildings to the thread neighbour (`tech=`) and delete its `TECHS[...]` entry (gen_rc stops with "techs not
matching" otherwise).

## 2. Decisions and numbers

- **No obsolescence** on any RC building: courts, chapels, heralds, flags and squares stay institutions (no XR fold).
- **Gates**: each World Wonder needs pop and the batch's ordinary building of its technology in the city (Magnaura -
  Office of Ceremonies, Reims - Chapel Royal, St George's - Heralds' College, Altar - Hall of Flags). Ordinary
  buildings have no gate (they are court and civic institutions, usable in every city).
- **Tags** all live-used in buildings (RW's set): CommerceChanges, YieldChanges, iHappiness, iExperience,
  iGlobalExperience, iGreatGeneralRateModifier, iGreatPeopleRateModifier (67 live), iWarWearinessModifier (110 live),
  UnitCombatFreeExperiences, SpecialistCounts, CommerceChangeDoubleTimes, GlobalBuildingExtraCommerces,
  PrereqAmountBuildings, PropertyManipulators (EDUCATION, TOURISM), GreatPeopleUnitType (UNIT_GREAT_STATESMAN is
  live on 41 buildings). FLAVOR_HAPPINESS does not exist (validator): FLAVOR_GROWTH used instead.
- Avoided on purpose: `iAnarchyModifier` on an ordinary building (a player-wide sum over every city).
- **World Wonders** (verify_rc.py, `tools\wonder_rebalance.py` model, per 1,000 hammers vs core era median):
  Magnaura 9.2 (Classical 8.0), Reims 7.9 (Medieval 6.7), St George's 7.0 (6.7), Altar of the Fatherland 7.4
  (Industrial 5.6) - at the current (partly provisional) costs.
- **Capstone** Crown Jewels (`BUILDING_HZ_CAPSTONE_CROWN`) on Court Society (4th of 7): needs 2 Offices of
  Ceremonies + 2 Chapels Royal (neither obsoletes; counts scale with map size as in round 8), strengthens both
  (`GlobalBuildingExtraCommerces` <= 2 per copy); value 34.9 vs target 7.1 (Court Society cc60). `FreePromoTypes
  PROMOTION_HZ_TRADITION_CROWN` immediately before `MapCategoryTypes`; batch NA has staged it (validator knows it).
- **Technology effects**: none on all 7 (no military unit of a line with iPower; the guards are household units).
  Flavours 2-3 per tech, FLAVOR_MILITARY <= 3.

### Space buildings (ROUND9_GUIDE 5 by hand; validate_r11 does not check round-9 space caps)

Both on Digital Statehood (Nanotech, the thread's last technology); map categories exactly CISLUNAR + SOLAR_SYSTEM;
ratings 1/1/1/1, `iHurryCostModifier` 10000, `iConquestProb` 66, cost = rule_REG at the cost_col.

| building | cap (Nanotech ordinary) | used |
|---|---|---|
| State Data Exchange | flat commerce <= 40 / production <= 10 / happy+health <= 4 / slots <= 2 / one percent modifier <= 3 / no food / no per-citizen | commerce 20 (6 gold, 8 research, 6 espionage), production 2, h+h 0, slots 0, no percent, no food |
| Digital Citizenship Office | same | commerce 16 (10 gold, 6 culture), production 0, happy 1, 2 Merchant slots, no percent, no food |

## 3. Units (PRIMER 4.4; DECISIONS_R11 7.2-7.5)

| unit | clone | tech (+ AND) | edits | upgrades to | from |
|---|---|---|---|---|---|
| Yeomen of the Guard | UNIT_EARLY_IMP_GUARD (x47, 387, str 18, law enforcement, CITY_DEFENSE, 1 per player, Palace, iron wares) | Coronation Rites (x57) | iCost 460, iCombat 22, ObsoleteTech Flintlock (target's tech, pack convention) | UNIT_REN_IMP_GUARD (x61) - the clone's own live edge | none |
| Musketeers of the Guard | UNIT_REN_IMP_GUARD (x61, 568, str 30, 1 per player, Palace, sulphur) | Court Society + Flintlock | iCost 640, iCombat 34, TechTypes Flintlock (so it never precedes the musket guard), ObsoleteTech Automatic Weapons | UNIT_MODERN_IMP_GUARD (x87) - the clone's own live edge | none |

`_work\diff_RC.txt` lists every changed tag. Art: the clones' own defines (ART_DEF_UNIT_EARLY_IMP_GUARD,
ART_DEF_UNIT_REN_IMP_GUARD) with a new Type and Button. Neither unit is in `units\UNITS_PLAN_R11.tsv` (UM holds
Varangian Guard and Old Guard; UC holds Palace Guard x77 on the same imperial-guard line - Musketeers do not name it,
since another round-11 batch's Type may not be referenced; a reviewer may point Musketeers' upgrade at
UNIT_HZ_PALACE_GUARD once UC is fixed). **Upgrade hiding** (CvCity.cpp 2301): no merge edge is written, so no live
unit gains a target; Yeomen are hidden from x61 (window 57-60 at the plan's Coronation Rites x57), Musketeers from
x87. Gates of the targets (DECISIONS 7.4): the targets need sulphur / ammunition, the sources iron wares / sulphur -
the same as the clones' live edges, so nothing new. Role scan: each unit's edge equals its clone's live edge (already
in the units planner's `units\role_scan_r11.txt`).

## 4. Sources (every historical claim; second sources and corrections in `_work\factcheck_RC.md`)

Technologies:
- TECH_HZ_COURT_CEREMONIAL: Apadana of Persepolis, reliefs of the delegations, begun under Darius I c. 515 BC (Britannica "Persepolis"); Shusun Tong and Gaozu's court ritual of 200 BC (Shiji ch. 99, Watson trans. 1961, "Records of the Grand Historian: Han Dynasty I"); De Ceremoniis compiled under Constantine VII (Britannica "Constantine VII"; Moffatt and Tall trans. 2012). Quote: Bagehot, The English Constitution (1867), the monarchy chapters.
- TECH_HZ_CORONATION_RITES: Pepin 751 / 754 (Britannica "Pippin III"); Charlemagne 25 December 800 (Britannica "Charlemagne"); royal touch (M. Bloch, Les rois thaumaturges, 1924); Coronation Chair 1300-01 (Westminster Abbey, "The Coronation Chair"); coronation oath 1308 (Statutes of the Realm; Britannica "Edward II"). Quote: Richard II III.2.54-55 (Folger edition).
- TECH_HZ_ORDERS_OF_KNIGHTHOOD: Garter c. 1348 (royal.uk "The Order of the Garter"); Golden Fleece 1430 Bruges (Britannica); Order of Saint Michael 1469 (Britannica); Pour le Merite 1740 (Britannica); Legion of Honour 19 May 1802 (legiondhonneur.fr). Quote: the Garter motto.
- TECH_HZ_COURT_SOCIETY: Versailles, court moved 6 May 1682 (chateauversailles.fr); Norbert Elias, Die hoefische Gesellschaft (1969); St Petersburg 1703; Karlsruhe 1715 (Britannica "Karlsruhe"); Louvre opened 10 August 1793 (louvre.fr). Quote: La Bruyere, Les Caracteres, De la cour 2 (1688), own translation.
- TECH_HZ_NATIONAL_SYMBOLS: God Save the King at Drury Lane, September 1745 (Britannica "God Save the King"); tricolour 15 February 1794 and Marseillaise national song 14 July 1795 (elysee.fr "Les symboles de la Republique"); Key, September 1814 (Britannica); 14 July law of 1880 (elysee.fr); Renan, Qu'est-ce qu'une nation?, Sorbonne 11 March 1882; London 1908 parade of nations (olympics.com "London 1908"). Quote: Constitution of 4 October 1958, Art. 2 (conseil-constitutionnel.fr), own translation.
- TECH_HZ_SELF_DETERMINATION: Wilson, address of 11 February 1918 ("governed only by their own consent"); UN Charter 26 June 1945, Art. 1(2); GA Resolution 1514 (XV) of 14 December 1960; seventeen African states in 1960 (un.org "Year of Africa"); ICCPR / ICESCR Art. 1; Palau 1 October 1994 and the Trusteeship Council's suspension (un.org "Trusteeship Council"). Quote: ICCPR Art. 1(1).
- TECH_HZ_DIGITAL_STATEHOOD: X-Road 2001, e-Residency 1 December 2014, data embassy agreement with Luxembourg 2017 (e-estonia.com); Tuvalu's digital-nation plan at COP27, November 2022; Constitution of Tuvalu 2023 s. 2(1) (constituteproject.org "Tuvalu 2023"; constitutionnet.org news, 2023). Quote: s. 2(1), constituteproject.org text (checked 2026-11-28).

Buildings and wonders:
- BUILDING_HZ_OFFICE_OF_CEREMONIES: Han Minister of Ceremonies (taichang) among the Nine Ministers (Bielenstein, The Bureaucracy of Han Times, 1980); Ministry of Rites among the Six Ministries (Britannica "Six Ministries"); Byzantine precedence lists (Kletorologion of Philotheos, 899; Oxford Dictionary of Byzantium).
- BUILDING_HZ_MAGNAURA: Liudprand, Antapodosis VI.5 (embassy of 949 for Berengar), the throne, lions, birds and rising seat (Wright trans. 1930; Leiden Medievalists Blog "Robots at a medieval court"; Wikipedia "Magnaura"); Magnaura school and Leo the Mathematician (Wikipedia "Leo the Mathematician"; Oxford Dictionary of Byzantium).
- BUILDING_HZ_CHAPEL_ROYAL: Tallis and Byrd gentlemen, Purcell organist (Britannica biographies; royal.uk "Chapel Royal"); Handel's four coronation anthems 1727, Zadok the Priest at every coronation since (Britannica "Zadok the Priest").
- BUILDING_HZ_REIMS_CATHEDRAL: Clovis baptism and the Holy Ampulla legend (Britannica "Reims Cathedral"); fire 1210, begun 6 May 1211 (Herodote; Wikipedia); 17 July 1429 with Joan of Arc; Charles X 1825; shelling September 1914; de Gaulle and Adenauer, 8 July 1962 (Britannica, History Hit, Wikipedia "Reims Cathedral").
- BUILDING_HZ_HERALDS_COLLEGE: College of Arms charter of Richard III, 1484; Garter King of Arms 1415 (college-of-arms.gov.uk "History"; Britannica "herald").
- BUILDING_HZ_ST_GEORGES_CHAPEL: begun 1475 by Edward IV, completed 1528 under Henry VIII, master mason Henry Janyns (royal.uk "St George's Chapel"; RIBApix; Historic England); stalls, banners, plates, Garter Day (royal.uk; Britannica); royal peculiar.
- BUILDING_HZ_NOBLE_ACADEMY: Castiglione, Il Cortegiano (1528); Ritterakademien and their curriculum (Conrads, Ritterakademien der fruehen Neuzeit, 1982).
- BUILDING_HZ_CAPSTONE_CROWN: regalia destroyed 1649, anointing spoon survived, new regalia 1661, Blood's attempt 1671 (hrp.org.uk "The Crown Jewels"; rct.uk); Holy Crown of Hungary, Iron Crown, Rosenborg (Britannica).
- BUILDING_HZ_HALL_OF_FLAGS: laying up of colours; Marianne busts in French town halls (elysee.fr "Marianne"); general description.
- BUILDING_HZ_ALTAR_OF_THE_FATHERLAND: two competitions, Sacconi, work from 1885, inaugurated 1911, completed 1935, Botticino marble; Unknown Soldier buried 4 November 1921 (vive.cultura.gov.it "History of the Vittoriano", "The burial ceremony of the Unknown Soldier"; Wikipedia "Victor Emmanuel II Monument").
- BUILDING_HZ_INDEPENDENCE_SQUARE: Black Star Square, Accra, 1961 (Wikipedia "Black Star Square"); Merdeka Square and the National Monument, Jakarta; Maidan Nezalezhnosti, renamed 1991 (Britannica "Kyiv").
- BUILDING_HZ_STATE_DATA_EXCHANGE, BUILDING_HZ_DIGITAL_CITIZENSHIP_OFFICE: extrapolations; the only historical claims (X-Road 2001, e-residency 2014) as Digital Statehood above.

Units:
- UNIT_HZ_YEOMEN_OF_THE_GUARD: formed 1485 by Henry VII after Bosworth; fifty escorted him to his coronation; oldest surviving British military corps; search of the cellars (royal.uk "Yeomen of the Guard"; Britannica; Wikipedia "Yeomen of the Guard").
- UNIT_HZ_MUSKETEERS_OF_THE_GUARD: formed 1622 by Louis XIII; d'Artagnan captain-lieutenant, killed at Maastricht 1673; second company, grey and black musketeers; disbanded 1 January 1776 by Louis XVI for economy (Wikipedia "Musketeers of the Guard", "Maison militaire du roi de France"; musee-armee.fr "The real musketeers").

Great people (gp_names_RC.tsv): dates from Britannica / Wikipedia biographies; none of the eleven is in
`names_existing_r11.tsv` or another staged round-11 gp file (searched 2026-11-28; Colbert, Bagehot and Nkrumah exist
already and are NOT used).

## 5. Re-homes (rehome_RC.tsv: none)

BUILDING_VERSAILLES (core WW, Divine Right x59) IS the subject of Court Society, but a palace-type wonder is on the
PRIMER 3 FORBIDDEN list (palace / capital), so it is not proposed. BUILDING_WESTMINSTER_ABBEY (Nationalism) is a
religious building (FORBIDDEN). CIVIC_HZ_CONSTITUTIONAL_MONARCHY: civics never re-home.

## 6. Doubts

- Three of seven technologies are PROVISIONAL (see Plan status). Yeomen of the Guard live only x57-x60 (Coronation
  Rites x57 -> Renaissance guard at Flintlock x61); if the plan moves Coronation Rites to 61 or later they would be
  hidden at once (verify_rc.py errors) - then move them to Orders of Knighthood or drop them.
- Web search ran out mid-batch (session limit): facts checked on the web are marked in factcheck_RC.md; the rest
  are standard reference facts from memory, each listed there as "memory" for a reviewer's second source.
- Tech quotes in my own translation: La Bruyere, French constitution Art. 2. The Gaozu remark is given as "is said
  to have remarked" (Shiji, paraphrased).
- Reims: "more than two thousand statues" (sources give about 2,300); "from the eleventh century almost all crowned
  at Reims" (Wikipedia: all but seven).

## 7. For other batches

- Civics (ID / IC): Court Etiquette, Absolutism, Primogeniture, Self-Rule, e-Residency, Civic Nationalism (scout);
  Constitutional Monarchy is live (pack).
- Projects (JB): National Anthem, Jubilee, Trusteeship Ended (1994), Permanent Statehood (Tuvalu 2023).
- Stories (EA-EC): Succession Crisis chain (spare Laws of Succession); the Royal Touch; Blood's theft of the Crown
  Jewels (1671); Joan of Arc at Reims (1429); flag-raising at the United Nations.
- Promotions (NA / NB): Knight of the Order (the Garter), Royal Touch.
- Wonders (PF / PA): Peterhof (1714-25), the Coronation Chair, the Golden Bull (spare Laws of Succession), Royal
  Palace of Oslo (spare Symbolic Monarchy), Capitol Complex of Chandigarh (spare Planned Capitals, if not PB's).
- Units: UC's Palace Guard could be the upgrade target of the Musketeers of the Guard once UC is fixed.
