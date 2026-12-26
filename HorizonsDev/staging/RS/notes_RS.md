# Batch RS - Sol trade goods: notes

14 manufactured bonuses (`BONUS_HZ_*`) + 32 buildings (`BUILDING_HZ_*`): 15 producers, 7 importers/terminals, 10 consumers.
No existing file or entry is patched. No wonders, so no MovieDefineTag.

## Design question: do Earth and space cities share resources?

**Conclusion: treat each body as keeping its own resources. Sharing across bodies is not guaranteed, and P2K is built on the assumption that it does not happen.**

Evidence:
1. **P2K duplicates ordinary Earth goods on Luna.** Luna has its own producers for cement, glassware, steel/titanium/aluminium wares, chemicals, fertilizers, parts, microchips, plastic, rubber and more (LUNAR_CONCRETE_MILL, LUNAR_GLASS_FACTORY, LUNAR_IRON_PROCESSING_FACILITY ...). Every one of the 11 bonuses that lunar buildings require has a lunar producer, even though Earth makes them all. Mars and the deep-space colonies follow the same rule: each bonus a space building requires has a producer on that body.
2. **Martian "importers" exist to carry Earth goods to Mars.** `BUILDING_MARTIAN_DIAMOND_NANOTHREAD_IMPORTER`, `_NOVUS_CHEMICAL_IMPORTER` and `_CYBERNETIC_CHLOROPLAST_IMPORTER` are MAPCATEGORY_MARTIAN buildings that grant an Earth-made bonus through `ExtraFreeBonuses`. They require `BUILDING_EFFECT_MARS_CYCLER` + `BUILDING_MARTIAN_CITY` in the city, but no producer anywhere. They would be pointless if Mars already had Earth's bonuses.
3. **Earth-side importers gate on producers elsewhere.** `BUILDING_MITHRIL_IMPORTER` (Earth) needs `PrereqAmountBuildings` BUILDING_MITHRIL_FOUNDRY (Luna) and grants BONUS_MITHRIL x3. `BUILDING_HELIUM_3_IMPORTER` and `BUILDING_ANTIMATTER_IMPORTER` (Earth) also need a space producer through `PrereqAmountBuildings`, but they give only gold.
4. **The DLL.** In the copied DLL source (`_dllsrc`), bonuses reach a city through its plot group (`CvPlotGroup::changeNumBonuses`). A player's cities are stored per map (`m_cities[CURRENT_MAP]`), but the building count that `PrereqAmountBuildings` checks (`CvPlayer::m_paiBuildingCount`) is one empire-wide array. So "N producers anywhere in the empire" works across bodies, but bonuses do not. Under the C2C_Sol script all bodies sit on one map, and starting plots skip non-EARTH plots (`CvPlayer.cpp` ~2204). Sharing would then need a trade-network (plot group) connection across space terrain. I could not show that one exists, or that one cannot. That is the residual uncertainty.

**Design consequence (works either way):**
- Every producer is placed where the good is made, and the good has at least one consumer that can stand in the producing city or on the same body.
- Goods reach Earth (and Venus) only through explicit importer/terminal buildings that copy the P2K pattern: a MAPCATEGORY_EARTH building + `PrereqAmountBuildings` (producer x1) + a spaceport in the city + `ExtraFreeBonuses` (good x1) + `bPrereqPower`.
- If bonuses do turn out to be shared, nothing breaks; importers become redundant gold buildings, as P2K's are.

**Importer count scales (checked in the DLL):** `CvPlayer::getBuildingPrereqBuilding` multiplies `iNumBuildingNeeded` by (1 + copies of the importer already owned), plus a world-size modifier, unless `bForceNoPrereqScaling`. So the 2nd downport needs 2 foundries, and so on. The P2K importers behave the same way. This caps importers at about one per producer, which I consider desirable, so I did not set `bForceNoPrereqScaling`.

## The web

