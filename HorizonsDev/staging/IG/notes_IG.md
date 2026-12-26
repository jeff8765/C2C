# Horizons batch IG - "Ice Giants": Uranus and Neptune systems

24 new buildings: 20 ordinary, 2 National Wonders, 2 World Wonders. New files only; nothing existing is edited.

| file | content |
|---|---|
| `Modules\Horizons\Horizons_IG_CIV4BuildingInfos.xml` | 24 `BUILDING_HZ_*` entries |
| `XML\GameText\Modules\Horizons\Horizons_IG_CIV4GameText.xml` | 72 keys (name, `_PEDIA`, `_STRATEGY`) |
| `art_IG.tsv` | 24 lines, 6 tab-separated fields, no header |
| `_work\gen_ig.py` | the generator: all three files come from its one data table (`python gen_ig.py`), so edit there, not by hand |
| `_work\check_ig.py`, `_work\cross_check.py` | my own review checks (prerequisite chains, FB envelope, collisions with other batches) |

Validator (`python tools\hz_validate.py staging\IG`), final run:

```
files: 2  (BuildingInfo x1, TEXT x1)
new buildings: 24 (WW 2, NW 2, regular 20); events: 0; triggers: 0; text keys: 72
ERRORS: 0   WARNINGS: 0
```

## The buildings

Era names: Nanotech = `C2C_ERA_NANOTECH`, Transhuman = `C2C_ERA_TRANSHUMAN`, Stellar = `C2C_ERA_GALACTIC`.
Every entry also requires `BUILDING_SPACE_COLONY_DEEP_SPACE` in the city; the last column lists anything beyond that.

