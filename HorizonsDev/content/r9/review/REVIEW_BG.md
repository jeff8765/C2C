# Review of batch BG "Charters" (round 9) - r9-rev-e, 2026-11-15

**Verdict: ACCEPTED WITH CHANGES.** The gate mechanics are right and match the engine; the eight lines are sound in
shape. But eleven of the 40 subjects repeated a live building on the same technology or a staged round-9 building of
the batch whose theme it is. Each got a new subject (class, cost and effects kept). One line step sat on the last
technology, where its research is worthless; it was moved. The Granary and Bastion lines were raised within guide 5,
and the culture trim of decision 13 was applied.

After the changes: `validate_r9.py staging\BG` -> `ERRORS: 0  WARNINGS: 2` (the two the author kept on purpose: the
Foundry Charter's technology at x100 comes before the Bernal Sphere's at x104; the Bastion Charter's technology is at cost
column 106). `verify_bg.py` -> `40 buildings, 8 lines, 120 text entries, 40 art rows - ERRORS: 0`.
`names_r9.py --batch BG` -> `0 clash(es)`, and no near match against any staged batch.

## 1. The population gate, read in the engine (`HZ\engine\c2c\Sources\CvCity.cpp`)

The author's account is correct. I read the code myself:

* `canConstructInternal` (2567): the construct condition is tested only when `!bTestVisible && !bExposed` (3015). It
  is evaluated directly (3038), or with `evaluateChange` when `withExtraBuilding` is set (AI look-ahead, 3018-3036).
  So a gated step is still LISTED, greyed out, in a small city. It is not buildable until the city has more than N
  citizens (`Greater` is strict).
* `PrereqInCityBuildings` (2889-2905) needs the prerequisite ACTIVE (`isActiveBuilding`). An obsolete prerequisite is
  waived. Charters and steps have no bonus, power, civic or war condition, so they never become inactive. A charter
  therefore keeps its line open for good.
* **In the queue:** `doCheckProduction` (16320-16327) calls `canContinueProduction` (3189) every turn for every order.
  For a building that is `canConstruct(eBuilding, true)`, which tests the construct condition again. If the city has
  shrunk to N or fewer citizens, the order is popped with `popOrder(i, false, true)`. With `bFinish` false
  (15759-15803), the progress is NOT reset (`changeProgressOnBuilding(-iProgress)` runs only on finish). The hammers
  stay with the building, but the usual building-production decay applies after `BUILDING_PRODUCTION_DECAY_TIME`
  (13479, 16441). The city has to grow back over the line and re-queue the step. Texts say "while it is being built"
  - correct.
* **Finished:** `checkBuildings` (20433-20662), the only routine that switches finished buildings off, tests
  replacement, bonuses, war, civics, power, fresh water, `getPrereqPopulation()` (continuous) and the maximum
  population. It never tests `ConstructCondition` or `PrereqInCityBuildings`. A finished charter or step stays active
  at any size. `iPrereqPopulation`, `iNumPopulationEmployed`, `iMaxPopAllowed` and `PrereqNotInCityBuildings` occur 0
  times in the BG XML (checked by search).
* From memory notes, not re-read: the default `canConstruct` answers from a per-city cache that a population change
  does not clear (2514-2561 is the cache). A city that has just crossed a line sees the step one turn later.

## 2. The lines as a player meets them

Model: round 3's measured ceilings (52 citizens at the end of Nanotech x136, 132 at the end of Transhuman x149, 334
late in Stellar x160, 444 with the last technology x164), linear in between, about 30 at x123. The Bernal Sphere comes
at x128. "Buildable from" = the later of the technology's column and the column where the ceiling passes the gate
(160 near x150.6, 240 near x154.9). Real cities lag their ceilings, so these are the earliest columns.