| Resource (reveal tech, gridX) | Producer (body, tech) | Importer / terminal | Consumers (where) |
|---|---|---|---|
| Cultured Meat (BIOMATERIALS 89), +1 health | Cultured Meat Vats (Earth, BIOMATERIALS; needs Hydroponics Lab) | - (Earth-made) | Orbital Biologics Clinic (Earth, +health with it) |
| Room-Temperature Superconductors (METAMATERIALS 94) | Superconductor Tape Works (Earth, METAMATERIALS; needs Factory) | - (Earth-made) | Lossless Power Grid (Earth, required); Quantum Data Centre (Earth, +research percent); Qubit Fabrication Plant builds faster |
| Microgravity Alloys (LIQUID_METALS 100) | Microgravity Alloy Foundry (cislunar, LIQUID_METALS; cislunar core) | Orbital Alloy Downport (Earth, ORBITAL_FLIGHT; Commercial Spaceport) | Lightsail Film Works needs the Foundry in city; Lightsail Courier Port (cislunar) and Lossless Power Grid (Earth) build faster with it |
| Water Ice (LUNAR_COLONIZATION 101) | Polar Crater Ice Mine (Luna, LUNAR_COLONIZATION; lunar core); Icy Moon Ice Quarry (Europa/Ganymede/Callisto/Enceladus/Umbriel/Triton/Titan terrain, KUIPER_BELT_EXPLORATION) | Venusian Ice Freight Dock (Venus, LUNAR_TRADE; Venus core; needs a Polar Crater Ice Mine) | Ice-Fed Hydroponics Reservoir (any space body, required) |
| Sintered Regolith (LUNAR_MANUFACTURING 102) | Sintered Regolith Kilns (Luna, LUNAR_MANUFACTURING; lunar core + FB4 Regolith Sintering Works) | - | Regolith Print Yard (Luna, required) |
| ZBLAN Optical Fiber (AMPLIFIED_WAVELENGTHS 106) | ZBLAN Fiber Drawing Tower (cislunar, AMPLIFIED_WAVELENGTHS; cislunar core) | Orbital Fiber Receiving Depot (Earth, PLANETARY_ECONOMICS; Commercial Spaceport) | Photonic Backbone Exchange (Earth, required, + Cloud Server); Lightsail Courier Port (cislunar, +gold percent) |
| Qubit Arrays (QUANTUM_COMPUTING 107) | Qubit Fabrication Plant (Earth, QUANTUM_COMPUTING; needs Quantum Lab) | - (Earth-made) | Quantum Data Centre (Earth, required) |
| Orbital Biologics (DESIGNER_MICROBIOLOGY 109), +1 health | Microgravity Bioreactor Module (cislunar, DESIGNER_MICROBIOLOGY; cislunar core) | Biologics Cold-Chain Terminal (Earth, PLANETARY_TRADE; Commercial Spaceport) | Orbital Biologics Clinic (Earth, required); Ice-Fed Hydroponics Reservoir (+health) |
| Deuterium (DEEP_SPACE_COLONIES 111) | Deuterium Fractionation Aerostat (Jupiter/Saturn/Uranus/Neptune terrain, DEEP_SPACE_COLONIES; FB5 Aerostat Anchorage) | Deuterium Tanker Terminal (Earth, HYPERMAGNETICS; Commercial Spaceport) | Diamond Rain Dredge (same giant-planet city, +production); Lossless Power Grid (Earth, +production percent) |
| Tholin Polymers (ABYSS_COLONIZATION 115) | Tholin Dune Harvester (Titan, ABYSS_COLONIZATION; Titan core + Titan terrain) | - | Tholin Bioplastics Plant (Titan, required) |
| Lightsail Film (PHOTONIC_SATELLITES 117) | Lightsail Film Works (cislunar, PHOTONIC_SATELLITES; needs Microgravity Alloy Foundry) | - | Lightsail Courier Port (cislunar, required) |
| Cryogenic Nitrogen (THERMAL_NEGATION 118) | Titan Nitrogen Condensery (Titan, THERMAL_NEGATION; Titan core + FB5 Cryogenic Chemistry Institute) | - | Tholin Bioplastics Plant (+production percent); Ice-Fed Hydroponics Reservoir on Titan (+food; Titan gets ice from the Icy Moon Ice Quarry) |
| Deep-Atmosphere Diamond (ATOMIC_SCALE_ENGINEERING 126), +1 happiness | Diamond Rain Dredge (giant-planet terrain, ATOMIC_SCALE_ENGINEERING; Aerostat Anchorage) | Diamond Freight Exchange (Earth, FUSION_SPACECRAFT; Starport) | Diamond-Anvil Laboratory (giant-planet terrain, PLANET_CRACKING, required); happiness on Earth via the bonus itself |
| Lifted Solar Plasma (STAR_LIFTING 132) | Coronal Plasma Siphon (SOLAR_SYSTEM; Sun/Mercury/inner-system terrain; deep-space core) | Plasma Bottle Receiving Station (Earth, ASTROENGINEERING; Starport) | Stellar Plasma Forge (deep space, ARTIFICIAL_STARS, required) |

