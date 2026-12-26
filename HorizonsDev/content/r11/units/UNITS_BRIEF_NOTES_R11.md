# Round 11 units - notes for the authors of UB UC UD UE UM UR (units planner, 2026-11-28)

Plan: `UNITS_PLAN_R11.tsv` (142 slots), live lines `LINES_R11.md` + `unit_lines_live.tsv`, scan `role_scan_r11.txt`.
Source of truth `_work\plan_rows.py`; `python _work\build_plan.py` rewrites the TSV and the scan (needs
`_work\live_units.pkl`: `python _work\live_units.py`, 3 min). Change a slot there, re-run, keep the scan at zero.

## 1. Rules for every batch (PRIMER 4.0 / 4.4, ENGINE_FACTS_R8_UNITS 3 and 11 apply in full)

1. Deep-copy the `clone` (a live unit), then edit; `_work\diff_<b>.py` lists every changed tag. Copy its
   `SubCombatTypes`, `UnitAIs`, `FormationType`, mesh groups. The clone is usually the line neighbour BEFORE the gap,
   so it is often one era older (that is why it is a gap): raise `iCost` / `iCombat` to the `strength_note`, keep its
   gates unless the note says otherwise, and update resource gates to the slot's era (copy them from the target).
2. **Role-union rule** (the scan assumes it): a planned unit carries every `UnitAIs` entry and every role tag
   (bombard, collateral, interception, cargo, healing, property manipulators, investigation, builds) of each unit in
   its `upgrades_from`. Example: Velites keep Javelineer's COUNTER, Directed-Energy Destroyer the Unmanned
   Destroyer's MISSILE_CARRIER_SEA, Petardiers the Siege Miners' bombard. One SpecialCargo only - keep the clone's.
3. `upgrades_to` = the unit's own `UnitUpgrades` (every listed target, none dropped: a unit is hidden only when ALL
   its targets are available; several plans rely on a second target). `upgrades_from` that are LIVE units = merge
   entries in `zDepend_Horizons_<B>_CIV4UnitInfos.xml`: Type + `UnitUpgrades` (the new Type only; lists unite) +
   `<FormationType>FORMATION_TYPE_DEFAULT</FormationType>`; restate `CivilizationNames`, `ExtraHoverText`,
   `iAttack/DefenseCombatModifier` if the live unit has them. Never a merge on a live unit for any other tag.
   One merge entry per live unit per batch (Thunderclap Trebuchet has four sources, Habitat Defence Corps five).
4. `ObsoleteTech` (pack convention) = the tech of the unit's first `upgrades_to`; none for a line end.
5. `MapCategoryTypes` exactly as the TSV (Earth `MAPCATEGORY_EARTH`; space lists; Verification Inspectors Earth +
   all space). Space units: `iHurryCostModifier` 10000, `bCanMoveAllTerrain`/`bCanMoveImpassable` as the clone, the
   clone's space-dock gates, the NS sub-combats (`UNITCOMBAT_HZ_SPACE_*`) the clone has.
6. Art: `art_donor`'s model re-scaled (own `fScale`), own button `Art/Interface/Buttons/Horizons/hz_<n>.dds` (mesh
   group 0's define is yours), or a byte-patch re-skin (PRIMER 4.4). No new skinned figures. Commerce Raider uses
   the Ironclad model but the Privateer's role; set `Combat UNITCOMBAT_STEAM_SHIPS` with the Ironclad's sub-combats.
7. Texts: `Description`, `Civilopedia` (90-160 words, sources in `notes_<B>.md`), `Help` (what it does in play,
   esp. its upgrade and any unusual tag). The `why` column is the brief, not the pedia. Museum-label tone for
   weapons, crime and policing; Knights Templar, Varangian Guard and the like described with respect and dates.
8. AI: units with `UNITAI_SPY` only (Frumentarii, Barid Officers, Secret Service Agents, Case Officers, Verification
   Inspectors) are human-only, as their live clones; say so in Help. Every military unit lists the roles of its clone.