| line | step | building | technology (x) | gate | ceiling at the tech | buildable from |
|---|---|---|---|---|---|---|
| Academy | charter | Academy Charter | Acoustophoresis (127) | >30 | 37 | x128 (hull) |
| | 1 | Biomimetics Atelier | Bionics (129) | >40 | 40 | ~x129.5 |
| | 2 | Helix Seminary | Quadruple Helix (139) | >90 | 70 | ~x142 |
| | 3 | Learning Science Institute | Whole Brain Emulation (141) | >160 | 83 | ~x150.6 |
| | 4 | Stellar Lyceum | **Stellar Husbandry (161)** (was Kardashev Ascension 164) | >240 | 362 | x161 |
| Shipyard | charter | Shipyard Charter | Planetary Colonization (126) | >30 | 35 | x128 |
| | 1 | Maglev Hull Cradles | Levitation (133) | >40 | 47 | x133 |
| | 2 | Evolved Hull Design Bureau | Evolved Construction (141) | >90 | 83 | ~x142 |
| | 3 | Light Sail Loft | Statites (152) | >160 | 187 | x152 |
| | 4 | Series Hull Line | Orbital Engineering (160) | >240 | 334 | x160 |
| Granary | charter | Granary Charter | Gene Enhancement (125) | >30 | 33 | x128 |
| | 1 | Grown Root Terraces | Grown Architecture (136) | >40 | 52 | x136 |
| | 2 | Phytochemical Orchards | Botanical Alchemy (141) | >90 | 83 | ~x142 |
| | 3 | Living Larder | Organic Cities (142) | >160 | 89 | ~x150.6 |
| | 4 | Closed-Loop Granary | Colony Arcology (151) | >240 | 169 | ~x154.9 |
| Free Port | charter | Free Port Charter | Lunar Colonization (125) | >30 | 33 | x128 |
| | 1 | Vacuum Freight Tube | Supersonic Rails (130) | >40 | 42 | x130 |
| | 2 | Colonists' Outfitters | Deep Space Colonies (138) | >90 | 64 | ~x142 |
| | 3 | Swarm Rotation Fair | Swarm Orchestration (153) | >160 | 205 | x153 |
| | 4 | Commons Free Exchange | Stellar Commons (156) | >240 | 261 | x156 |
| Retreat | charter | Retreat Charter | Automated Urbanization (128) | >30 | 38 | x128 |
| | 1 | Hub Hermitage | Spin Gravity (129) | >40 | 40 | ~x129.5 |
| | 2 | Cylinder Valley Preserve | Orbital Megastructures (142) | >90 | 89 | ~x142 |
| | 3 | Shifting Pavilions | Adaptive Architecture (158) | >160 | 297 | x158 |
| | 4 | Planetoid Pleasance | Artificial Planets (160) | >240 | 334 | x160 |
| Bastion | charter | Bastion Charter | Civilizational Refuges (130) | >30 | 42 | x130 |
| | 1 | Coil Interceptor Battery | Electromagnetic Voltage (133) | >40 | 47 | x133 |
| | 2 | Pressure Citadel | Abyss Colonization (142) | >90 | 89 | ~x142 |
| | 3 | Regolith Casemates | Lunar Megastructures (148) | >160 | 126 | ~x150.6 |
| | 4 | Bastion Staff College | Astroengineering (160) | >240 | 334 | x160 |
| Foundry | charter | Foundry Charter | Nano-Architecture (124) | >30 | 32 | x128 |
| | 1 | Helium-3 Fusion Forge | Helium-3 Mining (128) | >40 | 38 | ~x129.5 |
| | 2 | Space Frame Node Forge | Megastructure Engineering (140) | >90 | 77 | ~x142 |
| | 3 | Megacasting Floor | Planetary Megastructures (149) | >160 | 132 | ~x150.6 |
| | 4 | Makers' Conservatory | **Kardashev Ascension (164)** (was Stellar Husbandry 161) | >240 | 444 | x164 |
| Forum | charter | Forum Charter | Ontological Engineering (127) | >30 | 37 | x128 |
| | 1 | Hall of Attestation | Androids (132) | >40 | 45 | x132 |
| | 2 | Geodesic Moot | Synergetics (140) | >90 | 77 | ~x142 |
| | 3 | Charter Review Commission | Colony Governance (154) | >160 | 224 | x154 |
| | 4 | Hall of Open Counsel | Precision Social Engineering (154) | >240 | 224 | ~x154.9 |

