# Preparedness - the blocks other batches use (batch YP, round 8)

Author `r8-yp`, 2026-11-14. Property Type (fixed, guide 1.3): `PROPERTY_HZ_PREPAREDNESS`. Defined in
`HZ\staging\YP\Modules\Horizons\Horizons_YP_CIV4PropertyInfos.xml`. `DLL` = `HZ\engine\c2c\Sources`. Every tag
below was read in the DLL (file / function named) AND seen in a live XML source (file named).

## 0. How the property behaves (so you can size your sources)

* Per city, per turn: `value += (sum of sources) - (population / 10, rounded down) - 3 percent of value`
  (the 3 percent pulls the value toward 0 from either side; it is 0 while the value is between -33 and +33).
* So a city settles at **33 x (sources - population/10)**. One small source (+2) is worth +67 at rest, a medium
  (+5) +167, a large (+10) +333. The drain: size 40 = -4 a turn, size 340 = -34, size 450 = -45.
* Levels (auto-built buildings, one at a time, re-checked every city turn). Coordinator 2026-11-14: the two
  PENALTY levels are Earth only (`MAPCATEGORY_EARTH`, like all live property levels); a space city's value can
  sink as low (the Filters read the value) but it gets no penalty building. The five good levels go everywhere.
* Space: YP adds three ordinary source buildings, one per kind of space city - Lifeboat Moorings (cislunar,
  Weightless Flight), Bulkhead Compartment Grid (deep space, Orbital Megastructures), District Air Reserves
  (Moon / Mars / Venus / Titan, Artificial Photosynthesis). They give one point per 8 citizens (YP's own,
  population-scaled exception to the 2 / 5 / 10 rule below), so the building alone lifts a megacity into Watchful.
  Thread authors keep to 2 / 5 / 10.

