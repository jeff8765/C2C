# Batch MS - "the Fleet of Sol" (round 8 "Crescendo", units)

26 space units of the Transhuman and Stellar eras (20 role units + 6 world-limited flagships) and 6 upgrade edges
from live units into them. Everything is written by `_work\gen_ms.py` from ONE table (`UNITS` in gen_ms.py, texts in
`_work\text_ms.py`, joined by key; the generator stops on any mismatch). Never hand-edit the XML.

| file | content |
|---|---|
| `Modules\Horizons\Horizons_MS_CIV4UnitInfos.xml` | 26 units |
| `Modules\Horizons\zDepend_Horizons_MS_CIV4UnitInfos.xml` | 6 sparse merge entries (upgrade edges into the Fleet) |
| `Modules\Horizons\Horizons_MS_CIV4ArtDefines_Unit.xml` | 26 art defines (Final Frontier hulls of BtS, own buttons) |
| `XML\GameText\Modules\Horizons\Horizons_MS_CIV4GameText.xml` | 78 keys (name, pedia, help per unit) |
| `art_MS.tsv` | 26 `icon` rows |
| `_work\gen_ms.py`, `_work\text_ms.py` | the generator and its table |
| `_work\verify_ms.py` | checker of this batch's rules (sections 1-10, below) |
| `_work\livelib.py` | read-only loader of live unit infos / art defines (core + enabled modules + installed Horizons) |

## Proof

* `python HZ\tools\hz_validate.py HZ\staging\MS` -> `ERRORS: 66   WARNINGS: 0`. **All 66 are one kind:**
  `unknown identifier UNITCOMBAT_HZ_SPACE_{HULL,ESCORT,CAPITAL,CARRIER,CIVIL,INFANTRY}` in `SubCombatTypes` /
  `UnitCombatMods` - the six unit combats batch NS defines (guide 7, published in `staging\NS\subcombats_NS.tsv`; NS has
  not staged its XML yet). Nothing else is reported: every tag path, technology, building, build, unit combat, special
  unit, property and text key is known. They disappear when NS's `*_CIV4UnitCombatInfos.xml` is staged (and the
  validator learns that kind - guide 3.1 says it does not know UnitCombatInfo yet).
* `python _work\verify_ms.py` -> `CHECK RESULT: all checks passed (26 units, 15 upgrade edges, 6 merge entries)`.
  It checks: new Types and wired text keys, pedia 75-130 words, ASCII / no `% < > &`; display names against
  `names_existing_r8.tsv` (20,649) and every other staged batch's GameText; technology live + enabled + Transhuman or
  Stellar (`tech_tree_r8.tsv`), ObsoleteTech = the technology of an upgrade target; MapCategoryTypes present and only
  space categories; every unit gated; every upgrade edge (own and merged): target exists, same or later column, a
  shared map category, the target trainable in the source's yards, the target lists the source's default UnitAI (else
  `getUpgradeCity` never finds an upgrade for an AI unit); the Corvette, Lander, Attack Ship and Swarm Guardian each in a
  line; merge entries hold only Type / UnitUpgrades / FormationType DEFAULT and the live unit has none of the tags a
  merge loses; every listed UnitAI passes the capability test of `CvPlayerAI::AI_unitValue`; NS sub-combats exactly per
  NS's "ms" row and exactly one QUALITY / GROUP / SIZE sub-combat (Size Matters); carriers have a wing in the batch;
  flagships world-limited, not purchasable, not upgradable; payload units at 70 percent, not upgradable, not hurried,
  not purchasable; art: own group-0 define, button path, NIF / KFM / SHADERNIF / shadow exist (BtS disk or
  `tools\art_catalog.json`), no two units with the same model at the same scale; `art_MS.tsv` one icon per unit. It also
  prints costs beside the column medians of `cost_levels_r8.tsv`.

## Count: 26 instead of 22 (told the coordinator at the start)

Guide row MS asks for 9 military roles and 5 civilian craft, "each role in two steps with an upgrade edge", plus 6
flagships: 34 units if every step were new. 22 cannot hold that. I used live units as steps wherever that is honest
and paired civil and military craft of one trade (surveyor -> recon probe, rescue tender -> hospital ship): 20 new role
units + 6 flagships = 26, every military role in two steps. If 22 is wanted, drop the Stellar steps of repair tender,
police cutter, marines and monitor (one table row each; the merge edges and texts follow automatically; then the T
steps lose their ObsoleteTech - verify_ms catches it).

