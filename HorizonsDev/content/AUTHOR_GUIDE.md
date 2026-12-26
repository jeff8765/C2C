# Horizons content pack — author guide (buildings and wonders)

You are writing new content for **Caveman2Cosmos (C2C)**, a huge Civilization IV: Beyond the Sword mod,
as part of an add-on module called **Horizons**. Nobody can launch the game to test your work, so it has
to be right by construction: copy the patterns of content that is already live in the mod, and pass the
static validator described below.

## Paths

| what | where |
|---|---|
| mod root (`MOD`) — **read-only for you** | `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos` |
| scratch root (`S`) | `C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad` |
| your output folder | `S\staging\<BATCH>\` (create it; write nothing anywhere else) |
| assignments (your rows are the ones whose `batch` column is your batch code) | `S\content\assignments_costed.tsv` |
| validator | `python S\tools\hz_validate.py S\staging\<BATCH>` |
| existing building names / Types (collision lists) | `S\survey\all_building_names.txt`, `S\survey\all_building_types.txt` |
| per-era statistics of existing wonders (tag usage, typical values) | `S\survey\wonder_tag_usage.tsv`, `S\survey\answers_AD.txt` (verbatim example wonders per era) |
| every live building, with class / tech / era / cost | `S\survey\buildings_all.tsv` |

Core building XML to learn from (`MOD\Assets\XML\Buildings\`): `GreatWonders_CIV4BuildingInfos.xml` (World Wonders),
`NationalWonders_CIV4BuildingInfos.xml`, `Regular_CIV4BuildingInfos.xml` (4.7 MB — search it, do not read it whole).
Text: `MOD\Assets\XML\GameText\Buildings_CIV4GameText.xml`. Techs: `MOD\Assets\XML\Technologies\CIV4TechInfos.xml`.
These files are full of commented-out entries — never copy from inside `<!-- -->`.
The machine is slow at starting processes: prefer the Grep/Read tools over shell loops, and batch your work.

## Files you produce (exact names; `<BATCH>` is your batch code, e.g. `HP`)

```
S\staging\<BATCH>\Modules\Horizons\Horizons_<BATCH>_CIV4BuildingInfos.xml
S\staging\<BATCH>\XML\GameText\Modules\Horizons\Horizons_<BATCH>_CIV4GameText.xml
S\staging\<BATCH>\notes_<BATCH>.md        (short: design decisions, anything you were unsure of, deviations)
```

Building file skeleton (tabs for indentation, `\n` or `\r\n` line ends, **ASCII only**):

```xml
<?xml version='1.0' encoding='UTF-8'?>
<!-- Horizons module, batch <BATCH>: one line saying what is in here -->
<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">
	<BuildingInfos>
		<BuildingInfo>
			...
		</BuildingInfo>
	</BuildingInfos>
</Civ4BuildingInfos>
```

Text file skeleton (this one IS schema-validated by the game — keep exactly this shape, `Tag` then `English`, nothing else):

```xml
<?xml version='1.0' encoding='UTF-8'?>
<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">
	<TEXT>
		<Tag>TXT_KEY_BUILDING_HZ_EXAMPLE</Tag>
		<English>Example Name</English>
	</TEXT>