9. `prefers TECH_HZ_X` in `why`: the slot sits on the live fallback in `tech`. If the coordinator adopts the scout
   tech, move the slot there ONLY if its column stays above every `upgrades_from` and below every `upgrades_to`, then
   re-run `build_plan.py`. Affected: Fire Lancers, Fire-Pot Throwers, Thunderclap Trebuchet (FIRE_LANCES), Midwives
   (MIDWIFERY), Veterinary Surgeons (VETERINARY_SCHOOLS), Rocket Troop + Mysore Rocket Corps (WAR_ROCKETS), Swarm
   Builders (SWARM_ROBOTICS), Space Guard Cutter (SPACEPOWER_DOCTRINE), Outer-Planet Expedition Ship
   (CREWED_OUTER_PLANET_EXPEDITIONS), Urinatores (ARTIFICIAL_HARBORS), Bucket Dredger (STEAM_DREDGING), Platform Supply
   Vessel (OFFSHORE_ENGINEERING). New thread techs are not in the live grid yet; nothing else may point at them.

## 2. Per batch

- **UB** (21; Ancient-Medieval): lines are dense here - only real gaps got a slot. Thunderclap Trebuchet, Fire Lancers
  and Fire-Pot Throwers share ALCHEMY x48 with the Ancient Hand Cannon (whose pedia already tells the fire lance's
  history - keep Fire Lancers' text on the soldier's weapon and the Song battles). Epibatai start the marine line
  (UB -> UC -> UD): give each marine the Marine's amphibious free promotion. Midwives: city health (disease), no
  battlefield heal value higher than Medicine Man's.
- **UC** (14; Renaissance-Industrial): Industrial land gaps are few once ships and aircraft (UR) are taken out. Maxim
  Gun Section and Rocket Troop are SIEGE class (clone combat), Petardiers keep the Siege Miners' bombard and
  upgrade to BOTH Sappers and Flame Pioneers. Opera Company -> Vaudeville Troupe (batch UA, has `<Actions>`).
