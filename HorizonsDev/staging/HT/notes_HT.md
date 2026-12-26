# Batch HT (Atomic era, tech columns 72-84) - author notes

Files: `Modules\Horizons\Horizons_HT_CIV4BuildingInfos.xml` (5 ordinary buildings, then 14 World Wonders) and
`XML\GameText\Modules\Horizons\Horizons_HT_CIV4GameText.xml` (57 keys). Validator: `ERRORS: 0   WARNINGS: 0`.
`_work\gen.py` regenerates both XML files from one table; the XML is the deliverable, the script is only a convenience.

## Assignment change picked up
The HT row `BUILDING_HZ_APOLLO_PROGRAM / Apollo Program` was replaced in `assignments_costed.tsv` by
`BUILDING_HZ_VEHICLE_ASSEMBLY_BUILDING / Vehicle Assembly Building` (same tech and cost) after the name clash with the
live PROJECT "Apollo Program" was found. The batch implements the new row; nothing named Apollo remains.

## What each building does (one clear reason each)
| building | gates | effect |
|---|---|---|
| Zeppelin Works of Friedrichshafen | pop 7, any water (lake counts), Factory, Hydrogen | +1 trade route and +25 percent trade route yield (first airline); Airship +10 percent; 2 engineer slots; flammability +20 |
| Cradle of Naval Aviation | pop 7, sea coast, Naval Academy, Aircraft | +3 XP air and +2 XP sea units; Seaplane / carriers +10 percent; Great Admiral points |
| Keroman Submarine Base | pop 7, sea coast, Submarine Pen (HT), Cement + Steel Wares | submarines +4 XP and +10 percent each; naval heal +10; -25 percent air damage; obsolete at Fusion (same as Pearl Harbor / Scapa Flow) |
| SOSUS Listening Network | sea coast, power, Hydrophone Station (HT) in city and 3 in the empire | +12 espionage, +3 espionage on every Hydrophone Station, free Sonar promotion for ships built here |
| Bletchley Park | pop 7, power, Cryptology Center | -10 gold, +8 research, +15 espionage, +25 percent espionage, free spy and scientist |
| Kitty Hawk | pop 3, Bicycle Shop (or its replacement) | +10 research, +7 more at each of Aviation / Advanced Aviation / Jet Propulsion / Supersonic Flight; 2 free engineers |
| Mount Wilson Observatory | pop 7, Observatory, a peak in the city radius | -10 gold, +16 research, +2 research on every Observatory, 2 scientist slots; disabled by Blackened Skies pollution |
| Bretton Woods | pop 7, Hotel, 4 Banks | +1 trade route in every city; +8 gold, 2 merchant slots |
| Haber-Bosch Works | pop 7, power, Factory, Fertilizer Plant (or its replacement), Hydrogen | +5 percent food in every city; -2 health, air / water pollution, flammability |
| Chain Home | sea coast, power, Radar Station, Steel Wares | free Radar Station in every city |
| Arecibo Observatory | pop 7, power, hill or peak, Laboratory, Aluminum Wares | +12 research, +8 more at each of Planetary Exploration / Exoplanet Discovery / Asteroid Belt Probes; 2 scientist slots |
| Vehicle Assembly Building | power, Launch Site in city, Steel Wares | Satellite / Lunar Rover / Space Shuttle / Planet Probe / Solar Sail worker +10 percent, spaceship parts +25 percent, 3 engineer slots, +6 research +4 culture |
| Homebrew Computer Club | pop 7, power, Electronics Store (or its replacement), Microchips | provides the Computers resource; +5 gold +10 research; free engineer |
| Guide Michelin | pop 7, City Bistro (or its replacement), Tires | +1 happy and +2 gold on every City Bistro / Universal Restaurant, +2 gold on every Hotel; +6 culture, tourism |
| Seaplane Base | coast, a port building, Aircraft | +2 air unit capacity, Seaplane +10 percent; obsolete at Hypersonic Flight (same as the live Airport) |
| Airship Mooring Mast | Steel Wares + Hydrogen | +5 percent trade route yield, Airship +10 percent; obsolete at Hypersonic Flight |
| Submarine Pen | coast, Drydock or Naval Yard, Cement + Steel Wares | submarines +2 XP, -10 percent air damage |
| Hydrophone Station | coast, power, Harbormaster's Office, Copper Wires or Fiber Optic Cables | +3 espionage, -2 gold, +4 espionage defence |
| Tabulating Bureau | power, Modern Offices, Punch Cards | -5 percent maintenance, +2 research; obsolete at Digitization |

