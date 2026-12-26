# Batch IC - the new civic category "Doctrine" (round 11 "Grandeur")

Author `r11-ic`, 2026-11-28. Generator `_work\gen_ic.py` (ONE table), checker `_work\verify_ic.py`, AI table
`_work\compare_ic.py` -> `_work\compare_IC.txt`, fact check `_work\factcheck_IC.md`. Plan: rows `batch` = IC of
`content\r11\civics\CIVICS_PLAN_R11.tsv` and the Doctrine paragraphs of `CIVICS_NOTES_R11.md`; DECISIONS_R11 6 (anarchy 1),
12 (eras).

Files: `Modules\Horizons\Horizons_IC_CIV4CivicOptionInfos.xml` (root `Civ4CivicOptionInfos/CivicOptionInfos/CivicOptionInfo`,
as VP), `Modules\Horizons\Horizons_IC_CIV4CivicInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_IC_CIV4GameText.xml`
(35 keys: option "Doctrine", `TXT_KEY_CIVICOPTION_ABBR_HZ_DOCTRINE` "Doct.", 11 x name / pedia / strategy), `art_IC.tsv`
(11 icons `hz_civic_<key>`), `_work\table_IC.txt`, `_work\techs_used_IC.tsv` (which technology each civic got).

## 1. The list (written first)

Category `CIVICOPTION_HZ_DOCTRINE`, display name "Doctrine". How a society thinks about fighting - a LADDER by technology
column (new grid); every later rung beats the earlier ones.

| # | Type | name | era | technology (fallback) | one-line effect |
|---|---|---|---|---|---|
| 0 | CIVIC_HZ_CUSTOMARY_WAR | Customary War | Prehistoric | none (default) | no effect, no upkeep, anarchy 0 |
| 1 | CIVIC_HZ_HEROIC_WARFARE | Heroic Warfare | Ancient | TECH_BRONZE_WORKING | more great generals, melee built faster |
| 2 | CIVIC_HZ_COMBINED_ARMS | Combined Arms | Classical | TECH_HZ_MILITARY_TREATISES (TECH_SIEGE_WARFARE) | + XP in own borders, melee / archer / mounted faster |
| 3 | CIVIC_HZ_CHIVALRIC_WARFARE | Chivalric Warfare | Medieval | TECH_CHIVALRY | + capture resistance, mounted fastest |
| 4 | CIVIC_HZ_DRILL_AND_VOLLEY | Drill and Volley | Renaissance | TECH_HZ_MILITARY_DRILL (TECH_MILITARY_TRADITION) | gunpowder / mounted / siege faster, less war weariness |
| 5 | CIVIC_HZ_MISSION_COMMAND | Mission Command | Industrial | TECH_HZ_GENERAL_STAFF (TECH_MILITARY_SCIENCE) | + Military Academy built faster |
| 6 | CIVIC_HZ_DEEP_OPERATIONS | Deep Operations | Atomic | TECH_HZ_OPERATIONAL_ART (TECH_MECHANIZED_WARFARE) | tracked / wheeled / gunpowder / siege faster |
| 7 | CIVIC_HZ_NETWORKED_FORCES | Networked Forces | Information | TECH_HZ_NETWORK_CENTRIC_WARFARE (TECH_WAR_SIMULATIONS) | + espionage |
| 8 | CIVIC_HZ_SPACE_CONTROL | Space Control | Nanotech | TECH_HZ_SPACEPOWER_DOCTRINE (TECH_WARMACHINES) | orbital craft, robots, mechs, high-tech infantry faster |
| 9 | CIVIC_HZ_DETERRENCE_BY_DENIAL | Deterrence by Denial | Transhuman | TECH_PLANETARY_DEFENSES | + Planetary Defense Command built faster |
| 10 | CIVIC_HZ_LIGHT_LAG_COMMAND | Light-Lag Command | Stellar | TECH_HZ_INTERSTELLAR_LASER_LINKS (round 8, live) | the top in every line |

All 11 names and "Doctrine" free (`names_r11.py --mine IC --exact`; `--batch IC`: 0 clashes, 2026-11-28).

## 2. Numbers (the generator's table is authoritative; `_work\table_IC.txt`)