| # | name | class | body | terrain gate | tech (grid x) | era | cost | role | effect | also requires |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Methanotroph Protein Vats | regular | Uranus | TERRAIN_URANUS | DESIGNER_MICROBIOLOGY (109) | Nanotech | 5255 | food | +18 food, +2 health | - |
| 2 | Reconnection Observatory | regular | Uranus | TERRAIN_URANUS | HYPERMAGNETICS (112) | Transhuman | 6555 | research | +30 research, +15% research, 2 scientist slots | - |
| 3 | Tropopause Superconductor Loop | regular | Uranus | TERRAIN_URANUS | THERMAL_NEGATION (118) | Transhuman | 7455 | upkeep / commerce | -20% maintenance, +15 gold, +20 research | - |
| 4 | Ring Shepherd Station | regular | Uranus | TERRAIN_URANUS | ASTEROID_EXTRACTION (119) | Transhuman | 7155 | production | +25 production, +15 gold, +2 health | - |
| 5 | Deuterium Fractionation Tower | regular | Uranus | TERRAIN_URANUS | FUSION_SPACECRAFT (126) | Stellar | 12955 | commerce | +40 gold, +15% gold, +1 trade route | FB5_HELIUM_THREE_SCOOP |
| 6 | Oberon Crater-Floor Depot | regular | Uranian moon | TERRAIN_UMBRIEL | LUNAR_TRADE (109) | Nanotech | 4955 | trade / logistics | +1 trade route, -10% maintenance, +12 production, +20 gold | - |
| 7 | Umbriel Carbon Works | regular | Uranian moon | TERRAIN_UMBRIEL | NANOMINING (115) | Transhuman | 6955 | production | +30 production, +10% production, +15 gold, 1 Nanotubes | UMBRIEL_COLONY |
| 8 | Messina Chasmata Redoubt | regular | Uranian moon | TERRAIN_UMBRIEL | ADVANCED_SHIELDING (117) | Transhuman | 7255 | defence | +35% defence, +30% bombard defence, -25% nuke damage | - |
| 9 | Ariel Chasma Canopy | regular | Uranian moon | TERRAIN_UMBRIEL | PARATERRAFORMING (124) | Stellar | 12255 | happiness / health | +3 happiness, +3 health, +15 food, +15 culture | - |
| 10 | Miranda Corona Institute | regular | Uranian moon | TERRAIN_UMBRIEL | GEOSCULPTING (124) | Stellar | 12455 | research | +50 research, +15% research, 2 engineer slots, +2 great engineer points | - |
| 11 | The Winter Soletta | NW | Uranus | TERRAIN_URANUS | ORBITAL_MEGASTRUCTURES (115) | Transhuman | 22755 | growth (National Wonder) | +20 food, +3 health, +3 happiness, +20 culture, +1 health in all cities | FB5_CLOUD_DECK_HABITAT |
| 12 | The Globe of Miranda | WW | Uranian moon | TERRAIN_UMBRIEL | CULTURAL_EVOLUTION (127) | Stellar | 35255 | culture (World Wonder) | +60 culture, +20% culture, 2 artist slots, +4 great artist points, +15 tourism, +2 happiness in all cities | UMBRIEL_COLONY |
| 13 | Shearwater Glider Roost | regular | Neptune | TERRAIN_NEPTUNE | LEVITATION (108) | Nanotech | 4755 | trade | +1 trade route, -10% maintenance, +15 gold | - |
| 14 | Neptunian Diamond Works | regular | Neptune | TERRAIN_NEPTUNE | SUPERCHARGED_CRYSTALLOGRAPHY (109) | Nanotech | 5455 | production / commerce | +20 production, +25 gold, 1 Synthetic Diamond | - |
| 15 | Kuiper Chandlery | regular | Neptune | TERRAIN_NEPTUNE | KUIPER_BELT_EXPLORATION (112) | Transhuman | 6355 | commerce | +30 gold, +10% gold, +15% trade route yield | - |
| 16 | Dark Vortex Sonde Fleet | regular | Neptune | TERRAIN_NEPTUNE | SMART_DUST (113) | Transhuman | 6755 | research | +60 research, 1 scientist slot | - |
| 17 | Adams Arc Conservancy | regular | Neptune | TERRAIN_NEPTUNE | GRAVITY_CONTROL (131) | Stellar | 13455 | culture | +35 culture, +3 happiness, 1 artist slot, +15 tourism | - |
| 18 | Triton Cryostasis Vaults | regular | Triton | TERRAIN_TRITON | CRYONICS (113) | Transhuman | 6455 | health | +4 health, 2 doctor slots, -20 disease | TRITON_COLONY |
| 19 | Pharos Crater Beacon | regular | Triton | TERRAIN_TRITON | PHOTONIC_SATELLITES (117) | Transhuman | 7055 | trade | +20% trade route yield, +1 trade route, +20 gold, +1 sight | - |
| 20 | Nereid Picket Station | regular | Triton | TERRAIN_TRITON | PLANETARY_DEFENSES (119) | Transhuman | 7355 | defence / early warning | +25% defence, +20% bombard defence, +10% espionage defence, +2 sight, +15 espionage | - |
| 21 | Cantaloupe Terrain Farms | regular | Triton | TERRAIN_TRITON | EXTRATERRESTRIAL_AGRICULTURE (122) | Transhuman | 7655 | food | +25 food, +2 health | FB5_NITROGEN_GEYSER_STATION |
| 22 | Triton Plume Terraces | regular | Triton | TERRAIN_TRITON | COSMIC_PERSPECTIVE (128) | Stellar | 12855 | happiness / culture | +4 happiness, +30 culture, +15 gold, +12 tourism | FB5_NITROGEN_GEYSER_STATION |
| 23 | Le Verrier Institute | NW | Neptune | TERRAIN_NEPTUNE | ASTROGATION_CONSTELLATION (114) | Transhuman | 22255 | research (National Wonder) | +50 research, +15% research, 2 scientist slots, +3 great scientist points | - |
| 24 | The Kuiper Gate | WW | Neptune | TERRAIN_NEPTUNE | PLANET_SCOUTING (130) | Stellar | 37255 | trade (World Wonder) | +2 trade routes, +1 trade route in all cities, +25% trade route yield, +2 health in all cities, +50 gold, +30 culture | HZ_KUIPER_CHANDLERY |

Spread: ordinary buildings 4 Nanotech (x108-109) / 11 Transhuman / 5 Stellar; both National Wonders Transhuman, both World
Wonders Stellar. Gates: Uranus 5 + NW, Uranian moons 5 + WW, Neptune 5 + NW + WW, Triton 5.

Roles covered: food (1, 21, NW 11), health (18; also 4, 9), happiness (9, 17, 22), research (2, 10, 16, NW 23),
culture (17, 22, WW 12), commerce (3, 5, 15), production (4, 7, 14), defence (8, 20), trade (6, 13, 19, WW 24).

## Design decisions

**Identity.** Each lead-supplied hook became one building, and the two flagship ideas per system became the wonders:

* Uranus = the sideways, coldest planet. Tilt and 42-year polar night -> The Winter Soletta; coldest atmosphere -> open-air
  superconductors; tumbling magnetosphere -> Reconnection Observatory; dark shepherded rings -> Ring Shepherd Station;
  deuterium-rich air -> Deuterium Fractionation Tower; methane-rich air -> the protein vats.
* Uranian moons = Shakespeare's moons, one building per moon: Oberon (depot on dark crater floors), Umbriel (carbon),
  Titania (canyon fortress), Ariel (roofed valley), Miranda (corona institute), and The Globe of Miranda cut into Verona Rupes.