## Design decisions
* **In-batch references** (the guide allows them): Keroman needs `BUILDING_HZ_SUBMARINE_PEN`; SOSUS needs and boosts
  `BUILDING_HZ_HYDROPHONE_STATION`. The ordinary buildings are listed first in the file. If either ordinary building is
  ever cut, re-gate Keroman on `PrereqOrBuildings` DRYDOCK / NAVAL_YARD and SOSUS on COAST_GUARD_STATION.
* **Prerequisites that get replaced later** are written as OR-lists with their live replacement (Bicycle Shop /
  Manufacturing District, Fertilizer Plant / Materials Conglomerate, Electronics Store / Hypermarket, City Bistro /
  Universal Restaurant, the port chain). The DLL disables a replaced building, so a plain in-city requirement on it would
  lock late builders out.
* **Unit production bonuses are 10 percent per unit** because every live `UnitProductionModifiers` entry in the mod is 10.
* **Mount Wilson** carries `ReplacementBuildings` POLLUTION_BLACKENED_SKIES exactly like the live Observatory,
  Planetarium and the optical telescope wonders (European Extremely Large Telescope, Sloan, Rudolphine).
  Arecibo, a radio telescope, deliberately does not.
* **Chain Home** follows the Maginot Line pattern (one free defensive building, Great Engineer points, nothing else).
* **Vehicle Assembly Building** lists exactly the five units that need `BUILDING_EFFECT_LAUNCH_SITE`.
* All 14 wonders: `iConquestProb` 100, `bNukeImmune` 1, `iHurryCostModifier` 100, `fVisibilityPriority` 1, no `ObsoleteTech`
  except Keroman.
* Ordinary building lifetimes: shortest live Atomic lifetimes are about 11 columns (Artillery Battery, Flak Tower), so
  nothing here obsoletes sooner than 15 columns after it unlocks.

## Checked against the DLL source (`S\dllsrc`)
`FreeBuilding` (every city of the owner that passes the location test), `iGlobalTradeRoutes`, `GlobalYieldModifiers`,
`BuildingHappinessChanges`, `GlobalBuildingExtraCommerces` are player-wide; `iTradeRoutes`, `iTradeRouteModifier`,
`UnitProductionModifiers`, `UnitCombatFreeExperiences` (main and sub combat types), `DomainFreeExperiences`,
`HealUnitCombatTypes`, `iAirModifier`, `iAirUnitCapacity`, `iEspionageDefense`, `iMaintenanceModifier`,
`iSpaceProductionModifier` (spaceship projects only), `TechCommerceChanges`, `ExtraFreeBonuses`, `FreePromoTypes` are
city-local. `Bonus` is an AND requirement, `PrereqBonuses` an OR list; `bWater` without `iMinAreaSize` accepts a lake.
All building / unit lists are read with delayed resolution, so forward references are safe.

## Things I am not sure of
* **`GlobalYieldModifiers`** (Haber-Bosch, +5 percent food everywhere) has only four live users, all National Wonders or
  achievements (values 4-10). I sized it like the World Trade Center / Silicon Valley global 5 percent. If it proves too
  strong, 4 matches the Agricultural achievement.
* **`iGlobalTradeRoutes` 1** (Bretton Woods): live values are 1 on older wonders and 2-3 on far-future ones; no Atomic
  wonder uses it.
* **`UNITCOMBAT_SUBMARINE`** in `UnitCombatFreeExperiences` and **`PROMOTION_SONAR`** in `FreePromoTypes` are valid
  identifiers that no live building uses yet (both tags are common). Sonar needs TECH_SONAR, which is the wonder's own tech.
* **`UNIT_GREAT_ADMIRAL`** as `GreatPeopleUnitType`: only precedent is the Imperial Naval Academy group wonder.
* **`iSpaceProductionModifier`** only speeds bSpaceship projects; if the space-race victory is off in a game it does nothing.
* The four `iCost*Modifier` tags are not read by the DLL (it looks for `CostSizeModifier` etc. without the `i`), so they are
  decoration; included because the guide and the core files have them.
* `CommerceChangeDoubleTimes` 1000 on four wonders mirrors core but will rarely trigger this late in the calendar.
* Mount Wilson's peak requirement and Kitty Hawk's Bicycle Shop (needs Rubber) are stricter than usual; drop either if
  the wonders prove unbuildable for the AI.
* Deviations from the suggested mechanics: Kitty Hawk gives no air experience (the Cradle of Naval Aviation does); Bretton
  Woods has no inflation effect because no live building uses such a tag.
* History: the SOSUS text names Project Caesar and the 1954 stations; the Tabulating Bureau text gives 26 million Social
  Security records; Pensacola "about a thousand" aviators by 1918. These are from memory of standard accounts, not
  re-checked against a source in this session.