## The units

x = live grid column of the technology. Cost: see "Costs" below. All: `iHurryCostModifier` 10000 (space convention),
`bCanMoveAllTerrain`, `bCanMoveImpassable`, single-ship mesh (interceptors: three-ship flight as the OU Exodus Fleet),
FORMATION_TYPE_DEFAULT, `Advisor` MILITARY (civil craft keep their clone's ECONOMY / GROWTH).

| Type | name | role / NS sub-combats | tech (x) | cost | str | moves | categories / yards | AI | effect in one line |
|---|---|---|---|---|---|---|---|---|---|
| UNIT_HZ_POLICE_CUTTER | Police Cutter | police / HULL+ESCORT | BINARY_LEGISLATION (123) | 4600 | 110 | 10 | ALL7 / ports | PROPERTY_CONTROL, CITY_DEFENSE, INVESTIGATOR | crime -40 city / -24 plot, investigation 120, Sentinel's criminal targets and Hide-and-Seek vision |
| UNIT_HZ_RESCUE_TENDER | Rescue Tender | civil healer / HULL+CIVIL | CRYONICS (125) | 3600 | 30 def. | 14 | ALL7 / ports | HEALER, PROPERTY_CONTROL | heals people 25/10, spacecraft 10, support 8; disease -15/-8 |
| UNIT_HZ_SHUTTLE_COURIER | Shuttle Courier | civil trade / HULL+CIVIL | WEIGHTLESS_FLIGHT (125) | 2400 | - | 30 | ALL7 / ports | MERCHANT (human-only) | trade mission for gold in foreign cities (iBaseTrade 60) |
| UNIT_HZ_ORBITAL_SURVEYOR | Orbital Surveyor | civil recon / HULL+CIVIL | ASTROGATION_CONSTELLATION (126) | 3000 | 30 def. | 20 | ALL7 / ports | EXPLORE | explorer, withdraws 60 |
| UNIT_HZ_ORBITAL_INTERCEPTOR | Orbital Interceptor | interceptor / HULL+ESCORT | FRICTIONLESS_FLIGHT (128) | 4400 | 120 | 16 | OPEN3 / yards | COUNTER, ATTACK | +50 vs CAPITAL, +25 vs CARRIER, 1 first strike, withdraw 30, no defensive bonus; Special FIGHTER (carried) |
| UNIT_HZ_REPAIR_TENDER | Repair Tender | repair / HULL+CARRIER | NANOMORPHICS (130) | 5000 | 60 def. | 10 | OPEN3 / yards | HEALER | heals spacecraft 25/10, mechanical 15/5, support 10 |
| UNIT_HZ_STRIKE_CARRIER | Strike Carrier | carrier / HULL+CARRIER | PLANETARY_DEFENSES (131) | 7600 | 120 | 10 | OPEN3 / yards | RESERVE, ESCORT, CITY_DEFENSE | carries 4 interceptors; heals spacecraft 15, support 4 |
| UNIT_HZ_BOARDING_MARINES | Boarding Marines | marines / INFANTRY | NANOSHIELDING (131) | 6400 | 160 | 6 | ALL7 / yards + body yards | ATTACK_CITY, ATTACK, CITY_DEFENSE | crosses space AND lands; city attack +25; +25 vs CAPITAL and INFANTRY |
| UNIT_HZ_BELT_PROSPECTOR | Belt Prospector | civil worker / HULL+CIVIL | ASTEROID_EXTRACTION (131) | 4200 | - | 24 | ALL7 / ports | WORKER | builds asteroid mine, Martian mine, Jovian scoop, paraterraformed asteroid; work rate 600 |
| UNIT_HZ_SIEGE_MONITOR | Siege Monitor | monitor / HULL+CAPITAL | SOLAR_ORDNANCE (133) | 7000 | 165 | 8 | OPEN3 / yards + spacecraft factory | ATTACK_CITY, COLLATERAL | bombard 25, collateral 60 (4 units), city attack +25 |
| UNIT_HZ_FLAGSHIP_GAGARIN | Frigate Gagarin | flagship escort / HULL+CAPITAL | NUCLEAR_PULSE_PROPULSION (134) | 16000 | 230 | 16 | OPEN3 / yards | COUNTER, ATTACK, ESCORT | world unit; 2 first strikes, +50 vs ESCORT |
| UNIT_HZ_ICE_HAULER | Ice Hauler | civil food / HULL+CIVIL | ASTROECOLOGY (136) | 3600 | - | 24 | ALL7 / ports | MERCHANT (human-only) | iBaseFoodChange 2520 (70 percent), used up |
| UNIT_HZ_ESCORT_FRIGATE | Escort Frigate | escort / HULL+ESCORT | FUSION_SPACECRAFT (138) | 8000 | 190 | 12 | OPEN3 / yards | COUNTER, ATTACK, ESCORT, RESERVE, CITY_DEFENSE | +50 vs ESCORT, 1 first strike |
| UNIT_HZ_FLEET_CARRIER | Fleet Carrier | carrier / HULL+CARRIER | ATOMIC_SCALE_ENGINEERING (138) | 9600 | 155 | 10 | OPEN3 / yards | RESERVE, ESCORT, CITY_DEFENSE | carries 6; heals spacecraft 20/10, support 6 |
| UNIT_HZ_CONSTABULARY_CUTTER | Constabulary Cutter | police / HULL+ESCORT | COLONY_GOVERNANCE (139) | 7200 | 170 | 12 | ALL7 / ports | as Police Cutter | crime -60/-36, investigation 200 |
| UNIT_HZ_TORCH_INTERCEPTOR | Torch Interceptor | interceptor / HULL+ESCORT | ATOMIZATION_FIELD (140) | 5800 | 165 | 18 | OPEN3 / yards | COUNTER, ATTACK | +60 vs CAPITAL, +30 vs CARRIER, withdraw 40 |
| UNIT_HZ_FLEET_REPAIR_SHIP | Fleet Repair Ship | repair / HULL+CARRIER | MOLECULAR_ASSEMBLY (141) | 7400 | 90 def. | 10 | OPEN3 / yards | HEALER | heals spacecraft 35/15, mechanical 20/10, support 14 |
| UNIT_HZ_RECON_PROBE | Recon Probe | recon / HULL+ESCORT | PLANET_SCOUTING (142) | 4600 | 60 | 24 | ALL7 / ports | EXPLORE, ESCORT | armed scout, withdraw 80 |
| UNIT_HZ_VOID_MARINES | Void Marines | marines / INFANTRY | GRAVITY_CONTROL (143) | 9000 | 215 | 8 | ALL7 / yards + body yards | as Boarding Marines | city attack +35; +35 vs CAPITAL and INFANTRY |
| UNIT_HZ_FLEET_HOSPITAL_SHIP | Fleet Hospital Ship | hospital / HULL+CARRIER | POSTHUMANISM (143) | 7600 | 80 def. | 12 | ALL7 / ports | HEALER, PROPERTY_CONTROL | heals people 45/25, spacecraft 15/5, support 16; disease -50/-30 |
| UNIT_HZ_FLAGSHIP_JOHNSON | Survey Ship Katherine Johnson | flagship recon / HULL+CAPITAL | PLANET_SCANNING (144) | 18000 | 200 | 24 | ALL7 / yards | EXPLORE, ESCORT, COUNTER | world unit; withdraw 80, +25 vs ESCORT |
| UNIT_HZ_FLAGSHIP_RIDE | Hospital Ship Sally Ride | flagship hospital / HULL+CAPITAL+CARRIER | ASTROANTHROPOLOGY (144) | 18000 | 150 def. | 14 | ALL7 / yards | HEALER, PROPERTY_CONTROL | world unit; heals people 60/35, spacecraft 30/15, mechanical 20/10, support 25; disease -80/-48 |
| UNIT_HZ_BOMBARDMENT_MONITOR | Bombardment Monitor | monitor / HULL+CAPITAL | WEAPONIZED_ANTIMATTER (145) | 9800 | 225 | 8 | OPEN3 / yards + factory | ATTACK_CITY, COLLATERAL | bombard 40, collateral 80 (6), city attack +35 |
| UNIT_HZ_FLAGSHIP_GODDARD | Cruiser Goddard | flagship cruiser / HULL+CAPITAL | ORBITAL_ENGINEERING (145) | 24000 | 290 | 12 | OPEN3 / yards + factory | ATTACK, COUNTER, ATTACK_CITY | world unit; 1 first strike, city attack +25, +25 vs ESCORT and CAPITAL |
| UNIT_HZ_FLAGSHIP_KOROLEV | Carrier Korolev | flagship carrier / HULL+CAPITAL+CARRIER | MEGASTRONG_ALLOYS (146) | 26000 | 260 | 10 | OPEN3 / yards | RESERVE, COUNTER, CITY_DEFENSE | world unit; carries 8, heals spacecraft 30/15, +25 vs ESCORT |
| UNIT_HZ_FLAGSHIP_TSIOLKOVSKY | Monitor Tsiolkovsky | flagship monitor / HULL+CAPITAL | STELLAR_ENGINE (147) | 30000 | 320 | 8 | OPEN3 / yards + factory | ATTACK_CITY, COLLATERAL, ATTACK | world unit; bombard 50, collateral 100 (8), city attack +50 |

OPEN3 = CISLUNAR + SOLAR_SYSTEM + JOVIAN (the Patrol Corvette's set: open space only). ALL7 = those + LUNAR, MARTIAN,
VENUSIAN, TITANIC (the UN freighters' set). Yards = BUILDING_CISLUNAR_DRYDOCK or BUILDING_DEEP_SPACE_DOCKING_BAY (the
Corvette's gate); + factory = also BUILDING_DEEP_SPACE_SPACECRAFT_FACTORY (the Attack Ship's gate, so a city that builds
Attack Ships can upgrade them); body yards = BUILDING_LUNAR_SHIPYARD, MARTIAN_SPACEPORT, VENUS_CARBONWORKS,
TITAN_AIRPORT (the Assault Lander's gates); ports = the UN freighters' port list (CISLUNAR_DOCKING_BAY, LUNAR_LAUNCH_SITE,
MARTIAN_FACTORY, VENUS_CARBONWORKS, DEEP_SPACE_DOCKING_BAY, TITAN_AIRPORT). All are live UN / OU gates. "def." = `bOnlyDefensive`.
Combat classes: warships NUCLEAR_SPACESHIP, ANTIMATTER_SPACESHIP from x145 (Antimatter Rockets x144 opens antimatter
drives; the dead Interstellar Invader used it); recon RECON; marines HITECH (as the Hi-Tech Marine); healers HEALTH_CARE
(people) / NUCLEAR_SPACESHIP (repair); police LAW_ENFORCEMENT (police promotion lines apply); civil craft keep their
clone's class (SPACE_WORKER, TRADE).

## The lines (every role in two steps; edges marked * are merge entries on live units)

* Escort: Cislunar Invasion Force (P2K x116) -*-> Patrol Corvette (UN x131) -*-> **Escort Frigate** (x138).
* Monitor: **Siege Monitor** (x133) -> Attack Ship (P2K x138) -*-> **Bombardment Monitor** (x145); the Siege Monitor may also go straight to the Bombardment Monitor.
* Carrier: **Strike Carrier** (x131) -> **Fleet Carrier** (x138). Interceptor: **Orbital Interceptor** (x128) -> **Torch Interceptor** (x140).
* Recon: **Orbital Surveyor** (civil, x126) -> **Recon Probe** (x142).
* Marines: Assault Lander (UN x129, surface only) -*-> **Boarding Marines** (x131, cross space) -> **Void Marines** (x143).
* Repair: **Repair Tender** (x130) -> **Fleet Repair Ship** (x141). Hospital: **Rescue Tender** (civil, x125) -> **Fleet Hospital Ship** (x143).
* Police: **Police Cutter** (x123) -> **Constabulary Cutter** (x139).
* Immobile defence (outside the Fleet, to give the Swarm Guardian its place): Cislunar Infantry (P2K x112) -*-> Swarm Guardian (UN x140); Deep Space Infantry (P2K x129) -*-> Swarm Guardian.
* No edges for: Belt Prospector, Ice Hauler, Shuttle Courier (single civil craft), and the six flagships (world units).
  The Ice Hauler is the Stellar size of UN's Volatiles Tanker but, as UN decided for its payload units, the tanker does
  NOT upgrade into it: an upgrade is paid in gold and would buy food that `iHurryCostModifier` 10000 is there to deny.
* ObsoleteTech (pack convention: the technology of the upgrade target) on the eight first steps; the Siege Monitor
  obsoletes with the Bombardment Monitor, not with the Attack Ship, because the Attack Ship is SOLAR_SYSTEM-only and
  cislunar yards could otherwise build no monitor for seven columns. No live unit is obsoleted.
* Every target lists the source's default UnitAI, so the AI upgrades too (see engine facts 3). The Corvette's default
  is ATTACK -> the Escort lists ATTACK; Attack Ship / Invader / Lander ATTACK_CITY -> targets list it; infantry
  CITY_DEFENSE -> Guardian has it.

## Engine facts the design rests on (read in `HZ\engine\c2c\Sources`)

1. **Merge entries chain**: a Type that exists is read into a new object and `copyNonDefaults(old)` (CvXMLLoadUtilitySet.cpp
   1631-1640, case 5-2), so NS's sub-combat merge and my upgrade merge on the same units both apply in either order;
   `UnitUpgrades` lists unite. FormationType is restated as DEFAULT (the live value is then kept - OT / TX precedent,
   memory `c2c-merge-entry-losses`). The file is `zDepend_*` so it loads after the pack's own UN file.
2. **Upgrade** (`CvUnit::canUpgrade` 11598, `getUpgradeCity` 11663-11829): needs gold, a move, own territory, not cargo,
   and the NEAREST own city (or, when searching, any city of the same area) must `canTrain` the target - hence target
   gates are supersets of source gates. A carrier cannot upgrade into a hull with less cargo space than it carries
   (11729). The AI's automatic search only accepts a target whose `AI_unitValue` for the unit's current UnitAI is
   higher (11680-11681): a target lacking that UnitAI gets 0 and is never chosen.
3. **AI capability tests** (`CvPlayerAI::AI_unitValue` 10237-10600) - all listed roles pass (verify_ms 6): COUNTER needs a
   `UnitCombatMods` entry (escorts, interceptors, Gagarin, Goddard, Korolev, Johnson have one); HEALER needs
   `iNumHealSupport` x heal > 0 (`AI_unitHealerValue` 10181); PROPERTY_CONTROL a positive property value (crime / disease
   AIWeight -150 x negative amount); EXPLORE combat > 0 (hence the surveyor's 30, `bOnlyDefensive`); CITY_DEFENSE not
   `bNoDefensiveBonus` (so the interceptors and recon craft do not list it); ATTACK_CITY not `bNoCapture`.
4. **Carriers** (`CvUnit::canLoadOntoUnit` 6863, `cargoSpaceAvailable` 14845, `isCarrier` 34719): any unit with
   `SpecialCargo` or `DomainCargo` is a carrier; a unit loads if its `Special` equals the carrier's `SpecialCargo` and its
   domain equals `DomainCargo`. Carriers: SpecialCargo SPECIALUNIT_FIGHTER + DomainCargo DOMAIN_LAND; interceptors:
   DOMAIN_LAND + Special SPECIALUNIT_FIGHTER. FIGHTER has `bCityLoad 0` (loads anywhere). Earth air fighters cannot board
   (domain AIR), my interceptors cannot board the Earth Fusion Carrier (DomainCargo AIR). Live precedent for land units
   carrying land units: Medevac Dropship (DomainCargo LAND), Sentinel / Police Mech (SpecialCargo PEOPLE). The DLL keys
   on SPECIALUNIT_FIGHTER only in the Size Matters cargo rank (34706). **UNVERIFIED / GUESS: the AI never loads
   interceptors onto a land carrier** (its carrier AI is UNITAI_CARRIER_SEA); for the AI the carriers are reserve /
   escort hulls and the interceptors fight alone.
5. **Bombard ignores map categories** (`bombardTarget` 8563 takes any adjacent city with `isBombardable`, CvCity.cpp 10201:
   enemy and defence above the minimum). So an open-space monitor (OPEN3) can bombard a city on the Moon, Mars, Venus or
   Titan next to it, which only marines and landers can then enter - the intended division of labour.
6. **Trade mission** (`CvUnit::canTrade` 10311-10348, `getTradeGold` 10275, `trade` 10352): only in a city of ANOTHER
   team; gold = (iBaseTrade + iTradeMultiplier x trade profit) x city population / 10, scaled by distance from the city of
   origin and game speed; the unit is NOT used up - it returns to its city of origin (10389-10393). In megacities of
   300+ citizens that is a lot of gold per trip; hence iBaseTrade 60 (live Freight 120) and the clone's
   `iInstanceCostModifier` 15 kept. Human-only (MERCHANT).
7. Map categories, iMaxGlobalInstances (counts units ever created: a lost flagship is gone for good), healers,
   property units, hurry-food payload: as `content\r8\ENGINE_FACTS_R8_UNITS.md` 3.2 and `staging\UN\notes_UN.md`.

## Decisions a reviewer should look at

1. **Warships stay in open space (OPEN3)**, like the Corvette and the Attack Ship; taking a city on a body is the job of
   the marines (ALL7) after monitors have bombarded it. Police, healers, recon, civil craft and two flagships (Johnson,
   Ride) are ALL7 so they can serve or explore cities on the bodies.
2. **No COMBATANT sub-combat on hulls**: the live hulls have none and NS gives them only the space lines; adding it would
   open ~300 Earth promotions (terrain, woodsman ...) to warships. The marines keep the Hi-Tech Marine's list, COMBATANT
   included, as P2K space infantry do.
3. **Costs**: the live space military costs a flat 4,850 (Lander, Corvette, Attack Ship) - well under Earth units of the
   same columns (Assault Mech 7,700 x129, Hi-Tech Robot 8,300 x131). My warships sit between: 4,400-7,600 in
   Transhuman, 5,800-9,800 in Stellar, roughly 200 per column, carriers +20 percent, civil craft 0.4-0.7, flagships
   2-3x their role. The Stellar column medians of `cost_levels_r8.tsv` (16,000-32,000) are inflated by worldships and
   seed ships and were not followed (verify_ms prints both). Strength 110-225 for role units (Corvette 150 x131,
   Attack Ship 180 x138, dead Interstellar Invader 240 x145), 230-320 for flagships.
4. **Flagship names** use the ship-class word + surname ("Carrier Korolev") because the bare names are great-person
   names already (e.g. "Sergei Korolev", "Sally Ride"). All six are dead public figures. Pioneers: Tsiolkovsky,
   Goddard, Korolev, Gagarin, Katherine Johnson, Sally Ride.
5. **Belt Prospector** duplicates four mining builds of the Magsail Worker / Nanoworker at a higher work rate; it is an
   AI-usable worker. The courier and the ice hauler are human-only (MERCHANT), as UN's freighters.
6. The three live GALACTIC units (Worldship Defender, Bracewell Probe, Interstellar Invader) cannot be rescued by a
   merge: their AND gate (SPACE_COLONY_INTERSTELLAR_MOTHERSHIP / INTERSTELLAR_SELF_REPLICATING_FACTORY) cannot be removed
   by a sparse merge (facts 3.2 trap 1) - the Fleet fills their roles instead (Bombardment Monitor for the Invader,
   Recon Probe for the probe, Swarm Guardian line for the defender).
7. Upgrade Cislunar / Deep Space Infantry -> Swarm Guardian is outside the Fleet; it is honest (both immobile defenders
   of space cities, the Guardian later and stronger, no gate) but drop the two rows if the coordinator prefers.

## Art

Every model is a Final Frontier hull shipped loose with BtS (`Beyond the Sword\Assets\Art\Units\FinalFrontier_*`),
including Firaxis's own II / III texture variants (same NIF, other `_DIFF.dds`; ENGINE_FACTS_R8_UNITS 4.3). Values
(`fScale`, `fInterfaceScale`, shadow NIF, `fBattleDistance`, `fRangedDeathTime`) come from the Final Frontier mod's own
defines (`Mods\Final Frontier\Assets\XML\Art\CIV4ArtDefines_Unit.xml`); the element set is that of the live pack define
ART_DEF_UNIT_HZ_PATROL_CORVETTE (no `bActAsAir`, as UN's warships). Starbase at 0.35 as OU's Swarm Seeder; flagships 1.2x
(Korolev 1.4x on Carrier I, which the Colony Ark / Fusion Carrier use at 0.26 / 0.21). verify_ms checks every file and
that no two units share model and scale. Shadows live in the vanilla FPK (art catalogue). Never shown by C2C so far:
Destroyer, Cruiser, Battleship, Fighter, Bomber, Planetary Defense, Construction Ship and all II / III variants -
cosmetic risk only (a wrong path shows an invisible unit). Assignment: Escort Destroyer I, Gagarin Destroyer II,
Johnson Destroyer III, monitors Cruiser I / II, Goddard Cruiser III, Tsiolkovsky Battleship I, carriers Carrier II / III,
interceptors Fighter I / II (three-ship flights), courier Fighter III, surveyor Scout II, probe Scout III, marines
Invasion Ship II / III, repair Construction Ship / Starbase II, rescue / hospital / Ride Bomber I / II / III, police
Stealth Ship II / III, prospector / ice hauler Planetary Defense I / II. Buttons: `art_MS.tsv` (26 icons).

## Tests needed in the game (add to the units test list, ENGINE_FACTS_R8_UNITS 12)

1. Build gates: a cislunar city with Cislunar Drydock trains the OPEN3 warships, not the Belt Prospector unless it has a
   Cislunar Docking Bay; a Mars city with Martian Spaceport trains Boarding Marines; no MS unit appears in an Earth city.
2. Load two Orbital Interceptors onto a Strike Carrier in open space, move the carrier, unload; a fifth interceptor is
   refused (cargo 4); a Boarding Marines unit is refused (no Special FIGHTER).
3. Upgrades: Patrol Corvette -> Escort Frigate in a drydock city; Attack Ship -> Bombardment Monitor in a spacecraft
   factory city; Assault Lander on Mars -> Boarding Marines (nearest city must have one of the marine yards); the merge
   entries did not drop the NS sub-combats (pedia of the Corvette shows both).
4. A Siege Monitor in open space bombards an adjacent enemy Mars city; Boarding Marines then attack it.
5. Police Cutter in a 300-citizen orbital city: crime falls; Fleet Hospital Ship: disease falls and units heal.
6. Shuttle Courier trade mission in a foreign space city: gold paid, unit back in its home city.
7. Flagships: build one, check it can never be built again after it dies (iMaxGlobalInstances).
8. Look of the 26 models at their scales (memory `bench-pictures`).
9. AI soak on a Stellar save: AI trains escorts, monitors, marines, police, healers; it does not flood one type.

## Sources (facts in the pedia texts)

Checked 2026-11-14 on these pages (English Wikipedia unless named); facts not listed here are common reference facts
re-read in the same articles of the people concerned.
* Escort Frigate - Laser Weapon System on USS Ponce, Persian Gulf, late August 2014; disabled a ScanEagle drone, burned
  the engine of a small boat; declared operational September 2014: en.wikipedia.org/wiki/Laser_Weapon_System.
* Siege Monitor - USS Monitor vs CSS Virginia, Hampton Roads, 9 March 1862 (Battle of Hampton Roads article); Project
  Thor, Jerry Pournelle at Boeing in the 1950s; 2003 USAF Transformation Flight Plan "Hypervelocity Rod Bundles":
  en.wikipedia.org/wiki/Kinetic_bombardment.
* Bombardment Monitor - Project Orion: ARPA sponsorship July 1958, Ted Taylor at General Atomics, Freeman Dyson, USAF
  "Deep Space Bombardment Force" battleship concept, 1963 Partial Test Ban Treaty, cancelled 1964:
  en.wikipedia.org/wiki/Project_Orion_(nuclear_propulsion).
* Strike Carrier - USS Macon: commissioned 23 June 1933, up to five F9C Sparrowhawks on a trapeze, internal hangar, lost
  12 February 1935 off Big Sur: en.wikipedia.org/wiki/USS_Macon_(ZRS-5).
* Fleet Carrier - Eugene Ely, take-off from USS Birmingham 14 November 1910, landing on USS Pennsylvania 18 January 1911;
  HMS Argus 1918 first full-length flat deck (articles Eugene Ely, HMS Argus (I49)).
* Orbital Interceptor - ASM-135: Solwind P78-1 destroyed 13 September 1985, F-15A, Maj. Wilbert D. "Doug" Pearson, launch at
  about 11,600 m, target about 555 km, programme cancelled 1988: en.wikipedia.org/wiki/ASM-135_ASAT.
* Torch Interceptor - Brilliant Pebbles: Lowell Wood and Edward Teller, LLNL, 1987; ~10,000 reduced to 750-1,000; stop
  work December 1993: en.wikipedia.org/wiki/Brilliant_Pebbles.
* Orbital Surveyor - Lunar Orbiter: five missions 1966-1967, ~99 percent of the Moon at 60 m or better, first three for
  20 Apollo candidate sites: en.wikipedia.org/wiki/Lunar_Orbiter_program.
* Recon Probe - New Horizons Pluto flyby 14 July 2015, launched January 2006, ~14 km/s (article New Horizons).
* Boarding Marines - Royal Marines raised 1664 (article Royal Marines); SUSTAIN, Marine Corps concept from about 2002, 13
  marines anywhere within 2 hours: en.wikipedia.org/wiki/SUSTAIN_(military) and nationalinterest.org ("The U.S. Marine
  Corps Almost Built a Space Plane").
* Void Marines - Leonov, Voskhod 2, 18 March 1965, ~12 minutes, suit vented to re-enter (article Alexei Leonov);
  McCandless, MMU, 7 February 1984, ~100 m from Challenger (article Bruce McCandless II).
* Repair Tender - Skylab 2 (Conrad, Kerwin, Weitz), parasol through the scientific airlock, solar wing freed on an EVA
  (article Skylab 2); five Hubble servicing missions 1993-2009 (article Hubble Space Telescope).
* Fleet Repair Ship - MEV-1 docked with Intelsat 901 on 25 February 2020, service resumed 2 April 2020:
  en.wikipedia.org/wiki/Mission_Extension_Vehicle.
* Rescue Tender - X-38: CRV for up to seven, flights from 1999, cancelled 29 April 2002, Soyuz as lifeboat:
  en.wikipedia.org/wiki/X-38.
* Fleet Hospital Ship - Valeri Polyakov, Mir, 8 January 1994 - 22 March 1995, ~437 days, physician, Mars-mission purpose:
  en.wikipedia.org/wiki/Valeri_Polyakov.
* Police Cutter / Constabulary Cutter - Revenue Cutter Service, act of 4 August 1790, Hamilton, ten cutters, merged 28
  January 1915 into the Coast Guard: en.wikipedia.org/wiki/United_States_Revenue_Cutter_Service; Outer Space Treaty Art.
  VIII (state of registry retains jurisdiction over object and personnel; UNOOSA treaty text); ISS IGA of 29 January
  1998, Art. 22(1) criminal jurisdiction over own nationals: JAXA space-law reproduction of the agreement
  (www.jaxa.jp/library/space_law/chapter_3/3-2-2-9/3-2-2-922_e.html) and ESA's ISS legal framework page.
* Belt Prospector - Hayabusa capsule landed 13 June 2010 at Woomera (article Hayabusa); OSIRIS-REx capsule over Utah 24
  September 2023 (article OSIRIS-REx); US Commercial Space Launch Competitiveness Act 2015 (article of that name).
* Ice Hauler - LCROSS impact in Cabeus crater 9 October 2009, water detected (article LCROSS).
* Shuttle Courier - Pony Express April 1860 - October 1861, ~10 days (article Pony Express); Regulus missile mail from USS
  Barbero 8 June 1959, ~3,000 letters, ~22 minutes, Mayport: en.wikipedia.org/wiki/Missile_mail.
* Gagarin - Vostok 1, 12 April 1961, 108 minutes, age 27; died 27 March 1968 in a MiG-15UTI crash near Kirzhach, east of
  Moscow (article Yuri Gagarin).
* Goddard - first liquid-fuel rocket 16 March 1926, Auburn, Massachusetts, ~2.5 s, 41 ft; NYT editorial 1920, correction
  17 July 1969; died 1945 (article Robert H. Goddard).
* Katherine Johnson - NACA/NASA Langley 1953-1986, Freedom 7 trajectory 1961, Glenn's request 1962, Apollo 11, Presidential
  Medal of Freedom 2015, died 24 February 2020 aged 101 (article Katherine Johnson).
* Sally Ride - STS-7, 18 June 1983; Rogers Commission and Columbia Accident Investigation Board; died 23 July 2012 (article
  Sally Ride).
* Korolev - Gulag/Kolyma 1938-1940s, Chief Designer, R-7, Sputnik 4 October 1957, name secret until death 14 January 1966
  (article Sergei Korolev).
* Tsiolkovsky - Kaluga schoolteacher, rocket equation published 1903, multistage rockets / stations, died 1935 (article
  Konstantin Tsiolkovsky).
No quotations are used.

## Open

* The 66 validator errors vanish only when NS stages its unit-combat XML; nothing in MS needs to change for that.
* All behaviour listed under "Tests needed" is untested in the game (no game was started; not my role).
* The coordinator decides 26 vs 22 (see "Count").