Technology at generation time (2026-11-28, plan NOT final - `TECH_PLAN_R11.final` absent; 74 round-11 rows): Military
Treatises (44) and Military Drill (68) from the plan; General Staff, Operational Art, Network-Centric Warfare and Spacepower
Doctrine are not in the plan yet, so their civics stand on the fallbacks Military Science (79), Mechanized Warfare (100), War
Simulations (125), Warmachines (144). Live: Bronze Working 30, Chivalry 55, Planetary Defenses 161, Interstellar Laser Links
172 (new-grid columns). Re-run `gen_ic.py` once the plan holds them: it takes the planned technology, re-orders by column and
STOPS if the column order no longer matches the ladder.

| civic | upkeep | GG | XP in borders | capture res. | war weariness | espionage | unit-combat production | building production | AI w. | flavours |
|---|---|---|---|---|---|---|---|---|---|---|
| Customary War | - | - | - | - | - | - | - | - | - | - |
| Heroic Warfare | LOW | 10 | - | - | - | - | melee 10 | - | 0 | MIL 3 |
| Combined Arms | LOW | 10 | 10 | - | - | - | melee, archer, mounted 10 | - | 0 | MIL 4 |
| Chivalric Warfare | MEDIUM | 15 | 10 | 10 | - | - | melee 10, archer 10, mounted 15 | - | 0 | MIL 4, CUL 1 |
| Drill and Volley | MEDIUM | 20 | 15 | 10 | -5 | - | gun 15, mounted 10, siege 10 | - | 0 | MIL 5 |
| Mission Command | MEDIUM | 20 | 20 | 15 | -10 | - | gun 15, siege 15, mounted 10 | Military Academy 20 | 0 | MIL 6 |
| Deep Operations | HIGH | 25 | 20 | 15 | -10 | - | tracked, wheeled, gun, siege 15 | Military Academy 20 | 0 | MIL 7 |
| Networked Forces | HIGH | 25 | 25 | 20 | -15 | +5 | gun, tracked, helicopter, stealth 15 | Military Academy 20 | 2 | MIL 7, ESP 2 |
| Space Control | HIGH | 30 | 30 | 20 | -15 | +5 | orbital aircraft, robot, hitech, assault mech 15 | Military Academy 20 | 2 | MIL 8, ESP 2 |
| Deterrence by Denial | HIGH | 35 | 35 | 25 | -20 | +5 | orbital aircraft, robot, hitech, HZ space capital 15 | Academy 20, Planetary Defense Command 20 | 2 | MIL 8, GRO 1 |
| Light-Lag Command | HIGH | 35 | 40 | 30 | -25 | +8 | orbital aircraft 20, robot 20, HZ space capital 20, HZ space escort 15 | Academy 20, PDC 20 | 2 | MIL 9, ESP 2 |

Every civic but the default: `iAnarchyLength` 1 (DECISIONS_R11 6.2). No yields, no commerce but espionage, none of
Military's levers (free XP for new units, military production percent, unit upkeep, conscripts).

**Changes against the plan, and why**
1. **`iDomesticGreatGeneralRateModifier` dropped** (plan "dGG 0 -> 20"): it is NOT on the binding whitelist of
   ENGINE_FACTS_R7_CIVIC (a) (round 7's validator warns on it). It is live (16 core civics use 5 or 10; applied in
   `CvPlayer::processCivics`, rated by the AI at half the GG weight, `CvPlayerAI.cpp` 13172), so the coordinator may want it:
   `USE_DGG = True` in `gen_ic.py` restores the plan's split exactly (plan GG 10/10/10/15/15/20/20/20/25/25 + dGG
   0/0/5/5/10/10/10/15/15/20). With the switch off, GG = plan GG + half of dGG, rounded to the 5-step ladder (the AI's own
   exchange rate).
2. **Unit classes alive in the era** (rule "everything named is alive"): plan's MISSILE on the two top rungs -> the round-8
   space sub-combats `UNITCOMBAT_HZ_SPACE_CAPITAL` / `_ESCORT` (the newest MISSILE unit is at column 134, 27-38 columns
   before those civics; the space classes have units at 158-180); Space Control's GUN -> `UNITCOMBAT_HITECH` (GUN's last line
   unit is at 123; high-tech infantry 133-177). Sub-combats count for production (`CvCity.cpp` 3903-3912).
3. **Ladder sums**: Networked Forces + `UNITCOMBAT_STEALTH` (aircraft 121-140) and Space Control + `UNITCOMBAT_ASSAULT_MECH`
   (139-159), so the unit-production sum never falls (60 from Deep Operations on). The Military Academy line is kept on every
   rung from Mission Command (the plan dropped it at Space Control - a fall in one line); the Planetary Defense Command is
   added beside it at the top two.