* Neptune = the windy planet found by calculation, and the last port before the Kuiper belt. Winds -> dynamic-soaring cargo
  gliders; dark storms -> sonde fleet; hot-ice interior and diamond rain -> diamond works; ring arcs -> conservancy;
  discovery by calculation -> Le Verrier Institute; gateway -> Kuiper Chandlery and The Kuiper Gate.
* Triton = the captured, frozen moon. Cold -> cryostasis vaults; cantaloupe terrain -> domed farms; geysers and thin
  atmosphere -> plume terraces; Nereid -> picket; Proteus -> beacon in Pharos crater.

**No overlap with the 21 existing buildings (and the 5 shared FB5 ones).** None of mine is a colony, floating or cloud-deck
city, helium-3 mine, wind turbine, volatile mine, heating / terraforming step or military base. The one habitat, the Ariel
Chasma Canopy, is a roofed canyon on a moon; the existing habitats are atmospheric cities and the terraformed-moon wonders.
Seven of mine hang off existing buildings instead (last column of the table), always inside the same terrain gate, so no
entry needs two different terrains in one city radius. The Globe uses the same cliff as `MIRANDA_BASE_JUMPING` but is a
culture wonder, not a gold building, and does not require it.

**Gating, exactly as written in every entry.**

* `MapCategoryTypes` lists both `MAPCATEGORY_JOVIAN` and `MAPCATEGORY_SOLAR_SYSTEM` - the two categories all four terrains
  carry. `isMapCategory()` (CvGameCoreUtils.h) passes when any category of the city plot's terrain matches any category of
  the building, so either one alone would work today; listing both keeps the entries valid if a terrain ever loses one.
