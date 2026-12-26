# Batch OP - power beaming and orbital exports: notes

3 manufactured bonuses (`BONUS_HZ_*`) + 13 ordinary buildings (`BUILDING_HZ_*`): 3 producers in orbital cities, 6 receivers /
terminals on the worlds, 4 consumers. No wonders (no MovieDefineTag, no splash requests). No existing file is patched.

## The resource web

| Resource (trade tech = reveal tech) | Made by (orbital cities) | Landed / received by | Used by |
|---|---|---|---|
| Beamed Power (WIRELESS_ELECTRICITY x105) | Phased-Array Power Transmitter (CISLUNAR + SOLAR_SYSTEM, x105; needs a solar array in the city) | Rectenna Farm (Earth, x105), Lunar Night Rectenna (Luna, x105), Dust-Storm Rectenna (Mars, x105), Titan Relay Rectenna (Titan, x115) - each needs 1 transmitter in the empire (`bForceNoPrereqScaling`) and supplies the bonus in its own city | Beamed Power Mains (Earth, x108, `Bonus` = required, continuous; per-citizen production); Prefabricated Dome Quarter (Luna / Mars, +1 happiness with it) |
| Orbital Harvest (EXTRATERRESTRIAL_AGRICULTURE x122), bonus +1 health | Perpetual Harvest Decks (CISLUNAR + SOLAR_SYSTEM, x122; needs Photosynthetic Bay Farms + an OH hull from Cylinder Archipelago on) | Orbital Harvest Downport (Earth, x122; Commercial Spaceport; RS terminal pattern); Colony Provision Depot (Luna, Mars, Venus, Titan, x122; 1 Decks in the empire, no scaling) | Orbital Produce Market (Earth, x123, `Bonus` = required, continuous); the bonus itself gives +1 health in every city that has it (Earth via the downport, colonies via the depot) |
| Habitat Modules (MEGASTRUCTURE_ENGINEERING x113) | Habitat Module Works (CISLUNAR + SOLAR_SYSTEM, x113; needs a truss / assembly yard in the city) | - (consumed in orbit; the surface consumer stands in for its own landing, see below) | Modular Hull Outfitting Dock (orbital, x114, `Bonus` = required, continuous; +25 percent production on the six OH hulls); Prefabricated Dome Quarter (Luna / Mars, x114; needs 1 Module Works in the empire) |

No chain is circular: no producer needs any of the three goods. Producers need ordinary live buildings only.

## Buildings

| Building | Where | Tech | Cost | Effect | Needs |
|---|---|---|---|---|---|
| Phased-Array Power Transmitter | orbital (both) | WIRELESS_ELECTRICITY x105 | 4855 | +15 gold; Beamed Power x1; `GlobalBuildingExtraCommerces` +1 gold on every Rectenna Farm, Lunar Night, Dust-Storm and Titan Relay Rectenna the player owns (per transmitter) | Cislunar Solar Array or one of the three Deep Space Solar Arrays in the city (OR) |
| Rectenna Farm | Earth | WIRELESS_ELECTRICITY x105 | 3975 (table) | `bPower`; +25 production; air pollution -5/turn; Beamed Power x1 | Power Lines in city; 1 Transmitter in empire (no scaling) |
| Lunar Night Rectenna | Luna | WIRELESS_ELECTRICITY x105 | 4755 | `bPower`; +10 percent production; +1 health; Beamed Power x1 | Lunar Base core; 1 Transmitter (no scaling) |
| Dust-Storm Rectenna | Mars | WIRELESS_ELECTRICITY x105 | 4755 | `bPower`; +8 food, +6 production; Beamed Power x1 | Martian core; 1 Transmitter (no scaling) |
| Titan Relay Rectenna | Titan | ABYSS_COLONIZATION x115 | 6455 | +15 production; health = 5 percent of population; Beamed Power x1 | Titan Base core; 1 Transmitter (no scaling) |
| Beamed Power Mains | Earth | ELECTROMAGNETIC_VOLTAGE x108 | 4485 (table) | `YieldPerPopChanges` production 50 (+0.5 per citizen, about +60..75 in a 120-150 city) | Beamed Power (continuous); Power Lines in city |
| Perpetual Harvest Decks | orbital (both) | EXTRATERRESTRIAL_AGRICULTURE x122 | 8655 | +15 food; Orbital Harvest x1 | Photosynthetic Bay Farms in city; OH Cylinder Archipelago / Habitat Constellation / Habitat Belt / Sunward Habitat Shell in city (OR) |
| Orbital Harvest Downport | Earth | EXTRATERRESTRIAL_AGRICULTURE x122 | 7805 (table) | +8 gold; Orbital Harvest x1 | Commercial Spaceport; `bPrereqPower`; Decks x1 in empire (scales, RS convention) |
| Colony Provision Depot | Luna, Mars, Venus, Titan | EXTRATERRESTRIAL_AGRICULTURE x122 | 8555 | +12 food; Orbital Harvest x1 | Decks x1 in empire (no scaling) |
| Orbital Produce Market | Earth | GALACTIC_LIFESTYLE x123 | 8105 (table) | +10 food, +2 health, +1 health with Cultured Meat (RS) | Orbital Harvest (continuous) |
| Habitat Module Works | orbital (both) | MEGASTRUCTURE_ENGINEERING x113 | 6255 | +12 production, +10 gold; Habitat Modules x1 | FB4 Cislunar Truss Yards / FB9 Truss Spar Swarm / FB8 Self-Assembling Truss Yard / FB8 Assembly Slip in city (OR) |
| Modular Hull Outfitting Dock | orbital (both) | EVOLVED_CONSTRUCTION x114 | 6455 | +25 percent production on each of the six OH hull buildings (city-local `BuildingProductionModifiers`) | Habitat Modules (continuous) |
| Prefabricated Dome Quarter | Luna, Mars | EVOLVED_CONSTRUCTION x114 | 6555 | +3 happiness, +1 health, +1 happiness with Beamed Power | Module Works x1 in empire (no scaling) |

