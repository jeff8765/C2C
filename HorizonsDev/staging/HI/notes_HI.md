# Batch HI (Industrial) - author notes

20 entries, all rows implemented exactly as assigned (Type, English name, PrereqTech, iCost): 16 World Wonders, 4 ordinary buildings.
Validator: `ERRORS: 0   WARNINGS: 0`.

## What I studied before writing
* All 38 live Industrial World Wonders in `GreatWonders_CIV4BuildingInfos.xml` (read verbatim), plus neighbouring-era
  wonders with the mechanics I needed (Venetian Arsenal, Zheng He, Magellan, East India Company, Bell Rock Lighthouse,
  Brandenburg Gate, Willow Run).
* About 45 ordinary buildings around columns 52-70 (bridges, ports, Drydock, Naval Academy, Firing Range, Gunsmith,
  Ammunition works, Parts Maker, Factory, Hydro Plant, Power Gorge, Sewer System, Water Treatment Plant, Subway Station,
  Public Transportation, Ranger Station, State Park, National Park, Velodrome, Bicycle Shop, Press Agency, News Stand,
  Marine Biology Lab, Aquarium, Art Gallery, Artist Colony, Photography and Animation Studio, Construction Firm ...).
* The game's own help strings (`BuildingHelp_CIV4GameText.xml`) to confirm what the trade-route, war-weariness,
  birth-rate, power and river-tile tags display.

## Design in one line each
| building | the one reason to build it | gates |
|---|---|---|
| Nobel Foundation | +15 percent Great People birth rate in all cities (plus research 8, culture 6, -10 percent war weariness everywhere) | University, pop 7 |
| Springfield Armory | gunpowder units +3 XP, +15 percent military production | steel wares, Gunsmith / Ammunition works, pop 7; obsolete Military Robotics |
| Sperry Gyroscope Works | ships +3 XP and aircraft +3 XP | power, Factory, pop 7 |
| Le Bateau-Lavoir | 2 free artists, +10 percent culture | Artist Colony or Art Gallery, pop 7 |
| Suez Canal | +1 trade route and +50 percent foreign trade-route yield in the city, +8 gold | coast, a port, pop 7, no Panama Canal in the city |
| Panama Canal | +1 trade route in every coastal city | coast, a port, cement + iron/steel wares, pop 7, no Suez Canal in the city |
| Brooklyn Bridge | +12 commerce, +1 trade route, +10 percent production with steel wares | river, steel wares, an ordinary bridge, pop 7; obsolete Teleportation |
| London Underground | happiness worth 15 percent of population, +10 percent commerce, -25 air pollution | pop 13, power, Subway Station; obsolete Teleportation |
| Yellowstone | +2 happy, +2 health, tourism 12, +1 happy from every State Park | Ranger Station, forest near the city |
| Challenger Expedition | +10 research, 2 scientist slots, +3 research on every Marine Biology Lab | coast, Marine Biology Lab; obsolete Deep Sea Exploration |
| Bazalgette's Sewers | health worth 15 percent of population, disease -25, water pollution -50, +1 health in all cities | pop 13, Sewer System, bricks |
| SS Great Britain | ships +10 percent production and +3 XP, +50 percent trade-route yield | coast, Shipyard / Drydock, iron or steel wares; obsolete Logistics |
| Tour de France | +1 happy in all cities on the continent, +2 gold per Bicycle Shop, +2 culture per Velodrome, tourism 10 | 3 Velodromes in the empire and one in the city |
| Fleet Street | +20 percent espionage, +6 culture / +6 espionage, +2 / +2 on every Press Agency, education 12 | Press Agency, pop 7; obsolete Computer Networks |
| Maudslay's Workshop | +25 percent production, 2 free engineers | Foundry, iron or steel wares, pop 7; obsolete 3D Printing |
| Hoover Dam | provides power, +25 production, +1 food on river tiles | river, Factory + Power Lines, cement + iron/steel wares |
| Blasting Works | +10 percent production; -1 health, flammability +25 | chemicals; Trading Post / Shopping District / Factory; obsolete Nanomining |
| Small Arms Proving Range | gunpowder units +2 XP, +5 percent military production | firearms or ammunition, Firing Range; obsolete Weaponized Lasers |
| Navigation Instrument Works | ships +1 XP, aircraft +1 XP, +2 gold | glassware, copper or steel wares; obsolete Military Robotics |
| Avant-Garde Salon | +4 culture, 1 artist slot | Art Gallery (no obsolescence, like Art Gallery / Artist Colony) |

