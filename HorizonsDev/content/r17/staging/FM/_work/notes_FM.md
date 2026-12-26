# Batch FM - round 17 "Mosaic", Medieval (agent r17-a4, 2026-12-19)

28 plan technologies (thin_techs_r17.tsv, batch FM, live columns 48-62), need 38, staged 38: 25 ordinary, 6 National
Wonders, 7 World Wonders (wonders 13 of 38). Every Type claimed with names_r17.py. Numbers, texts and art briefs live in
ONE table in `gen_fm.py` (writer `emit_fm.py`); never hand-edit the XML. Fact check: `facts_fm.py` (claims as regexes
against the fetched pages in `src\`, output `facts_out.txt`); own check `verify_fm.py`; value table `value_FM.tsv`.

## The list
| # | tech (col) | Type BUILDING_ | name | kind | iCost | v/turn (per 1000, pct) | effect | source (_work/src) |
|---|---|---|---|---|---|---|---|---|
| 1 | MEDIEVAL_LIFESTYLE (48) | HZ_MARKET_CROSS | Market Cross | ORD | 290 | 5.07 (17.48, 60) | +2 gold +1 culture, +1 happiness, +10 percent trade route yield | Market_cross; Tolbooth (three marks of a burgh) |
| 2 | MEDIEVAL_LIFESTYLE (48) | HZ_TRES_RICHES_HEURES | Tres Riches Heures | WW | 1740 | 26.67 (15.32, 66) | culture 6 (doubling), gold 2, food 2, +3 happiness, Great Artist 3, tourism 4 | Tr_s_Riches_Heures_du_Duc_de_Berry |
| 3 | FIRE_BRIGADES (49) | HZ_FIRE_LOOKOUT_TOWER | Fire Lookout Tower | ORD | 300 | 7.49 (24.97, 69) | +1 happiness, +1 espionage, flammability -10, crime -1, +5 percent defence; gives way to the Fire Station | Lausanne_Cathedral; Fire_lookout_tower |
| 4 | HZ_KITES (49) | HZ_KITE_FISHERS_HUT | Kite Fishers' Hut | ORD | 300 | 6.45 (21.50, 63) | +2 food +1 production (kites and lines), +2 gold, +1 health; coastal city | Kite_fishing; Kite |
| 5 | VASSALAGE (49) | HZ_MUSTER_FIELD | Muster Field | ORD | 300 | 5.74 (19.13, 61) | +2 experience, +10 percent military production, -10 percent war weariness, +1 production +1 culture, Great General 1 | Marchfield_assembly |
| 6 | EXECUTIONS (50) | HZ_HANGMANS_HOUSE | Hangman's House | ORD | 310 | 6.60 (21.30, 63) | crime -1, +1 health (the healer), +1 gold +1 espionage, +10 espionage defence | Franz_Schmidt_executioner |
| 7 | FUNDAMENTALISM (50) | HZ_TEMPLAR_PRECEPTORY | Templar Preceptory | ORD | 310 | 5.45 (17.58, 60) | +2 food (the barns), +3 gold (the deposits), +2 experience for new units | en_Knights_Templar, en_Cressing_Temple (reviewer, decision 13) |
| 8 | FUNDAMENTALISM (50) | HZ_MONTSEGUR | Montsegur | WW | 1860 | 23.82 (12.80, 60) | culture 10 (doubling), research 3, +50 percent city defence, Great Prophet 2, tourism 4 | en/fr Siege and Chateau de Montsegur, en_Montsegur, en_Catharism (reviewer, decision 13) |
| 9 | HZ_HORSE_COLLAR (50) | HZ_HORSE_MILL | Horse Mill | ORD | 310 | 5.09 (16.42, 56) | +1 food +2 production, +5 percent production (+10 percent more with Horses) | Horse_mill |
| 10 | PAPACY (50) | HZ_STUDIUM_GENERALE | Studium Generale | ORD | 310 | 7.30 (23.54, 67) | +3 research +1 culture -1 gold, 1 Scientist slot, Great Scientist 1, education 3 | Studium_generale |
| 11 | PAPACY (50) | HZ_PALACE_OF_THE_POPES | Palace of the Popes | WW | 1860 | 27.45 (14.76, 66) | gold 5 +10 percent, culture 6 (doubling), +2 happiness, +1 trade route, 1 Priest slot, Great Statesman 2, tourism 3 | Palais_des_Papes |
| 12 | RAT_CATCHING (52) | HZ_STADDLE_GRANARY | Staddle Granary | ORD | 332 | 8.19 (24.68, 69) | +2 food, +1 health, keeps 20 percent of food on growth, disease -1 | Staddle_stones |
| 13 | RAT_CATCHING (52) | HZ_NIGHT_SOIL_YARD | Night Soil Yard | ORD | 332 | 9.27 (27.91, 74) | +1 health, +1 food (manure for the market gardens), disease -2 | Gong_farmer |
| 14 | ARMOR_CRAFTING (54) | HZ_PLATE_ARMOURERS_WORKSHOP | Plate Armourers' Workshop | ORD | 344 | 6.83 (19.84, 62) | +3 production +5 percent (+10 percent more with Iron Wares), +1 gold, +15 percent melee and mounted units, +2 experience for melee units | Plate_armour |
| 15 | ARMOR_CRAFTING (54) | HZ_PRIVY_WARDROBE | Privy Wardrobe | NW | 688 | 57.58 (83.69, 75) | royal arsenal: +12 production, +25 percent military production, +3 experience, gold 8, culture 1, +1 happiness, crime -5, Great General 7, tourism 2 | Royal_Armouries |
| 16 | PLAGUE_MEDICINE (54) | HZ_MAGISTRACY_OF_HEALTH | Magistracy of Health | NW | 688 | 56.05 (81.47, 62) | health board: +1 health in every city (precedent Hospitals of Jayavarman, NW, Medieval); here +3 health, +1 happiness, 2 Doctor slots, disease -15, research 2, Great Doctor 6 | Quarantine; Plague_doctor |
| 17 | ARMORED_CAVALRY (55) | HZ_DESTRIER_STUD | Destrier Stud | ORD | 356 | 5.53 (15.53, 54) | +3 experience and +25 percent production for mounted units, +1 food +1 production (+10 percent with Horses), +2 gold | Destrier |
| 18 | CHARTERS (55) | HZ_PALAZZO_PUBBLICO | Palazzo Pubblico | WW | 2136 | 35.87 (16.79, 70) | gold 4 +15 percent, culture 6 (doubling), +3 happiness, +1 trade route, 1 Lawyer slot, Great Statesman 2, crime -2, tourism 3 | Palazzo_Pubblico |
| 19 | CHIVALRY (56) | HZ_SQUIRES_HALL | Squires' Hall | ORD | 368 | 6.87 (18.68, 60) | +3 experience for mounted and +2 for melee units, +2 culture +1 production, +1 happiness, education 2 | Squire |
| 20 | CHIVALRY (56) | HZ_WINCHESTER_ROUND_TABLE | Winchester Round Table | WW | 2208 | 29.77 (13.48, 64) | culture 8 (doubling), +4 happiness, +2 experience (+4 more for mounted), -20 percent war weariness, Great General 3, tourism 4 | Round_Table (also Winchester_Castle) |
| 21 | COAL_MINING (56) | HZ_BELL_PIT_COLLIERY | Bell Pit Colliery | ORD | 368 | 5.40 (14.68, 51) | +4 production +5 percent (+15 percent more with Coal), +1 gold, -1 health, air pollution 1 | Bell_pit |
| 22 | COAL_MINING (56) | HZ_COAL_STAITHE | Coal Staithe | ORD | 368 | 5.70 (15.49, 54) | +1 trade route, +2 gold, +1 production (+10 percent with Coal); coast or river | History_of_coal_mining; Wharf |
| 23 | HZ_PORCELAIN_MAKING (56) | HZ_POTTERY_STONE_WORKS | Pottery Stone Works | ORD | 368 | 5.69 (15.46, 54) | +2 production +5 percent (+10 percent more with Fine Clay), +2 gold | Petuntse; Jingdezhen_porcelain |
| 24 | PARLIAMENTS (56) | HZ_SHIRE_HALL | Shire Hall | ORD | 368 | 8.83 (23.99, 69) | +2 gold +1 culture, +1 happiness, 1 Lawyer slot, crime -1 | Shire_court; Knight_of_the_shire |
| 25 | PARLIAMENTS (56) | HZ_RIDDERZAAL | Ridderzaal | WW | 2208 | 27.18 (12.31, 57) | culture 6 (doubling), gold 5, +2 happiness, +25 percent great people here, Great Statesman 3, tourism 3 | Ridderzaal |
| 26 | WARRANTS_AND_DECREES (56) | HZ_TOLBOOTH | Tolbooth | ORD | 368 | 9.23 (25.09, 69) | +2 gold +1 espionage, +10 percent trade route yield (tolls), crime -2, +10 espionage defence | Tolbooth |
| 27 | ALGEBRA (57) | HZ_INHERITANCE_RECKONERS_OFFICE | Inheritance Reckoner's Office | ORD | 380 | 5.60 (14.75, 52) | +2 gold +5 percent, +2 research, 1 Lawyer slot, education 1 | Islamic_inheritance_jurisprudence; Al_Jabr |
| 28 | ALGEBRA (57) | HZ_IMPERIAL_SCHOOL_OF_MATHEMATICS | Imperial School of Mathematics | NW | 760 | 60.20 (79.21, 62) | state school of mathematics: research 20 +30 percent, gold 6, culture 3, +1 happiness, 2 Scientist slots, Great Scientist 12, education 8 | Guozijian; Ten_Computational_Canons |
| 29 | CLOCKPUNK (57) | HZ_GEAR_CUTTERS_SHOP | Gear Cutter's Shop | ORD | 380 | 6.29 (16.55, 56) | +3 production +5 percent, +2 research | Richard_of_Wallingford |
| 30 | CLOCKPUNK (57) | HZ_PRAGUE_ASTRONOMICAL_CLOCK | Prague Astronomical Clock | WW | 2280 | 34.42 (15.10, 66) | research 5 +10 percent, culture 6 (doubling), gold 2, production 2, +2 happiness, Great Scientist 3, tourism 5, education 4 | Prague_astronomical_clock |
| 31 | HZ_MINERAL_ACIDS (57) | HZ_COPPERAS_WORKS | Copperas Works | ORD | 380 | 6.25 (16.44, 56) | +2 production +5 percent, +2 gold +2 research, water pollution 1 | Iron_II_sulfate |
| 32 | TOURNAMENTS (57) | HZ_TILTYARD | Tiltyard | ORD | 380 | 9.77 (25.70, 71) | +1 happiness, +3 experience for mounted units, +10 percent military production, Great General 1, tourism 1 | Tiltyard |
| 33 | HZ_BARBERING (60) | HZ_BARBER_SURGEONS_HALL | Barber-Surgeons' Hall | NW | 760 | 58.79 (77.35, 62) | livery company: +4 health, +1 happiness, 2 Doctor slots, gold 8 research 4, disease -10, education 3, Great Doctor 9 | Worshipful_Company_of_Barbers |
| 34 | HZ_DIVING_BELL (60) | HZ_BELL_DIVERS_BARGE | Bell Divers' Barge | ORD | 380 | 6.06 (15.95, 55) | +2 production +3 gold, +15 percent trade route yield (clear harbour), +10 percent naval production, +2 experience for ships; coastal city | Diving_bell |
| 35 | HZ_PIKE_SQUARES (60) | HZ_POLEARM_SMITHY | Polearm Smithy | ORD | 380 | 6.40 (16.83, 57) | +3 production +5 percent (+10 percent more with Iron Wares), +1 gold, +25 percent production of melee units | Halberd |
| 36 | HZ_PUBLIC_POST (60) | HZ_IMPERIAL_POST | Imperial Post | NW | 760 | 59.47 (78.24, 62) | postal network (reviewer r17-rev2, decision 8): +5 trade routes, +50 percent trade route yield, +50 percent foreign trade route yield, gold 18 +20 percent, research 3, espionage 10, +1 happiness, +20 espionage defence, Great Merchant 11 | Thurn_und_Taxis_family |
| 37 | HZ_DENTISTRY (61) | HZ_TOOTHBRUSH_MAKER | Toothbrush Maker | ORD | 380 | 5.55 (14.61, 50) | +2 production, +2 gold, +1 health | Toothbrush |
| 38 | HZ_NOTARIAL_REGISTERS (62) | HZ_NOTARIAL_ARCHIVE | Notarial Archive | NW | 760 | 59.05 (77.69, 62) | record office of the realm: gold 10 +20 percent, research 2, culture 2, +15 percent trade route yield, +1 happiness, 2 Lawyer slots, crime -10, Great Statesman 9 | Civil_law_notary |

## Theme and rules (decisions 4.1-4.9)

- Military technologies get what stands behind their units (4.2): Vassalage - Muster Field (the Frankish Marchfield);
  Armor Crafting - Plate Armourers' Workshop and the Privy Wardrobe (heavy foot units); Armored Cavalry - Destrier Stud
  (knights); Chivalry - Squires' Hall and the Winchester Round Table; Pike Squares - Polearm Smithy; Tournaments -
  Tiltyard. Unit-combat effects use UNITCOMBAT_MELEE / UNITCOMBAT_MOUNTED only.
- Belief-flavoured technologies get GENERAL items with no religion gate: Fundamentalism - Templar Preceptory and Montsegur
  (reviewer, decision 13: sites of movements that no longer exist, told as museum labels; they replace the Charterhouse
  and the Koutoubia Mosque, a living faith's houses); Papacy - Studium Generale (papal bulls for universities) and the Palace of the Popes.
- Need-2 rows: Medieval Lifestyle, Fundamentalism, Papacy, Chivalry, Parliaments, Clockpunk get one ordinary building and
  one World Wonder. Armor Crafting and Algebra get one ordinary and one National Wonder (no fitting dated monument
  that is not taken: Tower of London, Book of al-Jabr exist). Rat Catching and Coal Mining get two ordinary buildings
  (no true monument anchor).
- World Wonders, real dates in the Medieval era: Tres Riches Heures c. 1412-1416; Montsegur 1204-1244; Palais des
  Papes 1334-1364; Palazzo Pubblico from 1297 (tower 1325-1344); Winchester Round Table 1250-1280 (dendro); Ridderzaal
  13th century; Prague Orloj 1410.
- No religion, corporation, civic or resource gate. Coastal gates only: Kite Fishers' Hut and Bell Divers' Barge
  (bWater + iMinAreaSize 10), Coal Staithe (bWater + bRiver). Bonus modifiers instead of gates: HORSE (TechCityTrade
  Equine Domestication, col 16), IRON_WARES (Iron Working), COAL (Coal Mining, col 56 = the item's own column),
  FINE_CLAY (Natural Pigments).
- Life: only the Fire Lookout Tower goes obsolete, at FIRE_SUPPRESSION (col 114) into BUILDING_FIRE_STATION, exactly
  like the live Fire Brigade of the same technology.
- No GlobalBuildingExtraCommerces (R17-EVERY). The National Wonders reach the core NW band with strong LOCAL effects
  (pattern of the live pack NWs Hanlin Academy, Nizamiyya, Gelati Academy, Black Chamber: big local commerce, Great
  People rate 7-12).
- Strong empire-wide effect: only the Magistracy of Health's iGlobalHealth 1. Live precedent of the same era and kind:
  BUILDING_HZ_HOSPITALS_OF_JAYAVARMAN (National Wonder, Medieval, iGlobalHealth 1, disease -15); also the Medieval WWs
  Mansuri Bimaristan and Lazzaretto Vecchio.
- Production (4.5): 14 of 25 ordinary buildings carry hammers; every workplace has them (workshops, mills, mines,
  smithies, stud, muster field, kite hut, barge). Without production: service and office buildings (Market Cross,
  Fire Lookout Tower, Hangman's House, Templar Preceptory, Studium Generale, Staddle Granary, Night Soil Yard, Shire Hall,
  Tolbooth, Inheritance Reckoner's Office, Tiltyard).

## Live neighbours checked (showb.py), no copy

Fire Brigade (flammability, obsolete into Fire Station), Kite Maker's Workshop, Fishermen's Lookout (FL, staged: food 3
gold 1 health 1 - the Kite Fishers' Hut has gold 2 and production so it is not dominated), Gallows, Executioner,
Farrier, Pike Yard, Armourer, Guild (Hostlers), Masterpiece Hall, Royal Tournament, Dragon Kiln, Porcelain Tower (core
WW - so no WW at Porcelain Making), Guardhouse, Aqua Fortis Works, Barber's Bathhouse, Tooth-Drawer's Booth, Dentist,
Salvage Wharf, Letter Office, Post House, Courier House, Notary's Office, Tabellion's Stall, Doctor's Office, Lazar
House, Plague Hospital, Great Barn (iFoodKept 30 - so the Staddle Granary keeps 20 and is a rodent-proof store, not a
tithe barn), Stoa (Charterhouse first dominated by it: culture raised to 3), Book of al-Jabr (SA), Su Song's Workshop,
Lazzaretto Vecchio (the Magistracy text leaves out the 1403 lazaret, which is that wonder's story).

Names given up after a search clash or thin sourcing: Great Zimbabwe, Consistory Court, Malbork Castle, Westminster
Hall, Reckoning School, Lazzaretto Vecchio, Drill Ground, Elephant Clock, Common Bakehouse, Krak des Chevaliers, Tower
of London (exist); Canon Law Court, Rakers' Yard, Plattner's Forge, Porcelain Stone Mill, Harbour Masons' Yard
(released; unsourced word or claim).

## Sources

All texts from English Wikipedia pages fetched 2026-12-19 with `fetch.py`, kept under `_work\src\<page>.txt` (the
right-hand column of the list). Every sentence of every pedia was checked against those pages (`facts_fm.py` and
`ex.py` excerpts). Corrections made in the check: Night Soil Yard (Richard the Raker fell through a rotted cesspit
covering), Hangman's House (Nuremberg commuted drowning to the sword, partly at Schmidt's urging), Koutoubia (an
Almoravid palace was pulled down for the mosque; the eastern side faced the book shops), Staddle Granary (detachable
steps), Destrier (not common), Imperial School (Song woodblock editions 1084 and 1213), Notarial Archive, Studium
Generale (civil and church authorities), Fire Lookout Tower (no bell-as-clock claim), Plate armour (coat of plates late
13th - early 14th c.).

## Doubts (UNVERIFIED or judgement calls)

- Prague clock: the page says both that the Manes calendar dial burned in 1945 and that the Manes original is in the
  Prague City Museum; the text follows the first sentence ("burned ... the calendar dial painted by Josef Manes").
- Kite Fishers' Hut: kite fishing is sourced for Tobi Island and pre-modern Singapore, not dated to the Middle Ages;
  the item follows the plan technology (HZ_KITES), not a medieval date.
- Muster Field Great General points, Tiltyard tourism 1 and the NW Great People rates are game judgement, not history.
- Imperial Post gold 26 is large; it is what the core NW band (75-86 per 1000 at 760) asks for without GBE.