Space buildings: `iHurryCostModifier` 10000, ratings 1/1/1/1, `iConquestProb` 66, iAsset 6-8, costs end in 55 within the
Nanotech / Transhuman / Stellar bands of ROUND3_GUIDE. Earth buildings: costs from the validator table, `iHurryCostModifier` 100.

## Design decisions

- **Receivers instead of trust in trade.** As in RS, it is unproven whether a bonus made in an orbital city reaches cities
  on other bodies through the plot-group network. So every body gets its own receiver that supplies the good locally and
  only needs a producer *somewhere in the empire* (`PrereqAmountBuildings`, empire-wide count, works across bodies).
  The rectennas and the Colony Provision Depot use `bForceNoPrereqScaling` 1 (checked in `CvPlayer::getBuildingPrereqBuilding`:
  with the flag the count is neither world-size scaled nor multiplied by copies already owned), so one transmitter / one
  Decks serves every city. The Orbital Harvest Downport follows RS's terminal convention instead (no flag: the n-th downport
  needs n Decks, world-size scaled) because one downport already spreads the good across Earth's trade network.
- **`PrereqAmountBuildings` is construction-only**: losing the last transmitter does not switch existing rectennas off; they
  keep supplying Beamed Power. Accepted (power already "delivered" is a fair abstraction); a reviewer may prefer otherwise.
- **Continuous gates** (switch off when the good is gone; each strategy text says so): Beamed Power Mains, Orbital Produce
  Market, Modular Hull Outfitting Dock. No permanent building is gated on a good that is supposed to vanish.
- **Rectenna Farm vs live power plants**: live Earth plants are `bPower` + flat production + negative gold + an air pollution
  source of +5..+20 and flammability (fossil / biomass) or no pollution (fusion; but fusion plants give +200..+400 production
  and +35..+60 percent). `PowerYieldModifiers` is NOT a plant tag in this mod (15 live uses, all on consumers such as
  factories: "+X percent with power"), so the rectenna does not carry it. Power needs nothing else in the DLL
  (`CvCity::isPower` = power count > 0 or area clean power); `BUILDING_POWER_LINES` is only the content convention, kept
  as an in-city prerequisite (never obsolete, never replaced). The rectenna gives +25 production, and it is the only power
  source with negative air pollution, hence "cleaner than any plant on the ground".
- **The energy dividend scales with the swarm** (coordinator pre-review): each transmitter carries `GlobalBuildingExtraCommerces`
  +1 gold on each of the four rectenna Types (live shape: P2K entries such as the one on BUILDING_CAPTURED_ASTEROID). Per the
  coordinator's DLL check, `CvCity::processBuilding` applies it through `CvPlayer::changeBuildingCommerceChange` once per
  transmitter copy, so N transmitters and M rectennas give N x M gold a turn (30 x 60 = 1,800): the power bill of the planets
  paid to orbit. It is player-wide by design. Only the player's own buildings count.
- **Per-citizen tags** (ROUND3_GUIDE): Beamed Power Mains `YieldPerPopChanges` production 50 (flat, not multiplied by
  modifiers); Titan Relay Rectenna `iHealthPercentPerPopulation` 5 (the lowest live value; +10..14 health in a 200-280
  colony; the Titan core itself grants +15..+130 health through tech).
- **Habitat Modules on the surface**: the Prefabricated Dome Quarter does not require the bonus (it could never have it on
  Luna/Mars without a landing building); it needs a Module Works in the empire instead, which reads as "modules shipped
  down". This kept the batch at 13 buildings rather than adding a module terminal on each body.