Reveal techs arrive one or two at a time: Information era 89 and 94; Nanotech 100, 101, 102, 106, 107 and 109; Transhuman 111, 115, 117 and 118; Stellar 126 and 132.

## Numbers and envelope

- Space costs follow the house style: Nanotech 4555-4955, Transhuman 6355-6755, Stellar 12855-13255 (all end in 55), all four `iCost*Modifier` set to 1, `iHurryCostModifier` 10000, `iConquestProb` 66, `iAsset` 6-12. Earth costs come from the validator's cost table. The three Earth producers copy the Aerogel Factory cost-modifier ratings (3/0/1/2) and its small effects (+3 gold, +4 production, +5 pollution).
- Production percentage modifiers on space buildings: Microgravity Alloy Foundry 10, Tholin Bioplastics Plant 10 (+5 more with nitrogen), Stellar Plasma Forge 20. None exceeds 25. **No Luna-only building has any production percentage** (Polar Crater Ice Mine, Kilns and Print Yard are flat yields only).
- Producers are deliberately modest (flat +8..25 production or +20..25 research, +10..40 gold), in line with or below FB4/FB5 neighbours. Consumers are the payoff, but still inside FB5 ranges. For comparison, the Diamond-Anvil Laboratory (60 research, +10 percent, 1 scientist, Stellar) is weaker than FB5's Cryogenic Chemistry Institute (70, +15 percent, 1 scientist, Transhuman).
- No producer depends on its own product. The only producer-to-producer links are in-city building prerequisites (Film Works needs the Foundry), not bonus requirements. The Qubit Fabrication Plant only *builds faster* with superconductors, and the Diamond Rain Dredge only *yields more* with deuterium, so neither can switch off for lack of a good.

## For a reviewer to double-check

1. **Resource sharing across bodies under C2C_Sol** (see above). If space terrain lets plot groups join Earth to the Moon, every good becomes empire-wide and the importers become merely gold + extra copies. Nothing breaks, but the web becomes flatter.
2. **Ice-Fed Hydroponics Reservoir is listed on all seven space categories but needs Water Ice.** Without sharing it can only be built on Luna, the icy moons, Titan (via the quarry) and Venus (via the dock). Mars, cislunar and plain deep-space cities cannot build it unless goods are shared. That is intended (Mars has its own water chain), but it is a visible "red" building in those cities.
3. **Icy Moon Ice Quarry has no colony-core prerequisite** (FB5 Europa/Ganymede style: category + terrain only). I removed the Deep Space core when I opened it to Titan, because a Titan city has the Titan core, not the Deep Space core.
4. **Coronal Plasma Siphon** relies on `PrereqOrTerrain` with TERRAIN_SUN / MERCURY / INNER_SOLAR_SYSTEM. The DLL (`CvCity::isValidTerrainForBuildings`) accepts any *owned* plot of that terrain in the city radius. I assume a city near the Sun or on Mercury will own at least one such tile. Note that TERRAIN_MERCURY also carries MAPCATEGORY_JOVIAN, which is why every JOVIAN building in this batch is terrain-gated.
5. **Colony cores are assumed to auto-build** (all six carry `bAutoBuild` 1 per the survey). I assumed this, but did not verify it, for the Deep Space core in Mercury and inner-system cities (their terrain carries SOLAR_SYSTEM).
6. **Earth in-city prerequisites** were chosen from buildings with no ObsoleteTech: Factory, Hydroponics Lab, Quantum Lab, Cloud Server, Commercial Spaceport, Starport.
7. **Cross-module references:** BUILDING_FB4_REGOLITH_SINTER_WORKS, BUILDING_FB5_AEROSTAT_ANCHORAGE and BUILDING_FB5_CRYOGENIC_CHEMISTRY_INSTITUTE are live FutureBuildings content (not HZ batches). If FutureBuildings were ever removed, Kilns, Fractionator, Dredge and Condensery would become unbuildable.
8. `TECH_SIMULATED_REALITY` for the Quantum Data Centre and `TECH_PLANET_CRACKING` for the Diamond-Anvil Laboratory are thematic stretches, chosen to sit after their resources arrive.
9. The name "Superconducting Grid" is taken by an existing building, so the consumer is called "Lossless Power Grid".

Validator: `python S\tools\hz_validate.py S\staging\RS` gives ERRORS 0, WARNINGS 0.