Findings:
* The gates bind where they should: charter and step 1 in late Nanotech, step 2 at about x142 for every line, step 3
  near x150. Every Transhuman step 3 waits for the 160 gate (the author says so).
* **Fixed:** the Academy's last step sat on Kardashev Ascension (x164). That is the last technology and the 6,000,000
  capstone. Research after it buys nothing, so the Academy's step 4 per-citizen research would have arrived only once
  research had no use left. I exchanged it with the Foundry's step 4 on Stellar Husbandry (x161, BG's own slot). The
  Lyceum now helps toward the 6M technology. The Foundry's last step sits on the capstone, where production is all
  that counts: the Dyson Swarm Coordinator (P2K, 160,000 hammers, hurry-locked) needs Kardashev Ascension.
* Gates that do not bind in a grown city (they still bind for a young colony): Shipyard 3 and 4, Free Port 3 and 4,
  Retreat 3 and 4, Bastion 4, Academy 4, Foundry 4. That is fine.
* Dead stretches longer than about ten columns after a step becomes buildable: Retreat x142 -> x158 (step 3 is tied to
  Adaptive Architecture; the 160 gate only opens near x150, so about 7 columns of real waiting); Foundry x150.6 ->
  x164 (13 columns, but it is the price of putting production on the capstone); Forum x142 -> x154 and Free Port
  x142 -> x153 (11-12, of which 8 are the gate). Not changed.

## 3. Worth of the eight lines

All five buildings built, 340 citizens, flat + per citizen, before percent modifiers (`gen_bg.py` table after the
review):

| line | cost | output | other |
|---|---|---|---|
| Academy | 30,705 | research 318, production 3, health 1 | +5 percent research, 9 slots, education |
| Shipyard | 34,175 | production 143, research 20, gold 15 | military production +13, space craft +6, 8 slots |
| Granary | 28,005 | food 120, production 21 (was 0), gold 15, health 25, happiness 2 | 3 slots (was 1) |
| Free Port | 31,845 | gold 338, production 3, happiness 1 | +5 percent gold, +1 trade route, 7 slots |
| Retreat | 36,395 | culture 308, happiness 12, health 3 | +2 percent culture (was 5), 5 slots, tourism |
| Bastion | 33,795 | espionage 243 (was 213), production 18, happiness 3, health 5 | defence +95, bombard +15, experience +9 (was 7), 5 slots (was 2) |
| Foundry | 33,965 | production 218 | +3 and +5 percent production, 7 slots |
| Forum | 32,345 | gold 109, culture 10, happiness 19 | maintenance -15 percent, espionage defence +25, crime -30, 7 slots |