- **Orbital Harvest** trades at x122 (Extraterrestrial Agriculture) rather than x115, because the brief ties the producer to
  the OH Cylinder Archipelago (x119); a trade tech before the first producer would leave the good empty for seven columns.
- Existing live content built on, not duplicated: FB9 Power Beaming Relay (cislunar, gold only) and the P2K Energy Beam
  Network / Dyson-Harrop Satellite (production in the city itself) do not create a resource; the transmitter is the
  export job. FB8 Orbital Hydroponic Rings / Photosynthetic Bay Farms feed the city; the Decks need the Bay Farms and turn
  the surplus into a trade good. FB truss yards are the Module Works' prerequisites.

## Uncertainties / for the reviewer

1. **OH references** (expected validator errors until the coordinator's OH batch is staged; 10 errors):
   `BUILDING_HZ_CYLINDER_ARCHIPELAGO`, `_HABITAT_CONSTELLATION`, `_HABITAT_BELT`, `_SUNWARD_HABITAT_SHELL` in the Decks'
   `PrereqOrBuildings`; those four plus `BUILDING_HZ_BERNAL_SPHERE` and `_STANFORD_TORUS` in the Outfitting Dock's
   `BuildingProductionModifiers`. I listed every hull from the Archipelago on in the Decks' OR list so the Decks stay
   buildable whether or not OH makes later hulls *replace* earlier ones (an in-city prerequisite must be ACTIVE).
2. **Cross-batch bonus**: Orbital Produce Market uses `BONUS_HZ_CULTURED_MEAT` (RS, installed round 1) in
   `BonusHealthChanges`. Batch-only validation reports it as unknown (the refs predate the install); the whole-tree run
   resolves it. Remove that one block if the coordinator prefers no cross-batch links.
3. **Resource sharing across bodies** (same open question as RS): if orbital cities and planets do share bonuses through
   the trade network, the receivers become redundant suppliers but still give their local benefits; nothing breaks.
   Whether two orbital cities share a bonus is equally unproven, which is why the Outfitting Dock's strategy text points
   to building it where the Module Works is.
4. **Tech ordering not guaranteed**: Asteroid Extraction (x119, the Archipelago) is not an ancestor of Extraterrestrial
   Agriculture, and Deep Space Colonies (x111, deep-space cities and their solar arrays) is not an ancestor of Megastructure
   Engineering; the producers simply wait for both. All other prerequisite links were checked with the RS tech DAG
   (`WIRELESS_ELECTRICITY` before `ABYSS_COLONIZATION` and `ELECTROMAGNETIC_VOLTAGE`; `MEGASTRUCTURE_ENGINEERING` before
   `EVOLVED_CONSTRUCTION`; `EXTRATERRESTRIAL_AGRICULTURE` before `GALACTIC_LIFESTYLE`; `ARTIFICIAL_PHOTOSYNTHESIS` before
   `EXTRATERRESTRIAL_AGRICULTURE`; `LUNAR_COLONIZATION` before `WIRELESS_ELECTRICITY`). Mars colonies (Planetary
   Colonization x102) are not guaranteed before Wireless Electricity either, which does not matter.
5. **Before x111** only cislunar habitats can build the transmitter (deep-space cities and their arrays arrive with Deep
   Space Colonies). Oort-cloud cities are covered by the Transneptunian array; `BUILDING_OORT_CLOUD_SOLAR_ARRAY` is not in the
   OR list.
6. **Magnitudes**: +25 percent hull production is above the usual live `BuildingProductionModifiers` value (10) but it is
   the building's single job and applies to six expensive megastructures in one city; 20 would be the cautious choice.
   The Rectenna Farm's -5 air pollution is a judgement call (a rectenna removes no smoke; the number models dirty plants
   being run less).
7. Pedia facts I am confident of but could not re-check against a source here: Goldstone 1975 "more than 30 kW over about
   a mile" (published figure 30-34 kW at 1.54 km); Brown's rectenna efficiency "well over 80 percent"; the 1979 reference
   rectenna "about ten by thirteen kilometres"; Titan surface sunlight "about a tenth of a percent" of Earth's.

## Validator (after the pre-review changes)

- `python HZ\tools\hz_validate.py HZ\staging\OP`: ERRORS 11, WARNINGS 0 - 10 are the OH references above and 1 is the RS
  Cultured Meat reference. All 11 resolve in the whole-tree run.
- `python HZ\tools\hz_validate.py HZ\staging` (all round-3 batches staged): 306 new buildings, ERRORS 0, WARNINGS 2 (LD's
  accepted leader / great-person name notes). No name clashes.