| level | value | effect (small) |
|---|---|---|
| Exposed (Earth only) | -900 or lower | -2 happiness, and -1 more per 100 citizens |
| Unready (Earth only) | -899 .. -400 | -1 happiness |
| (none) | -399 .. 99 | - |
| Watchful | 100 .. 299 | +1 health |
| Prepared | 300 .. 699 | +1 health (+1 per 100 citizens), flammability -10 |
| Resilient | 700 .. 1299 | +2 health (+1 per 100 citizens), flammability -20, +2 percent production |
| Steadfast | 1300 .. 2199 | +2 health (+2 per 100 citizens), flammability -30, +3 percent production, -10 percent war weariness |
| Unshakable | 2200 or more | +3 health (+2 per 100 citizens), flammability -40, +5 percent production, -20 percent war weariness |

  Old game, no sources (simulated with the engine's integer arithmetic, `_work\verify_yp.py`): an Earth city of
  size 40 rests at -136 (never a bad level), size 100 at -339 (never), size 200 is Unready after 29 turns (never
  Exposed). A space city of 340 sinks to -305 by turn 10 and -911 by turn 50 but gets no penalty building; with its
  space source it rests at +263 (Watchful from turn 15).
  (The thresholds and the drain are fixed unless the coordinator changes them. Do not write level numbers into your
  own texts - write "raises Preparedness".)

## 1. A building as a source (the only shape to use)

Put this inside the `<BuildingInfo>`, where the live files put it (after `iHurryCostModifier` / specialist and
yield tags, before `</BuildingInfo>`; the loader reads tags by name, order is house style only):

```xml
<PropertyManipulators>
	<PropertySource>
		<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>
		<PropertyType>PROPERTY_HZ_PREPAREDNESS</PropertyType>
		<iAmountPerTurn>5</iAmountPerTurn>
	</PropertySource>
</PropertyManipulators>
```

Rules:
* **No `GameObjectType`, no `RelationType`** inside a building: a building's manipulators are instantiated on its
  own city only (`CvGameObject.cpp :: CvGameObjectCity::foreachManipulator` 662-672; `CvPropertySolver.cpp ::
  instantiateManipulators` 246-261, `instantiateSource` 207-213; `CvPropertySource::isActive` 65-76 accepts an
  unset object type). Live twin: `Regular_CIV4BuildingInfos.xml` lines 113-124 (`PROPERTY_EDUCATION`, +5).
* If the building already has a `<PropertyManipulators>` block (crime, disease ...), add the `<PropertySource>`
  INSIDE that block, next to the other `<PropertySource>` entries. Never write a second `<PropertyManipulators>`
  block: the reader takes the first one only (`CvPropertyManipulators.cpp :: read` 164-183, `TryMoveToXmlFirstChild`).
  Keep all `<PropertySource>` entries together, before any `<PropertyPropagator>`.
* `iAmountPerTurn` is exactly **2, 5 or 10** (no other numbers, no negatives - nothing in round 8 lowers
  Preparedness except city size).
* A disabled building (no power, religiously limited) gives nothing that turn (`foreachManipulator` 668) -
  correct and intended.
* Put it behind your generator's switch `USE_PREPAREDNESS = True` (guide 3.4). If YP is not installed the Type
  does not resolve (`CvPropertySource::read` 81-82 uses delayed resolution; `CvGlobals.cpp ::
  resolveDelayedResolution` 2866-2875 then stores `getInfoTypeForString`'s answer for an unknown Type, i.e. -1, and
  the solver would use property -1 - what that does in the game is UNVERIFIED, assume a crash) - so the switch must
  go off together with YP.
* `hz_validate.py` may not know `PROPERTY_HZ_PREPAREDNESS` until the tools engineer adds it: list that error in
  your notes and go on (guide 1.4).

### The three sizes - what each is reserved for

| size | per turn | worth at rest | reserve it for | examples |
|---|---:|---:|---|---|
| **small** | 2 | +67 | ordinary buildings where readiness is a real but SIDE effect; cheap early buildings | a watchtower, a town crier's post, a public cistern, a rain gauge station, a bucket brigade hall, a lighthouse-keeper's store |
| **medium** | 5 | +167 | ordinary buildings whose MAIN purpose is disaster readiness or protection; most Industrial-and-later safety buildings | a fire station, a levee board, a storm-warning office, an air-raid shelter, a building-code inspectorate, a lifeboat station, a seismic network |
| **large** | 10 | +333 | National Wonders and thread capstones of Bell / Wall / Shadow / Cloud / Home, and the one or two late, city-scale systems of a thread (Nanotech and later) | a civil-defense command, an asteroid watch centre, a civilizational refuge vault, a city-wide climate shield |

Quotas: each of the five threads Bell, Wall, Shadow, Cloud, Home puts a source on **at least four** buildings (guide
3.4); a guide for the mix: two or three small or medium, at most two large per thread. World Wonders are sources
only for their own city (a building cannot reach other cities) - use large if at all. Other threads: only where a
building would really make a city readier (ask the coordinator first). Space: a late source building with space map
categories is the ONLY way a 300-citizen space city gets out of the red - Bell, Wall, Cloud and Home authors,
please give at least one of your late sources space map categories (guide 4.4).

## 2. A specialist as a source (batch YS, the Warden only - displayed as "Civil Warden")

Inside the `<SpecialistInfo>` of `SPECIALIST_HZ_WARDEN` (after `<Button>`, as the live Doctor does):

```xml
<PropertyManipulators>
	<PropertySource>
		<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>
		<PropertyType>PROPERTY_HZ_PREPAREDNESS</PropertyType>
		<GameObjectType>GAMEOBJECT_CITY</GameObjectType>
		<iAmountPerTurn>2</iAmountPerTurn>
	</PropertySource>
</PropertyManipulators>
```

`GameObjectType GAMEOBJECT_CITY` (no RelationType) on a SPECIALIST source is needed for the AI and the governor:
`CvCityAI.cpp :: AI_specialistValue` 744-764 values a specialist's property source only if its object type is CITY or
PLOT (line 749); an untyped source is invisible to it. At run time it changes nothing (the specialist's manipulators
are instantiated on the city, `isActive` accepts unset or matching type). Found by YS (`staging\YS\notes_YS.md`
decision 6), checked by YP. Buildings do NOT need it (`getTotalBuildingSourcedProperty` has no type filter).
Read in `CvInfos.cpp :: CvSpecialistInfo::read` 739; applied once PER specialist in the city
(`CvGameObject.cpp` 692-700). Live twin: `CIV4SpecialistInfos.xml` 256-262 (`SPECIALIST_DOCTOR`, disease -2, same
shape, no object type). +2 per Warden = one small source. The cost is one solver context per Warden per city
per turn, so Warden slots must stay few (building slots only, guide 3.3) - never make the Warden free in every
city through a civic.

## 3. A civic as a source (batches V?, only if the coordinator agrees)

A civic's manipulators sit on the PLAYER; to reach every city it needs the object type and relation (live:
`CIV4CivicInfos.xml` 5364-5371, crime -25 to every city; `CvGameObject.cpp` 500-502 `RELATION_ASSOCIATED` = all
objects of that type of the player):

```xml
<PropertyManipulators>
	<PropertySource>
		<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>
		<PropertyType>PROPERTY_HZ_PREPAREDNESS</PropertyType>
		<GameObjectType>GAMEOBJECT_CITY</GameObjectType>
		<RelationType>RELATION_ASSOCIATED</RelationType>
		<iAmountPerTurn>2</iAmountPerTurn>
	</PropertySource>
</PropertyManipulators>
```

Small (2) only: in a 161-city empire it is +2 in every city.