* Raw values are comparable (about 300 of each line's own output). Flavour weight is equal (10/8/8/8/10 everywhere).
  At 30-60 citizens the flat parts decide, and the charter plus step 1 of every line is worth about 20-50 of its own
  output. For the Granary that is 30 food, about 1.4 citizens at 45.
* **Granary** (weakest; food is capped at 120 over the line, and health is food at a megacity's ceiling, one food per
  missing health point): +3/+5/+5/+8 production from its mills, presses and preserving works on the charter and steps
  2-4, and Doctor slots on the charter and step 4. No food was added. Health is unchanged (it would act as food).
* **Bastion**: +10 espionage and a Warden slot on the charter (round 8's Warden, decision 12), a Warden slot on the
  Pressure Citadel, +2 experience on the Regolith Casemates (barracks; R9-BM1 allows the Bastion line), and +20
  espionage and an Investigator slot on the last step. Defence is unchanged, because decision 15 halves BM's defence
  for the same reason.
* All within guide 5: per building flat commerce 40/60/90, production 10/15/25, happiness+health 4/5/5, at most 2
  slots, one percent modifier (5 only on a charter or last step). Per-citizen effects are only on charters and last
  steps, at most 25 hundredths; the Granary charter has none.
* For the coordinator: per-citizen COMMERCE (`CommercePerPopChanges`) is multiplied by the city's commerce
  modifiers, while per-citizen and flat production (`YieldPerPopChanges`, `YieldChanges`) are not (memory of the
  round-3 game runs). In a late megacity with the live +290 percent research, the Academy's 318 becomes about 1,200.
  The Academy and Free Port lines are therefore the strongest in effect, and the Shipyard and Foundry the weakest
  relative to their raw numbers. I left it, because that is how every C2C building behaves.

## 4. Cross-batch independence and the fixed Types

* The eight charter Types are exact: `BUILDING_HZ_CHARTER_ACADEMY`, `_SHIPYARD`, `_GRANARY`, `_FREE_PORT`, `_RETREAT`,
  `_BASTION`, `_FOUNDRY`, `_FORUM` (validator R9-G1 and the generator's assert).
* BG requires only `BUILDING_HZ_BERNAL_SPHERE` (live, OH; no population gate of its own, both orbital categories,
  x128) and its own Types. A search of every staged round-9 XML for the 40 BG Types finds them only in BG. No
  `PrereqNotInCityBuildings` (R9-G2).

## 5. Changes (old -> new, all through `_work\gen_bg.py`; `notes_head.md` has a review paragraph)

Repeats -> new subjects (class, cost, effects kept unless stated):
* Hall of Emulated Tutors -> **Learning Science Institute** (live Emulated Faculty Hall, FB6, same technology).
* Low-Spin Bathhouse -> **Hub Hermitage** (BH Spin Bathhouse; baths are BH's theme).
* Outbound Bonded Warehouse -> **Colonists' Outfitters** (BE Automated Bonded Store; bonded storage is BE's).
* Swarm Pilotage Office -> **Swarm Rotation Fair** (BE Guild of Harbour Pilots, same Trinity House anchor; live Swarm
  Orbit Directorate on the same technology).
* Great Drydock Ring -> **Series Hull Line** (live Cislunar Shipwright Assembly, FB6 NW, same technology).
* Girder Rolling Mill -> **Space Frame Node Forge** (live Truss Spar Assembly Swarm, FB9, same technology).
* Lifted-Metal Refinery -> **Makers' Conservatory** (live Lifted Hydrogen Depot, same technology). It also moved to
  Kardashev Ascension, and its air pollution +15 became education +15 (a school).
* Pulse-Hardened Keep -> **Coil Interceptor Battery** (BM Hardened Command Post: EMP hardening, Starfish Prime).
* Flare Bulwark -> **Bastion Staff College** (BZ Sunward Storm Bulwark: storm shield, Carrington). Also +20 espionage
  and 1 Investigator slot.
* Hall of Standing -> **Hall of Attestation** (BC Guardians' Chamber / Equal Standing Commission: legal standing of
  artificial persons is BC's).
* Sortition Chamber -> **Charter Review Commission** (BC Chamber of Lots and Citizens' Jury Hall: same kleroterion and
  Irish Citizens' Assembly).

Technology: Stellar Lyceum Kardashev Ascension -> Stellar Husbandry. Its pedia was rewritten without Kardashev and
without becoming an observatory, because the live Helioseismology Station is on that technology.

Numbers: Granary Charter +3 production, +1 Doctor; Phytochemical Orchards +5 production; Living Larder +5 production;
Closed-Loop Granary +8 production, +1 Doctor. Bastion Charter +10 espionage, +1 Warden; Pressure Citadel +1 Warden;
Regolith Casemates +2 experience; Bastion Staff College +20 espionage, +1 Investigator. Planetoid Pleasance culture
percent 5 -> 2 (decision 13; BG's only culture percent). Net batch: production +385 -> +406 at 340 citizens,
espionage +213 -> +243.

Texts (shared anecdotes and overlaps, plus the brief's point 5):
* Retreat Charter: Keynes's fifteen-hour week (the subject of BQ's World Wonder) -> Robert Owen's slogan of 1817.
* Bastion Charter: Cheyenne Mountain (BM) and a drilled refuge (the live Refuge Biome on the same technology) -> a
  civic text: the wardens and the council set apart shield, armoury and watch under civil rules.
* Foundry Charter: Feynman 1959 (also in BI and BQ) removed; the charter now binds the foundry to make first what the
  city needs to live.
* Evolved Hull Design Bureau: NASA ST5 (BE's anchor) -> John Holland 1975.
* Light Sail Loft: Forward's statite patent (BQ's Polar Statite, same technology) and IKAROS (BE) -> the physics of
  light pressure.
* Commons Free Exchange: Ostrom (BE) -> Amsterdam and the VOC, 1602; "orbit" dropped (BZ Geostationary Slot
  Exchange).
* Closed-Loop Granary: Biosphere 2 (BH and BL) removed.
* Forum Charter: "register of agreed meanings" removed (the live Orbital Ontology Registry on the same technology).
* Geodesic Moot: the budget vote removed (BC Participatory Budget Council).
* Pressure Citadel: "the whole population fits inside" -> the garrison, stores and surgeons.
* Shipyard Charter: now says who asks for it (yard crews and colony societies).
* Biomimetics Atelier: "at Dayton, Ohio" removed (not verifiable). Helix Seminary: "living" removed (fixed cells).
* No charter text says or implies that one charter rules out another. Every Strategy line says "a city may hold every
  charter".

## 6. Fact checks (claim - source - verdict)

| building | claim | source | verdict |
|---|---|---|---|
| Biomimetics Atelier | Steele coined "bionics", a USAF physician | en.wikipedia "Jack E. Steele" (medical doctor, USAF colonel; coined 1958) | true |
| Biomimetics Atelier | first Bionics Symposium at Dayton, September 1960 | Wikipedia: 3-day symposium 13-15 Sept 1960, no place given | September 1960 true; Dayton removed |
| Biomimetics Atelier | de Mestral burrs 1941, patent 1955 | en.wikipedia "George de Mestral" | true |
| Helix Seminary | 2013, Cambridge, G-quadruplexes seen in human cells | Biffi et al., Nature Chemistry 5, 182 (2013); Cambridge chemistry dept. | true ("living" dropped) |
| Shipyard Charter | Arsenal founded 12th century; Dante, pitch | en.wikipedia "Venetian Arsenal" (about 1104, uncertain; Inferno quoted) | true |
| Maglev Hull Cradles | Kemper's patent applied for 1934 | de.wikipedia "Hermann Kemper" (11 Aug 1934, publ. 5 Apr 1937) | true |
| Granary Charter | Potrykus and Beyer, Science, 2000 | en.wikipedia "Golden rice" | true |
| Grown Root Terraces | Khasi and Jaintia, rubber fig roots, bridges strengthen | en.wikipedia "Living root bridge" | true |
| Phytochemical Orchards | Tu Youyou, artemisinin early 1970s, old texts, Nobel 2015 shared | en.wikipedia "Tu Youyou" (1972; Ge Hong) | true |
| Closed-Loop Granary | Soleri, Arcology, 1969 | en.wikipedia "Arcology" | true |
| Free Port Charter | Livornine 1591-1593, Ferdinando I, merchants of every nation | it.wikipedia "Leggi livornine" ("Mercanti di qualsivoglia Nazione") | true |
| Vacuum Freight Tube | Paris pneumatic post 1866-1984 | en.wikipedia "Pneumatic post" | true |
| Cylinder Valley Preserve | O'Neill, Physics Today 1974, three valleys and three windows | en.wikipedia "O'Neill cylinder" | true |
| Shifting Pavilions | Price and Littlewood, Fun Palace, early 1960s, never built | MoMA 1959-61, CCA, designboom (search) | true |
| Pressure Citadel | Conshelf II 1963, Red Sea, a small crew, a month | en.wikipedia "Continental Shelf Station Two" (six, 30 days) | true (author's note "five" was wrong; the text says "small crew") |
| Geodesic Moot | Fuller's patent 1954; Synergetics 1975 | en.wikipedia "Geodesic dome" (29 June 1954) | true (1975 not re-fetched; well known) |
| Learning Science Institute | Ebbinghaus 1885, own sole subject, nonsense syllables, forgetting curve, spacing effect | en.wikipedia "Hermann Ebbinghaus" | true |
| Colonists' Outfitters | 1897, year's supply of food required; about a ton of goods; Seattle won the larger share | en.wikipedia "Klondike Gold Rush" | true |
| Swarm Rotation Fair | Champagne: six fairs a year in four towns, 12th-13th c., Low Countries cloth and Italian merchants | en.wikipedia "Champagne fairs" | true |
| Series Hull Line | 2,710 Liberty ships, 18 yards, 1941-1945, prefabricated; Robert E. Peary about 4.5 days | en.wikipedia "Liberty ship" | true |
| Space Frame Node Forge | Mengeringhausen, MERO, 1943, ball nodes | en.wikipedia "Space frame" | true |
| Makers' Conservatory | Kardashev 1964, second type = a star's output; Bauhaus, Weimar 1919, Gropius, guild of craftsmen | en.wikipedia "Kardashev scale", "Bauhaus" | true |
| Coil Interceptor Battery | Birkeland patent 1904; speeds not reached; turned to arc fertiliser | en.wikipedia "Coilgun", "Kristian Birkeland" | true |
| Bastion Staff College | Kriegsakademie re-founded by Scharnhorst, Berlin, 15 Oct 1810 | en.wikipedia "Prussian Staff College" | true |
| Charter Review Commission | Jefferson to Madison, Paris, 6 Sept 1789: earth belongs to the living; every law expires after 19 years; Madison disagreed | Founders Online editorial note; Journal of the American Revolution 2025 (quote) | true |
| Retreat Charter | Robert Owen 1817, eight hours' labour / recreation / rest | en.wikipedia "Eight-hour day" | true |
| Evolved Hull Design Bureau | Holland, Adaptation in Natural and Artificial Systems, 1975, Univ. of Michigan, genetic algorithms | en.wikipedia "John Henry Holland" | true |
| Commons Free Exchange | VOC 1602, Amsterdam shares, "often called the first modern stock exchange" | en.wikipedia "Euronext Amsterdam" | true |

That is 28 checks, covering 26 of the 40 buildings (there are no National Wonders). Not re-checked (no change, no
reader-visible date or extrapolated): Academy Charter, Helium-3 Fusion Forge (Wittenberg et al. 1986, author's
source), Hall of Open Counsel, Living Larder, Megacasting Floor, Regolith Casemates, Planetoid Pleasance, Stellar
Lyceum (now without claims). Living persons named: Potrykus and Beyer (published study). Sandberg and Bostrom left
with the replaced Tutors.

## 7. For the coordinator

1. **Overlap rule versus decision 5.** Decision 5 gives "the charters and their lines" to BG, but four lines carry
   other batches' themes by design (Free Port = BE trade, Forum = BC self-government, Bastion = BM defence, Granary
   and Retreat = BH daily life). I applied decision 12 (theme decides) and changed BG wherever the subject was the
   same. Other batches were not touched. Please confirm that reading.
2. The capstone exchange (section 2) puts BG's Foundry step 4 on Kardashev Ascension. It is a step a player builds only
   after the last technology, by design, for the Dyson Swarm Coordinator. If any other batch has buildings on
   Kardashev Ascension that give research, they have the same problem (not checked outside BG).
3. Per-citizen commerce is multiplied by city modifiers and per-citizen production is not (section 3). If the
   deciding game test shows the Academy line running away, cut the Stellar Lyceum's per-citizen research 25 -> 15.
4. Production of the round is up by +21 flat (Granary) and espionage by +30 flat plus nothing per citizen. Decision
   13 already accepted the production sum at 53 percent of the live sum.
5. The validator does not count `iExperience`, `iDefense` or `iEspionageDefense` as percent modifiers (the author
   noted this). BG's Bastion line adds defence +95 percent and bombard +15 on top of BM's halved sum. Decision 15's
   reasoning ("not unconquerable through this round alone") may want the Bastion halved too. I did not do it, because
   decision 13 says "nothing else is scaled".

## 8. To be seen in the game later

* A city at 31-40 citizens: the charters are buildable, step 1 is greyed. One turn after the city passes 40, step 1
  becomes buildable (the can-construct cache).
* Shrink a city below a gate with the step in the queue: the order drops, the hammers stay, and they decay after the
  usual delay. A finished step stays active after the shrink (no "disabled" alert).
* Eight charters in one city in either order. Hover help shows every line's steps with their requirements.
* Warden and Doctor slots on the Granary and Bastion buildings appear in the city screen. The governor's choice of
  them is not expected (it picks Engineers).
* `iExperience` on the Bastion line: units trained in a habitat with all five get +9 experience.
* The Free Port's trade route pays only in a city joined to others (round 3 finding).

## 9. Follow-up 2026-11-15 late (coordinator: decisions 19, 21; decision 15 applied to BG)

Re-run after the changes: `validate_r9.py staging\BG` -> `ERRORS: 0  WARNINGS: 2` (the same two), `verify_bg.py` ->
`ERRORS: 0`. The XML has 0 uses of `iMilitaryProductionModifier`.

**Ships (decision 21).** Read in `CvCity::getProductionModifier(UnitTypes)` (CvCity.cpp 3892-3918). The city's
military modifier reaches only units with `bMilitaryProduction`. A building's `UnitCombatProdModifiers` reaches the
unit's main combat type and each of its sub-combats (3903-3912). A scan of every unit with an orbital map category
(comments blanked) found that only the space infantry and the Swarm Guardian carry `bMilitaryProduction`. Replaced, in
the shape of BX's Fusion Drive Proving Ground and BY's Medusa (same `UnitCombatProdModifier` child names), with the
percentages kept:
* Shipyard Charter (Nanotech): military +5 -> **UNITCOMBAT_EARLY_SPACESHIP +5**. This covers the Cislunar Invader,
  plus the cislunar, lunar and planetary settlers and the cargo tug (sub-combat).
* Evolved Hull Design Bureau: military +3 -> **UNITCOMBAT_NUCLEAR_SPACESHIP +3**.
* Series Hull Line: military +5 -> **UNITCOMBAT_NUCLEAR_SPACESHIP +5**. Nuclear Spaceships are the round-8 escort
  frigate, interceptors, siege monitor, carriers, repair tenders and flagship Gagarin, the Attack Ship and the Patrol
  Corvette. As a sub-combat they also cover the worldships, seed ships, colony ark, swarm seeder, exodus fleet and
  torch freighter.
* The antimatter flagships (UNITCOMBAT_ANTIMATTER_SPACESHIP) are deliberately not covered: three are unique ships.
* Strategy lines and pedias now name these ships.
* Found on the way: the author's claim that the Maglev Hull Cradles and the Light Sail Loft speed "space workers,
  settlers" was wrong for settlers. Settlers are UNITCOMBAT_SETTLER, and UNITCOMBAT_SPACE_WORKER is the work crews,
  construction ships, shuttles, probes and satellites. Both texts were corrected (the effect is unchanged).

**Bastion defence halved** (decision 15's reasoning, in steps of 5):

| step | defence (old -> new) | other change |
|---|---|---|
| Bastion Charter | 25 -> 15 | experience 2 -> 3 |
| Coil Interceptor Battery | bombard 15 -> 5 | espionage 15 -> 20 |
| Pressure Citadel | 20 -> 10 | experience 2 -> 3 |
| Regolith Casemates | 25 -> 10 | espionage 25 -> 30 |
| Bastion Staff College | 25 -> 15 | espionage 20 -> 30 |

Line totals: defence +95 -> +50 and bombard +15 -> +5; experience +9 -> +11 (each building at most 3, R9-BM1); flat
espionage +60 -> +110 (inside 40 / 60 / 90 per era). At 340 citizens the batch's espionage is now +263 (it was +243
after the first pass and +213 as authored). The Stellar Lyceum keeps 25 hundredths of research per citizen until the
game test.

To be seen in the game: the hover help of a Shipyard building shows "+N% production of Early / Nuclear Spaceship
units", and a worldship or colony ark queued in a habitat with the Series Hull Line shows the modifier (sub-combat
path).

**Follow-up (decision 23):** the culture trim is undone. The Planetoid Pleasance is back to +5 percent culture (the author's value; the trim gave nothing in exchange, and verify_bg.py held no changed limit). Strategy and pedia lines say "five percent"; generator, checker and validator re-run: ERRORS: 0, WARNINGS: 2.
