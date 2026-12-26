# C2C manufactured resources — conventions (from a read-only survey of the live mod)

`MOD` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets`

## A manufactured BonusInfo is seven tags

`MOD\XML\Terrain\Manufactured_CIV4BonusInfos.xml` (326 entries, 307 of them carry exactly these tags):

```xml
		<BonusInfo>
			<Type>BONUS_COMPUTRONIUM</Type>
			<Description>TXT_KEY_BONUS_COMPUTRONIUM</Description>
			<Civilopedia>TXT_KEY_BONUS_COMPUTRONIUM_PEDIA</Civilopedia>
			<BonusClassType>BONUSCLASS_MANUFACTURED</BonusClassType>
			<ArtDefineTag>ART_DEF_BONUS_COMPUTRONIUM</ArtDefineTag>
			<TechReveal>TECH_PICOTECHNOLOGY</TechReveal>
			<TechCityTrade>TECH_PICOTECHNOLOGY</TechCityTrade>
		</BonusInfo>
```

Optional extras used by a minority (richer variant, BONUS_REPLICATORS): `<iAITradeModifier>10</iAITradeModifier>`,
`<iAIObjective>10</iAIObjective>`, `<iHealth>1</iHealth>`, `<iHappiness>1</iHappiness>` — the last two give flat health /
happiness to **every city that has access to the bonus** (11 and 13 manufactured bonuses use them; values 1 or 2,
BONUS_CHEMICALS has -1 health).

* `TechReveal` and `TechCityTrade` are always the same tech.
* "Never placed on the map" = simply no placement tags at all (no `iPlacementOrder`, `iConstAppearance`, `Rands`,
  `TerrainBooleans`, `FeatureBooleans`, `iTilesPer`, `bArea`, ...). The validator rejects them on new bonuses.
* No bonus in the mod uses `Help`, `MapCategoryTypes`, `PropertyManipulators` or `Categories` — do not use them.
* Bonus text keys: `TXT_KEY_BONUS_<NAME>` and `TXT_KEY_BONUS_<NAME>_PEDIA` only (no help / strategy keys exist for bonuses).
  Pedia style: `[COLOR_HIGHLIGHT_TEXT]Name[COLOR_REVERT] is ...` followed by a paragraph of real-world explanation.
* The Civilopedia lists any BONUSCLASS_MANUFACTURED bonus automatically; no registration anywhere.

Module file header (P2K precedent, `MOD\Modules\Pepper2000\P2K_CIV4BonusInfos.xml`):

```xml
<?xml version="1.0"?>
<Civ4BonusInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">
	<BonusInfos>
```

Art defines for new bonuses are generated later by the build step (button = painted icon, `NIF` `Art/Empty.nif`,
shared font glyph index 104); just reference `ART_DEF_<bonus Type>` (e.g. `ART_DEF_BONUS_HZ_WATER_ICE`).

## How buildings produce a bonus

Only `ExtraFreeBonuses` (959 buildings). There is no top-level FreeBonus tag.

```xml
			<ExtraFreeBonuses>
				<ExtraFreeBonus>
					<FreeBonus>BONUS_ANTIMATTER</FreeBonus>
					<iNumFreeBonuses>3</iNumFreeBonuses>
				</ExtraFreeBonus>
			</ExtraFreeBonuses>
```

## How buildings require or benefit from a bonus (tag — number of live buildings using it)

| tag | uses | meaning |
|---|---|---|
| `<Bonus>BONUS_X</Bonus>` | 994 | the city must have access to it (AND) |
| `<PrereqBonuses><Bonus>..</Bonus>..</PrereqBonuses>` | 710 | needs any one of these (OR) |
| `<VicinityBonus>` / `<PrereqVicinityBonuses>` | 442 / 304 | bonus worked in the city's vicinity (map bonuses only) |
| `BonusCommercePercentChanges` | 249 | per-bonus commerce percent (gold, research, culture, espionage order) |
| `BonusProductionModifiers` | 181 | the building itself is constructed faster with the bonus (note the schema spelling `iProductonModifier`) |
| `BonusHappinessChanges` | 121 | +happy from the building while the city has the bonus |
| `BonusYieldModifiers` | 87 | per-bonus yield percent (food, production, commerce order) |
| `BonusHealthChanges` | 79 | +health from the building while the city has the bonus |
| `BonusYieldChanges` | 39 | per-bonus flat yields |

Verbatim live examples:

```xml
			<BonusProductionModifiers>
				<BonusProductionModifier>
					<BonusType>BONUS_HELIUM_3</BonusType>
					<iProductonModifier>100</iProductonModifier>
				</BonusProductionModifier>
			</BonusProductionModifiers>
			<BonusYieldChanges>
				<BonusYieldChange>
					<BonusType>BONUS_ALUMINUM_WARES</BonusType>
					<YieldChanges>
						<iYield>0</iYield>
						<iYield>5</iYield>
					</YieldChanges>
				</BonusYieldChange>
			</BonusYieldChanges>
			<BonusYieldModifiers>
				<BonusYieldModifier>
					<BonusType>BONUS_GRAINS</BonusType>
					<YieldModifiers>
						<iYield>1</iYield>
					</YieldModifiers>
				</BonusYieldModifier>
			</BonusYieldModifiers>
			<BonusHappinessChanges>
				<BonusHappinessChange>
					<BonusType>BONUS_COMPUTRONIUM</BonusType>
					<iHappinessChange>1</iHappinessChange>
				</BonusHappinessChange>
			</BonusHappinessChanges>
			<BonusHealthChanges>
				<BonusHealthChange>
					<BonusType>BONUS_NANOTUBES</BonusType>
					<iHealthChange>1</iHealthChange>
				</BonusHealthChange>
			</BonusHealthChanges>
			<BonusCommercePercentChanges>
				<BonusCommercePercentChange>
					<BonusType>BONUS_NANOTUBES</BonusType>
					<CommercePercents>
						<iCommercePercent>100</iCommercePercent>
					</CommercePercents>
				</BonusCommercePercentChange>
			</BonusCommercePercentChanges>