## 4. Reading the value (events, buildings, Python)

**Event trigger gate (pure XML).** In an `<EventTriggerInfo>` (city triggers, `bPickCity`): the city must have
at least / at most the value. Read by `CvInfos.cpp :: CvEventTriggerInfo::read` 22753-22754 through
`CvProperties::read` (CvProperties.cpp 387-411: `Property` / `PropertyType` / `iPropertyValue` - ALWAYS give
`iPropertyValue`, the reader leaves it uninitialised otherwise); tested in `CvCity.cpp :: isEventTriggerPossible`
18481-18485 (min is `>=`, max is `<=`). Live twin: `CIV4EventTriggerInfos.xml` 12562-12567 (flammability 25).

```xml
<PrereqMinProperties>
	<Property>
		<PropertyType>PROPERTY_HZ_PREPAREDNESS</PropertyType>
		<iPropertyValue>300</iPropertyValue>
	</Property>
</PrereqMinProperties>
<!-- or, for a city caught unready: -->
<PrereqMaxProperties>
	<Property>
		<PropertyType>PROPERTY_HZ_PREPAREDNESS</PropertyType>
		<iPropertyValue>-400</iPropertyValue>
	</Property>
</PrereqMaxProperties>
```

Useful cut-offs: `>= 300` = Prepared or better; `>= 100` = any good level; `<= -400` = Unready or Exposed.

**DO NOT USE the event form below (corrected 2026-11-15 after the review of batch DF).** It is NOT a one-time
change: `recalculateModifiers` replays every occurred event (`CvCity.cpp` 22364-22371) without clearing the city's
properties (22200), so the amount is added AGAIN on every recalculation - after every install, patch or the
player's own "recalculate" - and a capital would be drained or filled again and again. Change Preparedness through a
building or through Python only. Nothing staged in round 8 uses the event form. The original text is kept for the
record:

**An event choice that changes it.** In an `<EventInfo>`: `<Properties><Property><PropertyType>PROPERTY_HZ_PREPAREDNESS</PropertyType><iPropertyValue>200</iPropertyValue></Property></Properties>`
(one-time addition to the event's city, `CvCity.cpp` 18788; read `CvInfos.cpp :: CvEventInfo::read` 23711). The value then decays like
any other (3 percent a turn), so +200 is a lesson that fades over about 30 turns. Keep it between -300 and +300.
An `<EventInfo>` has NO property prerequisite of its own (`CvEventInfo::read` reads no BoolExpr - grep of
`BoolExpr::read` in the DLL) - a choice can only differ by a building in the city or through Python.

**Building construction gate (pure XML).** `PrereqMinProperties` in a `<BuildingInfo>` (same shape as above;
`CvBuildingInfo.cpp` 2979, tested `CvCity.cpp` 2788-2789) or a `ConstructCondition`:
`<ConstructCondition><Greater><PropertyType>PROPERTY_HZ_PREPAREDNESS</PropertyType><Constant>299</Constant></Greater></ConstructCondition>`
(`IntExpr.cpp :: IntExpr::read` 292-298, `IntExprProperty::evaluate` 406-409). Both are one-time gates for
building it, not upkeep. Trap: `IntExprProperty` resolves the Type at read time (`GetInfoClass`, not delayed) -
fine in buildings and events, because PropertyInfos load first (`CvXMLLoadUtilitySet.cpp` 796 before 833 / 883).

**Python (2.4 syntax, in the game):** the binding exists.

```python
iProp = CyGlobalContext().getInfoTypeForString("PROPERTY_HZ_PREPAREDNESS")
iValue = pCity.getProperties().getValueByProperty(iProp)     # 0 when the city never had any
iChange = pCity.getProperties().getChangeByProperty(iProp)   # last turn's change
```

`CyCity.getProperties` is exposed in `CvPythonCityLoader.cpp` 411 (returns `CvProperties`); `getValueByProperty` /
`getChangeByProperty` in `CyPropertiesInterface.cpp` 24 and 27 (`CvProperties.cpp` 101-117: a missing entry reads 0).
Live use of the same call: `Assets\Python\EntryPoints\CvRandomEventInterface.py` 6368 (flammability). Guide 11:
stories reach it only through DA's wrapper `hzCrescendoPrepared` - ask the coordinator.

## 5. What NOT to do

* No `PropertyPropagator` / diffusion of Preparedness anywhere (cost, guide 9.1).
* No `GameObjectType` on a building's source (a specialist's takes `GAMEOBJECT_CITY`, section 2); no source on a
  mass specialist.
* No negative sources (only city size lowers it), no `PROPERTYSOURCE_DECAY` of your own (YP owns the one decay).
* No `PropertyInfo` merge entry for Preparedness in another batch.