4. **Upkeep**: Mission Command MEDIUM (plan HIGH) and Light-Lag Command HIGH (plan EXTREME). With the plan's values the AI's
   own rating of each of those rungs falls BELOW the rung before it at 20 cities (-26 and -110 in `compare_ic.py`), i.e. the
   AI would never climb. HIGH is also what the live Stellar military civics carry (Starfaring, Autonomous Swarms).
5. **AI weights** 0 to the Atomic era, 2 from the Information era (plan: 1 at Drill, 2 Industrial-Nanotech, 3 at the top two).
   Reason: the lines that grow on those rungs (capture resistance, experience in borders) are invisible to the AI in peace,
   while HIGH upkeep grows with population; a weight of 1 fails the validator's "use 2 to 10" rule. 2 is the least that keeps
   the ladder climbing at 20 cities (section 3).

**Alive** (verify_ic.py): every unit combat has a unit at or before the end of the civic's era and one within 25 columns
before the civic; Military Academy (TECH_NATIONALISM, new grid 72, before Mission Command at 79) and Planetary Defense Command
(TECH_PLANETARY_DEFENSES 161, Deterrence's own technology) never obsolete. Earliest orbital aircraft at column 148: inside the
Nanotech era (138-151) of Space Control. No round-11 Type of another batch is named (PRIMER 4.0); RW's buildings stay out (see 6).

## 3. AI (memory c2c-ai-civic-value-rules; `_work\compare_IC.txt`, my arithmetic on AI_civicValue, not a game run)

The AI's terms for these lines (CvPlayerAI.cpp, read 2026-11-28): base 6 x C + weight x C (13150); upkeep x -0.8 (13159);
great generals FLAT: GG x m / 10 (+ dGG x m / 20), m = 100 - 1000 / (10 + military units), divided by 3 under a war plan
(13170-13178); unit-combat production 2/3 per point FLAT (13532-13536); building production 2/5 per point FLAT (13546); XP in
borders only under a war plan (14216); war weariness -WW x C / 50 (14225); espionage commerce through the espionage weight
(14301-14322); flavours = leader x civic (14101-14104); capture resistance: no line.

Peace value (vs the rung below) - default 12 / 120 / 600:

| civic | 2 cities | 20 cities | 100 cities |
|---|---|---|---|
| Heroic Warfare | 71 (+59) | 214 (+94) | 669 (+69) |
| Combined Arms | 88 (+17) | 229 (+15) | 677 (+8) |
| Chivalric Warfare | 113 (+25) | 260 (+31) | 654 (-23) |
| Drill and Volley | 135 (+22) | 298 (+38) | 675 (+21) |
| Mission Command | 152 (+17) | 309 (+11) | 663 (-12) |
| Deep Operations | 188 (+36) | 316 (+7) | 462 (-201) |
| Networked Forces | 195 (+7) | 353 (+37) | 633 (+171) |
| Space Control | 218 (+23) | 382 (+29) | 607 (-26) |
| Deterrence by Denial | 243 (+25) | 408 (+26) | 553 (-54) |
| Light-Lag Command | 260 (+17) | 414 (+6) | 522 (-31) |

Reading: 2- and 20-city AIs climb the whole ladder; a 2-city AI takes Heroic Warfare at once (flat GG + flavour + unit
line = 59 against 12) - intended by the planner. A 100-city AI stops around Drill and Volley / Mission Command (HIGH upkeep at
1,800-4,000 citizens outweighs the flat lines); raising the weights to fix that would make the civics 5 x heavier for a
20-city AI. Under a war plan GG counts a third and XP in borders counts, so values fall about a third; the order still holds
at 2 cities, while at 20 cities Deep Operations then rates below Mission Command (202 against 222: the HIGH upkeep step). Assumptions: handicap civic upkeep 100 percent, no AI-only upkeep terms, leader flavours MILITARY 5,
ESPIONAGE 2, CULTURE 2, GROWTH 2. The bench's AI soak decides (DECISIONS_R11 6.5).

## 4. What an old save receives

The player's save (Ancient era, frontier column 24): on load every player gets Customary War from the repair in
`CvPlayer::read` (ENGINE_FACTS_R7_CIVIC 6c) - no effect, no upkeep, so the recalculation popup changes nothing. The first
Doctrine civic opens at Bronze Working (new column 30, not owned by the player or any AI); the AI skips the category while only
the default is allowed. Once a Doctrine civic is adopted it stays in the save's history (rounds come off in reverse order).

## 5. Sources (every historical claim; check results in `_work\factcheck_IC.md`)

- Customary War: Jebel Sahaba (Wikipedia, 2021 re-study: 61 individuals, 41 with lesions, repeated raids, 13,362-13,727 BP);
  counting coup (Wikipedia "Counting coup"); Dead Birds, Harvard-Peabody expedition 1961, Dugum Dani ritual warfare (Wikipedia
  "Dead Birds (1963 film)").
- Heroic Warfare: Iliad aristeiai, Books 5, 16, 19-22 (Wikipedia "Aristeia"); 1 Samuel 17 (Wikipedia "Goliath"); Shang chariots
  from about 1200 BC (Wikipedia "Chariots in ancient China").
- Combined Arms: Philip II from 359 BC, the sarissa phalanx and Companions (standard); Gaugamela 331 BC after Arrian (Wikipedia);
  Aeneas Tacticus, 4th century BC (Wikipedia); the Sunzi (RW's sources).
- Chivalric Warfare: couched lance 11th century (Wikipedia "Lance"); Charny's writings for the Company of the Star 1352, death
  at Poitiers with the Oriflamme 1356 (Wikipedia); John II's ransom of 3 million crowns, Bretigny 1360 (Wikipedia).
- Drill and Volley: William Louis's letter of 8 December 1594 and Aelian (G. Parker, J. Military History 71, 2007 - RW's
  source; Wikipedia "Volley fire" confirms 1594); de Gheyn's 117 engravings (Wikipedia); Breitenfeld 17 September 1631, six
  ranks, volleys (Wikipedia).
- Mission Command: Prussian reform after 1806, war school 1810 (RW's check); Moltke chief 1857-1888 (Wikipedia), the 1871
  remark (Hughes and Bell 1993, RW's check); Auftragstaktik, term from the 1890s (Wikipedia "Mission-type tactics").
- Deep Operations: Svechin, Triandafillov 1929, Field Regulations 1936, purges 1937 / 1938 (RW's check: Glantz, DTIC
  ADA232954; Wikipedia "Deep operation"); Bagration from 22 June 1944 (Wikipedia).
- Networked Forces: Cebrowski and Garstka, USNI Proceedings, January 1998 (Wikipedia; month: RW); Goldwater-Nichols Act 1986
  (Wikipedia); Hammes's reply 1998 (RW).
- Space Control: Dolman, Astropolitik 2002 (RW's sources); US Space Force 20 December 2019, French Space Command 2019
  (Wikipedia); Outer Space Treaty Art. IV (RW's check).
- Deterrence by Denial: Snyder, Deterrence and Defense, Princeton 1961 (Wikipedia "Glenn Snyder"); the punishment / denial
  distinction (Wikipedia "Deterrence theory"; its attribution to Snyder from memory - VERIFY).
- Light-Lag Command: Earth-Mars 3.0-22.3 light-minutes (arithmetic from Wikipedia "Mars" distances); Battle of New Orleans
  8 January 1815, Treaty of Ghent 24 December 1814 (Wikipedia).

## 6. Doubts, and for other batches

- dGG: the coordinator decides plan (USE_DGG True, one validator warning per civic) or whitelist (now).
- Four civics stand on fallbacks until the plan holds General Staff, Operational Art, Network-Centric Warfare and Spacepower
  Doctrine - re-run `gen_ic.py` + `verify_ic.py` then. Eras are fixed per civic: if the architect moves one of those
  technologies into another era, the verifier reports it (the plan's era is the check).
- Snyder's attribution (memory), the 1594 letter's day and Aelian (single source via RW) - reviewer spot-check.
- RW's notes suggest civics "Drilled Line", "Staff System", "Condotta", "Space Guard" and buildings (Drill Ground, Kriegsspiel
  Room, Army Group HQ, Joint Operations Centre, Orbital Command) Doctrine could strengthen. Drill and Volley / Mission Command
  cover the first two; I name no RW Type (PRIMER 4.0: never another round-11 batch's new Types unless fixed in advance). If the
  coordinator fixes them, a `BuildingProductionModifiers` 20 line per rung (Drill Ground on Drill and Volley, Kriegsspiel Room
  on Mission Command, Army Group HQ on Deep Operations, Joint Operations Centre on Networked Forces, Orbital Command on Space
  Control) is a one-line change each in `gen_ic.py` (add the RW Types to verify_ic's live set).
- Condotta (hire armies for gold) belongs to Military's levers (Mercenaries), not Doctrine.