* `PrereqOrTerrain` with a single terrain ties each building to one body (`CvCity::isValidTerrainForBuildings`: any plot
  of the city's own team inside its work radius).
* `PrereqInCityBuildings` starts with `BUILDING_SPACE_COLONY_DEEP_SPACE` (the FB10 wonder pattern; FB5 itself relies on
  category + terrain only). The core is auto-built at TECH_DEEP_SPACE_COLONIES (x111).

**The four "arrival" buildings (x108-109) cannot be built before x111, and that is intended.** The only unit that can found
a city out there is `UNIT_ONEILLSETTLER`, which itself needs TECH_DEEP_SPACE_COLONIES. So these four are simply already
unlocked when the first ice-giant city is founded. x108 is the earliest column the validator accepts without a warning.

**Balance.** Ordinary buildings sit inside the FB5 / FB6 numbers: flat yields 12-30, commerce 15-60, one modest multiplier
(10-20) at most, 1-4 health or happiness, costs ending in 55 on the FB curve, `iHurryCostModifier` 10000, cost ratings 1/1/1/1,
`iConquestProb` 66, `iAsset` 6 (8 for the two defence and two tourism buildings, as FB5 does). The only production
percentage in the batch is +10 on the Umbriel Carbon Works; no `iMilitaryProductionModifier`; nothing on wonders.
Summed over a whole system the ten ordinary buildings give less than FB5's sixteen Jupiter-system buildings, on purpose:
flat production / gold / research are 67 / 105 / 100 for Uranus and 20 / 105 / 60 for Neptune against 185 / 175 / 195
(`_work\sums.py`). The one place a system exceeds Jupiter is the research multiplier at Uranus (+15% on the planet and
+15% on the moons, against +15% in all of FB5's Jupiter set), and only in a city whose radius has both terrains.
Wonders copy FB6 / FB10: NW = `iMaxPlayerInstances` 1, `bNeverCapture` 1, ratings 1/0/0/1, `iAsset` 10; WW =
`iMaxGlobalInstances` 1, `iConquestProb` 100, ratings 3/0/1/2, `iAsset` 20; no `bNukeImmune` (FB10 has none).

**Mechanics deliberately avoided.** `iWorkerSpeedModifier` was my first idea for the Miranda institute; it is applied in
`CvPlayer::processBuilding`, i.e. to every worker of the player, and stacks once per city, so I replaced it with engineer
slots and great engineer points. (`FB8_TELEOPERATION_LOFT` and `FB8_TRUSS_YARD` already do this - outside my batch, but
worth a look.) No `TechYieldChanges`, no new bonuses, no `bPower`, no `Help` tag, no Python.

**Free bonuses.** Only two, both existing resources: Umbriel Carbon Works gives `BONUS_NANOTUBES` (useful: P2K's
`DEEP_SPACE_BISHOP_RING`, a prerequisite of both Terraformed Uranus and Terraformed Neptune, needs nanotubes, and the bonus
itself is worth +1 health); Neptunian Diamond Works gives `BONUS_SYNTHETIC_DIAMOND` (flavour). I dropped heavy water for the
deuterium tower because `BONUS_HEAVY_WATER` is a BONUSCLASS_WONDER resource used only by the Manhattan Project line, and
methane ice for the Gate because that bonus carries -1 health.

**Text.** Pedia entries are 102-138 words: real, checkable facts first, the invented facility last. Hypotheses are marked as
such ("models suggest", "is thought to", "probably", "almost certainly", "may be"). ASCII only: Liberte, Egalite, Fraternite
are written without accents. Strategy lines are one or two sentences without numbers.

## Things a reviewer should double-check

1. **Two map categories per entry** instead of FB5's one. Functionally safe under the any-match rule. One consequence to
   be aware of: `TERRAIN_OUTER_SOLAR_SYSTEM` carries only SOLAR_SYSTEM, so the SOLAR_SYSTEM line lets a city founded in open
   space beside an ice giant build these too, as long as a plot of the body lies in its radius - exactly as P2K's own
   ice-giant buildings (all SOLAR_SYSTEM) already allow. With JOVIAN alone (FB5's choice for the giant planets) only a city
   founded on the planet or moon itself could. If you prefer one category, delete one line per entry in `gen_ig.py`
   (`building_xml`, the `MapCategoryTypes` block) and regenerate.
2. **Envelope edges** (from `_work\check_ig.py`, which compares every number with the FB4-6 / FB8-12 space set):
   * Winter Soletta: +20 food on a National Wonder; the only FB precedent for food on a NW is +15 (Martian Ecopoiesis
     Bureau, which also has +2 health in all cities; the Soletta has +1).
   * Globe of Miranda: +20% culture - FB World Wonders have 25% gold or 15% research, never a culture percentage
     (regular FB6 Sensorium Gallery has 15%).
   * Messina Chasmata Redoubt: `iNukeModifier` -25 - used by FB10's Van Allen Sanctuary (NW) and by several core / P2K
     ordinary buildings (-25 / -50), but by no ordinary FB space building.
   * Everything else is at or under the FB maximum for its class.
3. **Prerequisites on existing content.** `UMBRIEL_COLONY` and `TRITON_COLONY` each need `DEEP_SPACE_ORBITAL_BASE`
   (terrain list includes UMBRIEL and TRITON); the Deuterium Tower needs the FB5 scoop fleet, which needs the FB5 anchorage.
   All are cheap and earlier, but an AI that skips them will never see the dependent building or wonder.
4. **`GreatPeopleUnitType`** (`UNIT_ARTIST`, `UNIT_SCIENTIST`, `UNIT_GREAT_ENGINEER`) accompanies `iGreatPeopleRateChange`
   on three entries. Core does this 491 times; the FB space wonders set the rate without a type.
5. **National Wonder slots.** A city's number of National Wonders is capped by culture level (`isNationalWondersMaxed`).
   P2K already has `URANUS_HELIUM_3_MINE` and `NEPTUNE_ORBITAL_RING` as National Wonders on the same terrains.
6. **Names.** "Le Verrier Institute" and "Reconnection Observatory" were shortened from longer first drafts for the city
   screen. No collision with any English text in the mod (`tools\name_check.py`) or with anything staged by the other
   batches when I finished; author-RS had not staged files yet, so re-run `_work\cross_check.py` at merge time.
7. **Science claims worth a second pair of eyes**: the daily opening and closing of the Uranian magnetosphere is a 2017
   modelling result, not an observation; the fading of the Liberte and Courage arcs is observed, but the Galatea
   confinement theory is disputed (the text says "is thought to help"); Verona Rupes is "may be twenty kilometres";
   Krafft Ehricke's "Soletta" is described only as orbiting mirrors bringing extra sunlight to regions of the Earth.
8. **Not checked, cannot be checked statically**: how the pedia renders `<Strategy>`; in-game appearance; AI weighting.

## Observations about existing content (not changed, for the map / integration work)

* All five P2K Neptune-planet buildings hang on `NEPTUNE_WIND_TURBINE` or `NEPTUNE_CHANDELIER_CITY`, which need
  `DEEP_SPACE_ORBITAL_BASE`; that base lists TRITON but not NEPTUNE. So they need a city whose radius has both a Neptune
  and a Triton plot. `URANUS_HELIUM_3_MINE` likewise needs `UMBRIEL_COLONY`, i.e. both a Uranus and an Umbriel plot.
  `URANUS_FLOATING_CITY` needs `BUILDING_EFFECT_SOLAR_ECONOMY`, which only arrives as the free building of the Earth
  National Wonder `BUILDING_SOLAR_ECONOMY` (TECH_PLANETARY_MEGASTRUCTURES). None of the new IG entries has such a
  two-terrain or off-world dependency.
* `FB5_MAGNETOSPHERE_TETHER` and `FB5_RADIATION_STORM_SHELTER` have no terrain gate, so they are buildable at the ice
  giants too (their text is about Jupiter).