- **UD** (25; Atomic-Information): most slots sit at x101-118, the census's "Information gap". MASH + Forward Surgical
  Team keep the Ambulance's cargo and disease manipulators; FST upgrades to both Medevac Dropship and Medical Lab
  Tech. Combat Controllers = air-strike guidance (Special Forces' pedia already covers counter-terrorism).
- **UE** (18; Nanotech-Stellar, Earth + space): Habitat Defence Corps is the first upgrade of the five body
  garrisons; it must keep CITY_DEFENSE and each body's category. Four MERGE-ONLY edges (no new unit): Plasma Armor ->
  Stealth Armor, Stealth Armor / Droid Tank / Heavy Levitation Tank -> Dreadnought Armor (scan: no source hidden
  earlier). Dropped after the duplicate search: Orion Battleship (= Bombardment Monitor's pedia), kinetic rods (=
  Siege Monitor, Project Thor), Medevac Shuttle (= Rescue Tender, X-38), Customs Cutter (= Police Cutter), sentry
  guns (= Unmanned Machine Gun).
- **UR** (32; Earth ships and aircraft): Directed-Energy Destroyer is a line end (Arsenal Ship would drop its
  interception and escort roles). Missile Cruiser -> Aegis Cruiser was NOT added (would drop missile cargo).
  Missiles (Cruise, Hypersonic Glide) are `DOMAIN_AIR` `UNITCOMBAT_MISSILE` like the Guided Missile clone.
- **UM** (32; world-unique formations): `iMaxGlobalInstances 1` (counts units ever made: a lost formation is gone),
  NO `UnitUpgrades` (the live heroes' convention, e.g. Itzcoatl), strength about 1.3 x and cost about 2 x the clone (Itzcoatl: s16 c900 at x36 against s7-8 c200 peers), one
  thematic `FreePromotions` entry from a live line (e.g. drill / cover / charge). No culture-bonus gate: any civ
  that has the tech may raise the one copy - say "one in the world" in Help. Only formations that no longer exist
  (Scots Greys amalgamated 1971, Desert Rats 1958, Zouaves 1962); no still-serving regiment, no living person.

## 3. Strength and cost bands of live generic combat units (`_work\bands.txt`; cost p25-median-p75 / strength)

Ancient land 120-138-155 / 4-6; Classical 210-225-240 / 6-8; Medieval 268-300-340 / 9-13; Renaissance 390-425-480 /
15-23; Industrial 578-635-720 / 18-30; Atomic land 990-1100-1330 / 34-58, sea 1150-1237-1420 / 35-60, air
1000-1150-1600 / 26-70; Information land 2008-2625-2865 / 80-110, sea ~2300-3000 / 80-110; Nanotech land
3250-3950-4500 / 100-150; Transhuman land 5000-5625-7000 / 100-220, space 4600-4850-6400 / 110-150; Stellar land
9100-9800 / 160-280, space 5500-7800-18000 / 150-225. A gap filler sits between its two line neighbours (the
`strength_note` gives both); never stronger per hammer than the unit it upgrades to (`ENGINE_FACTS_R8_UNITS` 10.2).
(`content\r8\cost_levels_r8.tsv` is on the round-8 grid of 149 columns and no longer matches the live columns.)

## 4. Merge entries (117 edges from 117 live units, 4 of them merge-only; full list `_work\merges.txt`)

UB 24 (Worker, Javelineer, Maceman, Light Swordsman, Axeman, Skirmisher, Arsonist, Rocketeer, Trebuchet, Siege Ram,
Siege Tower, Hunnic Siege Tower, Spy, Vet, Siege Engineer, Patrols, Bandit Rider, Explorer, Bematist, Pack Mule,
Horse Archer, Horse Crossbowman, Hunter, Houndsman); UC 13; UD 27; UE 20 + 4 merge-only; UR 29; UM 0. Every live
source keeps its old targets (lists unite), so it is hidden no earlier than today, except 26 line ends that get
their first target (hidden once the planned unit is trainable there; the planned unit keeps all their roles).

## 5. Unsure / not verified

- The hiding simulation uses tech columns only; bonus, building and civic gates were not modelled (a gated target
  hides its source later or never). Roles come from my classifier (`_work\roles.py`), not from the AI code.
- Duplicate search (`_work\dupcheck.txt`): key words of every slot against the names AND pedia texts of all 2,235
  units (culture units and heroes included) - 5 slots dropped, Pavisiers / Repeating Crossbowmen / Kheshig / Camel
  Corps dropped earlier (Genoan Mercenary, Cho-Ko-Nu, Keshik, Meharists exist). `tools\names_r11.py` on all 142
  Type="name" pairs: exit 0 (near: civic "Corvee Labor", tech "Fire Lances").
- Real-history facts are from memory and need the batch fact check (dates in `why`); weakest: Barid Officers (title),
  Horse Leeches (Jordanus Ruffus date), Urinatores inscription number, Palace Guard (a generic type, no single unit).
- UB 21 / UC 14 / UE 18 fall short of 30: no further gap in those eras that a real unit closes; filler refused.

## 6. Ideas for new promotions and lines (for NA / NB)

1. Testudo (Legionary, Tenth Legion: + defence vs archers and siege). 2. Pilum Volley (first strike, Classical
foot). 3. Shield Wall (Huscarls, Varangians: + defence when stacked, line of 3). 4. Square (Old Guard, line infantry:
+ vs mounted). 5. Countermarch Drill (Maurice of Nassau 1594; gunpowder + withdrawal; the Sword capstone). 6. Condotta
(mercenary contract: + strength, + upkeep; Catalan / White Company / Black Bands). 7. Rules of Ranging (Rogers 1757:
forest and hills double moves, ambush). 8. Desert Navigation (Khabir, camel units: desert double moves). 9. Boarding
Action (Epibatai, Corvus Galley, space marines: + vs ships). 10. Amphibious Doctrine line of 3 (marines, from
Gallipoli 1915 lessons). 11. Horse Care line (vets: mounted heal + 10 / rank; the Saddle thread). 12. Field Surgery
line (medics, MASH: + heal, + adjacent heal). 13. Counter-Battery Fire (artillery: + vs siege). 14. Fire Discipline
(machine guns: + collateral). 15. Air Assault (tiltrotor / paratroops: moves after landing). 16. Close Air Support
(Combat Controllers: + attack of air units on their tile). 17. Electronic Warfare (Information: - enemy interception).
18. Damage Control (Earth ships: heal at sea; check NS's space line first). 19. Replenishment at Sea (naval support:
heal outside port). 20. Point Defence (ships, air defence: + interception). 21. Signals line (radio, encryption: +
withdrawal for the stack). 22. Night Operations (Night Witches, Chindits: + attack, + withdrawal). 23. Battle
Honours (UM formations: + XP gained; the Crown thread's colours). 24. Esprit de Corps (UM: + strength when at full
health). 25. Volunteer Spirit (International Brigades, Lafayette Escadrille, Expedition of the Thousand: + vs a
stronger enemy). 26. Autonomy / Machine Ethics (drones, swarms: no war weariness; give `AIWeightbyUnitCombatTypes`).
27. Vacuum Training (space marines and garrisons: + on airless bodies, `MapCategoryTypes` on the promotion). 28.
Planetary Protection (space medics, inspectors: - disease in space cities).