```

Unused / unsafe: `BonusCommerceModifiers` (0 uses), `BonusDefenseChanges` (not in the BuildingInfo element list),
`BonusAidModifiers`, `PowerBonus`. Do not use them.

Do **not** patch existing buildings to add your bonus to their lists: whether a sparse module override appends to or
replaces `ExtraFreeBonuses` / `PrereqBonuses` is unverified. New bonuses are produced and consumed by NEW buildings.

## The usual production pattern, and the importer pattern

* One dedicated factory per bonus (e.g. `BUILDING_COMPUTRONIUM_MAKER`, which needs `BUILDING_ALPHA_ASSEMBLER` in the city).
* P2K "importer" buildings bring a good across the Earth / space divide, e.g. `BUILDING_MARTIAN_NOVUS_CHEMICAL_IMPORTER`,
  `BUILDING_MARTIAN_DIAMOND_NANOTHREAD_IMPORTER`, `BUILDING_MARTIAN_CYBERNETIC_CHLOROPLAST_IMPORTER`, `BUILDING_MITHRIL_IMPORTER`
  — read them in `MOD\Modules\Pepper2000\P2K_CIV4BuildingInfos.xml` to see how a city on one map category is given a bonus made
  on another.

## Resources that ALREADY exist — do not duplicate

Helium-3 (`BONUS_HELIUM_3`), antimatter, metallic hydrogen, hydrogen, heavy water, computronium, nanobots / femtobots /
nanoactuators / nanogenerators / nanotrusses, nanotubes, graphene, fullerene, synthetic diamond, carbyne, diamond nanothreads,
aerogel, quantum dots, rare earth minerals, platinum (ore / ingots / wares), algae / Martian algae / biofuel / biopolymers,
replacement organs, soylent green, androids, organic and superintelligent computers, plasteel, metal foam, liquid metal,
superstrong / megastrong / atomically precise alloys, transparent aluminum, claytronic atoms, ultrafuel, rocket fuel, plastic,
microchips, parts, moon rocks, Martian rocks / vegetables / fruit / crops / electronics / manufactured goods,
carbon dioxide ice, methane ice, organic volatiles, pharmaceuticals, smart medicine, cement, glassware, fertilizers, chemicals.

Not present (free to add): plain water ice, deuterium, tritium, superconductors, qubit / quantum processors, cultured meat,
regolith products, zero-g / microgravity alloys, crystals or pharmaceuticals, optical fibre made in orbit, lightsail film,
tholins, cryogenic nitrogen, giant-planet diamond, lifted solar plasma.

Bonuses tied to DISABLED techs (dead — never reference): WARP_DRIVES, PERSONAL_STARCRAFT, TIME_CRYSTALS, DARK_MATTER,
MAGNETIC_MONOPOLES, ALICE_MATTER, CHRONOTON, CONSCIOUS_MATERIALS, NEUTRONIUM, ARTISAN_PLANETS, PERSONAL_HYPERCRAFT, TESSERACT,
UNOBTAINIUM, EXOTIC_LIFEFORMS, QUANTONIUM_CRYSTALS.

## Space building conventions (from the existing FutureBuildings module, batches 4–12)

* Space buildings are restricted with `<MapCategoryTypes>`: `MAPCATEGORY_CISLUNAR`, `_LUNAR`, `_MARTIAN`, `_VENUSIAN`,
  `_JOVIAN` (all outer giants and their moons), `_TITANIC` (Titan only), `_SOLAR_SYSTEM` (deep space; Jupiter-system cities
  also carry it). A "Sol-wide" space building lists all seven. Earth buildings list `MAPCATEGORY_EARTH`.
* To tie a building to one body, use `PrereqOrTerrain` (nested exactly as in live examples:
  `<PrereqOrTerrain><PrereqTerrain><TerrainType>TERRAIN_X</TerrainType><bPrereqTerrain>1</bPrereqTerrain></PrereqTerrain></PrereqOrTerrain>`)
  and / or require that body's colony core (`BUILDING_SPACE_COLONY_...`) with `PrereqInCityBuildings`.
* Cost style for space buildings (not the Earth cost table): Nanotech about 4,500–5,000, Transhuman about 6,300–6,800,
  Stellar about 12,800–13,300, all ending in 55; `<iHurryCostModifier>10000</iHurryCostModifier>` (space buildings cannot be
  bought with gold); the four `iCost*Modifier` ratings all 1. Earth buildings follow the mod cost table (validator-enforced)
  with `iHurryCostModifier` 100.
* Effects are modest and additive: a handful of flat yields / commerce or one percentage modifier, 1–4 happiness or health.
  Read several entries in `MOD\Modules\FutureBuildings\FutureBuildings4_CIV4BuildingInfos.xml` (inner system) and
  `FutureBuildings5_...` (outer system) and stay inside their envelope.
* Text keys for buildings: `TXT_KEY_<Type>`, `_PEDIA`, `_STRATEGY`.
* The late game stays inside the Solar System: no faster-than-light travel, no other stars, no aliens.