</Civ4GameText>
```

## Naming (the validator enforces all of it)

* `Type` exactly as assigned: `BUILDING_HZ_<NAME>`.
* Text keys: `TXT_KEY_<Type>` (name), `TXT_KEY_<Type>_PEDIA` (Civilopedia), `TXT_KEY_<Type>_STRATEGY` (Strategy).
* `<ArtDefineTag>ART_DEF_<Type></ArtDefineTag>` — e.g. `ART_DEF_BUILDING_HZ_NEWGRANGE`. Do not write art-define XML; it is generated later.
* World and National Wonders also get `<MovieDefineTag>ART_DEF_MOVIE_HZ_<NAME></MovieDefineTag>` (splash screen; generated later). Ordinary buildings get none.
* English names exactly as assigned (ASCII; the validator rejects names already used by an existing building).

## What every entry needs

Tag order is free (the loader reads tags by name), but follow the order of the core examples for readability.

Required on everything:
`Type`, `MapCategoryTypes` (these are Earth buildings: one `<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>`),
`Description`, `Civilopedia`, `Strategy`, `Advisor`, `ArtDefineTag`, `PrereqTech` (as assigned), `iCost` (as assigned — it follows
the mod's own cost table and the validator rejects anything else), the four `iCost*Modifier` ratings as the core examples use them,
`iHurryCostModifier` (100 unless a same-era example suggests otherwise), a `Flavors` block for the AI, and real effects.

World Wonders additionally: `<iMaxGlobalInstances>1</iMaxGlobalInstances>`, `MovieDefineTag`, `<iConquestProb>100</iConquestProb>`,
`fVisibilityPriority`, `iAsset`, and usually `bNukeImmune` — mirror what the same-era wonders in `answers_AD.txt` carry.
Ordinary buildings: no `iMax*Instances`; mirror same-era ordinary buildings in `Regular_CIV4BuildingInfos.xml`
(look at 3–4 that unlock within a few tech columns of yours and stay inside their range of effects and tag choices).

## Design rules

1. **Stay inside the envelope of existing content of the same era and class.** Before writing a batch, read at least four live
   wonders (and four ordinary buildings if you have any) from the same era and note the size of their numbers. Where you are
   unsure, be slightly weaker rather than stronger. A wonder should be worth building for one clear reason, not for five.
2. **Each building's effect must express what the thing actually was.** A sea-crossing wonder helps coastal trade or naval
   experience; a law code lowers crime or maintenance; an observatory gives research and scientists. Use the mod's property
   system where it fits (`PropertyManipulators` with `PROPERTY_CRIME`, `PROPERTY_DISEASE`, `PROPERTY_EDUCATION`, `PROPERTY_TOURISM`,
   `PROPERTY_FLAMMABILITY`, `PROPERTY_AIR_POLLUTION`, `PROPERTY_WATER_POLLUTION` — copy the exact block shape from live examples).
3. **Vary the mechanics across your batch** — do not give every wonder "+culture, +great people". Look for the best-fitting live
   mechanic: specialist slots or free specialists, yield or commerce changes and modifiers, happiness or health (city, area or
   global), trade routes, defence, unit-combat or domain experience, free building in every city, great-people points of a fitting
   type, production bonus with a resource, cheaper upgrades, war weariness, worker speed, maintenance and so on. Only use a tag
   after you have found it in at least two live buildings and understood from them (and from the pedia help it produces) what it does.
4. **Only tags and nesting that live content already uses.** The validator rejects any tag path that is not used at least twice by
   live buildings, and any identifier (tech, building, bonus, unit, specialist, promotion, sound, flavour ...) it does not know.
   That catches typos; it cannot catch a real tag used with the wrong meaning or a wrong order of values inside a list — that is your job.
   Positional lists: `CommerceChanges`/`CommerceModifiers` are gold, research, culture, espionage; `YieldChanges`/`YieldModifiers`
   are food, production, commerce. Trailing zeros may be omitted, leading ones may not.
5. **Requirements keep wonders from being free power.** Use a few sensible gates the way core wonders do: `iPrereqPopulation`,
   a required building in the city (`PrereqInCityBuildings`, `PrereqOrBuildings`), a resource (`Bonus`, `PrereqBonuses`), a coast or
   river requirement (find how live buildings express it), `PrereqAmountBuildings` for "N of building X in the empire".
   Every building, bonus or tech you reference must be reachable no later than your building's own tech (the validator warns about
   building prerequisites that unlock later). Do not reference other new `BUILDING_HZ_*` buildings from another batch.
   Never gate on religion, civilization or state-religion tags.
6. `ObsoleteTech` is optional. Early wonders in the mod often obsolete (see the examples); if you set one it must be an enabled
   tech well after the prerequisite. Ordinary early-era buildings in this mod usually either obsolete or are replaced; give your
   ordinary buildings an `ObsoleteTech` consistent with similar live buildings unless staying forever is clearly right.
7. No Python-dependent effects, no new resources, no new units, no references to disabled techs (the validator checks).
   No `<Help>` tag.
8. Sounds: only `ConstructSound` values that existing buildings use (optional).

## Text

* ASCII only (no accents, no curly quotes, no long dashes — write `-`). No `%` character (write "percent"). No `<`, `>`, `&`.
* **Name**: as assigned.
* **Civilopedia** (`_PEDIA`): 90–160 words of accurate, concrete history — what it was, when and where, why it matters.
  Plain prose, no markup, no game mechanics. Do not invent facts; if a detail is uncertain, leave it out.
* **Strategy** (`_STRATEGY`): one or two sentences telling the player what the building is good for in play and when to want it.
  Describe effects in words; do not quote numbers.

## Validate, then self-review

Run `python S\tools\hz_validate.py S\staging\<BATCH>` until it reports `ERRORS: 0`. Read every WARN and either fix it or explain it in
your notes file. Then re-read your whole building file once as a sceptical reviewer, checking for each entry: does the effect match
the theme; is every number inside the same-era envelope; is any list positional order wrong; is anything accidentally global or
permanent that should be local. Fix what you find.

## Report back

When done, reply with: the three file paths, the validator's final summary lines, a table of your buildings
(name, class, tech, one-line effect summary), and an honest list of anything you are not sure about. Keep it compact.