Suez vs Panama: Suez is a local foreign-trade and gold wonder with a Great Merchant flavour; Panama is an empire-wide
coastal trade-route wonder with a Great Engineer flavour and heavier material gates. They exclude each other in one
city (`PrereqNotInCityBuildings`, the Pearl Harbor / Scapa Flow pattern; both are in this batch).
Hoover Dam vs the live Three Gorges Dam (same tech): Three Gorges powers a whole continent through its effect
building; Hoover is local power + production + irrigated river tiles.

## Decisions worth knowing
* Resource, power and population requirements are re-checked by the game after construction (messages
  `CITY_REMOVED_BUILDINGS_RESOURCES / _POWER / _POPULATION`: the building shuts down), so I only used `Bonus` gates on
  staples that never disappear (steel wares, cement, bricks, iron wares) and dropped the tempting ones (bicycles,
  parts, newspapers). The two pop-13 wonders shut down if their city shrinks below 13, as Gateway Arch and Sydney Opera
  House do. Where a required building has a replacement line I listed the successors in `PrereqOrBuildings` the way
  core does (Golden Gate, Orient Express, Ellis Island), or gave the wonder an `ObsoleteTech` no later than the point
  where the line is replaced.
* `ObsoleteTech` follows core habits: voyages, military and industrial-process wonders obsolete, monuments and
  institutions do not. SS Great Britain picks up exactly where Venetian Arsenal and Zheng He obsolete (Screw Propeller).
* GP points 2 everywhere (the era's norm). Culture and tourism sit inside the live Industrial range (both 2-15), mostly
  at or below the medians of 6; the highest are Yellowstone tourism 12 and Tour de France tourism 10 (deliberate: they
  are the tourism wonders; Disneyland has 15).
* No `bTeamShare` (29 percent of live Industrial wonders have it), no `iDCMAirbombMission` on the ordinary buildings
  (I could not establish what its values mean, so I left it out), no `<Help>`.

## Things I am not sure about
1. `iHappinessPercentPerPopulation` / `iHealthPercentPerPopulation`: I read them as "happiness / health equal to N
   percent of city population" from the live users (Globe Theatre, Sydney Opera House, Disneyland = 20; Sewer System =
   15; Public Transportation = 10) and the matching civic help string. No DLL source to confirm the rounding.
2. `PrereqOrFeature` (Yellowstone) is declared in the building schema but, like `PrereqOrTerrain`, is missing from the
   BuildingInfo content list. 178 live buildings use it (9 times in the core World Wonder file), so the loader accepts
   it. I take it to be satisfied by the feature anywhere in the city vicinity, not on the city tile (core gates on sea
   ice and caves, which no city tile can have).
2b. Whether a required building in the city is re-checked after construction is not confirmed (only resources, power,
   population, civics and wartime have shut-down messages). I handled it defensively as described above.
3. `PrereqAmountBuildings` is scaled by map size in C2C, so "3 Velodromes" for the Tour de France may be more on big
   maps (same as Kentucky Derby's 3 race tracks).
4. `RiverPlotYieldChanges` (Hoover Dam) is live only on ordinary buildings and one National Wonder so far; this is its
   first use on a World Wonder.
5. `<Strategy>` is in the schema but among loaded content only the earlier add-on modules use it; core buildings do not.
6. Hoover Dam can stand in the same city as Three Gorges Dam (I cannot make the exclusion symmetric without editing core).
7. Great Spy points for Fleet Street and Great Scientist points for Yellowstone are judgment calls.
8. Sperry Gyroscope Works has no coast requirement (it is a factory); inland it only helps aircraft. The strategy text says so.
9. Civilopedia: every date and figure is one I am confident of; the one hedged detail is Le Bateau-Lavoir's single
   water tap ("are said to have"). Names are transliterated to ASCII (Anschutz-Kaempfe, Le Boulenge, Salon des Refuses,
   Champs-Elysees).
