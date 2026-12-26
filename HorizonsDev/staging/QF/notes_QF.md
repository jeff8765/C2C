# Batch QF - Follies (round 4 "Curiosities")

12 new buildings: 10 World Wonders, 2 National Wonders, Classical to Stellar. New files only; nothing existing is edited.

| file | content |
|---|---|
| `Modules\Horizons\Horizons_QF_CIV4BuildingInfos.xml` | 12 `BUILDING_HZ_*` entries |
| `XML\GameText\Modules\Horizons\Horizons_QF_CIV4GameText.xml` | 36 keys (name, `_PEDIA`, `_STRATEGY`) |
| `art_requests_QF.tsv` | header + 24 rows (icon + splash per wonder) |
| `_work\gen_qf.py` | generator: all three files come from its one table (SPEC, T, A) - edit there, then `python gen_qf.py`; it self-checks ASCII, pedia 90-160 words, strategy at most two sentences and no digits, techs enabled, obsolete tech later than prereq |
| `_work\val_batch.txt`, `_work\val_tree.txt` | last validator outputs |

## Validator

Batch alone (`python tools\hz_validate.py staging\QF`):

    new buildings: 12 (WW 10, NW 2, regular 0); events: 0; triggers: 0; text keys: 36
    ERRORS: 0   WARNINGS: 0

Whole tree (`python tools\hz_validate.py staging`, with QA QC QH QP QZ staged as of 2026-11-12):

    new buildings: 334 (WW 171, NW 30, regular 133); events: 486; triggers: 155; text keys: 2528
    ERRORS: 0   WARNINGS: 6

The six warnings belong to other batches (LD: two leader names shared with great-person units; QZ: four
event-only memorial buildings without PrereqTech). No QF name or Type clashes with the base mod, rounds 1-3 or the
round-4 batches; none of my subjects appears in QA / QC / QH / QP / QZ / QG texts.

## The follies

Earth costs are the validator's cost table (base of the tech column x6 for a World Wonder, x2 for a National
Wonder). Russell's Teapot is an orbital World Wonder and takes the round-3 house cost of its column (x128 = 35,755,
the same as OW's Sunlight Commons at that column), `iHurryCostModifier` 10000, `iAsset` 20, ratings 3/0/1/2, no
`bNukeImmune`, as OW does.

| # | name | class | era / tech (x) | cost | the one effect (+ frame) | gate | the joke |
|---|---|---|---|---|---|---|---|
| 1 | Tomb of Eurysaces the Baker | WW | Classical / Concrete (36) | 1,458 | +1 culture on every Bakery and Food Manufacturing District you own (culture 2 doubling, tourism 3, 1 Merchant point) | Bakery or its replacement in the city; pop 3 | a baker so proud of bread that his tomb advertises it - every bakery becomes a little monument |
| 2 | The Bronze Immortal | WW | Classical / Ancient Medicine (36) | 1,458 | +2 health; Jade gives +2 health in this city (culture 2 doubling, tourism 3, 1 Great Doctor point); obsolete at Medicine (x67) | pop 3 | the elixir of immortality turns out to be two points of health, and powdered jade becomes medicine |
| 3 | Nero's Revolving Dining Room | WW | Classical / Waterwheels (40) | 1,680 | +3 happiness and +25 percent maintenance in the city (culture 3 doubling, tourism 4, 1 Artist point) | Palace or Forbidden Palace in the city | "at last housed like a human being" - at a price |
| 4 | The Crooked Spire | WW | Medieval / Architecture (44) | 1,920 | crime -20 per turn in the city (culture 3 doubling, tourism 4, 1 Great Engineer point) | pop 3 | all the crookedness in town went into the spire (and engineers still study what not to do) |
| 5 | Trick Fountains of Hellbrunn | WW | Renaissance / Free Artistry (52) | 2,550 | +2 happiness here and +1 happiness in the capital (culture 3 doubling, tourism 6, 1 Artist point) | fresh water; pop 3 | the guests get soaked, the host on his dry seat enjoys it most |
| 6 | The Dunmore Pineapple | WW | Renaissance / Botany (58) | 3,210 | +1 gold for each of 13 fruits the city has (culture 3 doubling, tourism 4, 1 Merchant point) | any one fruit (continuous); pop 3 | the story goes that pineapples were hired out by the day; fruit you only look at pays |
| 7 | Ornamental Hermitage | NW | Industrial / Romanticism (62) | 1,260 | +1 happiness in every city with an active Tavern, Pub or Dive Bar (culture 2, tourism 2) | a Tavern, Pub or Dive Bar in the city | the hired hermit, the story goes, was spotted drinking in the local pub |
| 8 | Sarah Winchester's House | WW | Industrial / Electricity (67) | 4,620 | espionage defence +30 in the city, 2 Great Spy points (culture 3 doubling, tourism 6) | pop 3 | enemy spies get lost on the stairs to the ceiling |
| 9 | Cheval's Ideal Palace | WW | Industrial / Impressionism (68) | 4,800 | workers build 20 percent faster in all cities (culture 4 doubling, tourism 5, 2 Artist points) | Post Office in the city; pop 3 | if a postman with a wheelbarrow could build a palace, your workers can hurry |
| 10 | The Big Duck | NW | Atomic / Consumerism (74) | 2,060 | a free Flocks of Duck (+1 food, +1 culture) in every Earth city (+2 gold, +2 culture, tourism 4 here) | none (on purpose, see below) | a giant concrete duck that sold ducks attracts real ducks |
| 11 | Rock Garden of Chandigarh | WW | Atomic / Recycling (82) | 8,850 | +2 culture on every Recycling Center you own; air and water pollution -10 here (culture 6 doubling, tourism 8, 2 Artist points) | Recycling Center in the city; pop 3 | waste becomes culture |
| 12 | Russell's Teapot | WW (orbital, deep space) | Stellar / Cosmic Perspective (128) | 35,755 | +1 happiness and +1 health in all cities, culture 20 | deep-space colony core in the city, inner Solar System in reach | an effect nobody can observe; the splash is an empty starfield with a teapot almost too small to see |

Every folly carries the same light frame, deliberately at or below the same-era live envelope: culture 2-6 that
doubles after 1000 years (Earth) or a flat 20 (orbit), tourism 2-8, at most 2 Great People points, and ONE effect
that is the joke. `bNukeImmune` only where the real thing still stands (not the lost Bronze Immortal, not Nero's
ruin, not the National Wonders). No `bTeamShare` anywhere (follies stay a little weaker than ordinary wonders).
No religion, civic, civilization or Python gates; no `<Help>`; no references to other batches' `BUILDING_HZ_*`.

## Engine checks (DLL source `engine\c2c\Sources`)

* `GlobalBuildingExtraCommerces` (Eurysaces, Rock Garden): `CvCity::processBuilding` 5125 ->
  `CvPlayer::changeBuildingCommerceChange`, player-wide per building of that type. Eurysaces lists the Bakery and
  its replacement (Food Manufacturing District, the Bakery's `ObsoletesToBuilding`), so the bonus survives the
  replacement; the Recycling Center has no replacement.
* `BuildingHappinessChanges` (Hellbrunn: Palace; Hermitage: Tavern, Pub, Dive Bar): `CvPlayer::processBuilding`
  7593 -> `changeExtraBuildingHappiness`; `CvCity::updateExtraBuildingHappiness` adds it in every city that has the
  building and where it is not disabled. A replaced building is disabled (`setHasBuilding`, ~14332), so a city with
  both a Tavern and the Pub that replaced it gets +1, not +2. The Palace exists once, so Hellbrunn's +1 lands in the
  capital only.
* `BonusCommercePercentChanges` (Pineapple): flat commerce in hundredths for every listed bonus the city has
  (`CvCity::getBuildingCommerceByBuilding` 12219-12224); 100 = +1 gold per fruit. Same shape as the live Bakery
  and Mint of Potosi entries.
* `BonusHealthChanges` (Bronze Immortal: Jade +2): city-local, applied while the city has the bonus
  (`processBuilding` ~4990). Jade trades from TECH_CARVING (x7), long before the wonder.
* `FreeBuilding` (Big Duck -> Flocks of Duck): `CvPlayer::changeFreeBuildingCount` -> `CvCity::setFreeBuilding` in
  every city, which checks only "not already built, not obsolete, `isValidBuildingLocation`" (map category, water,
  terrain, fresh water). Flocks of Duck is an Earth building with no location tags, no ObsoleteTech and no
  continuous requirement (its `PrereqOrBuildings` only gates construction), so every Earth city of the owner gets
  +1 food and +1 culture; a city that already has a flock keeps its own. Same pattern as the live National Zoo,
  National Library Service, Department of Water (free Zoo / Library / Water Pipes). The Duck has no
  `iPrereqPopulation` or resource gate on purpose: a disabled wonder would take the free flocks away again.
* `iEspionageDefense` (Winchester): city-local; `CvPlayer` ~16369 multiplies the cost of every mission against that
  city by (100 + modifier). Live World Wonders give 20-30; 30 here.
* `iMaintenanceModifier` (Nero, +25): city-local percent on the city's maintenance; positive values are live (the
  Guild National Wonders carry +5). `iWorkerSpeedModifier` (Cheval, 20): player-wide; live 15-50.
* Continuous gates used: `iPrereqPopulation` 3 (as most live Classical-Renaissance wonders), `bFreshWater`
  (Hellbrunn; fresh water does not disappear), `PrereqBonuses` = any one of 13 fruits (Pineapple; all twelve crop
  fruits trade from TECH_GATHERING, x2, plus manufactured Fruit from orchards). Construction-only gates:
  `PrereqOrBuildings` (Bakery chain, Palace / Forbidden Palace, Tavern / Pub / Dive Bar), `PrereqInCityBuildings`
  (Post Office, Recycling Center, deep-space colony core), `PrereqOrTerrain` (inner Solar System in reach).

## Design decisions

* **Subjects.** Eleven from the brief's list; one swap-in that is on nobody's list: **The Bronze Immortal**, Emperor
  Wu of Han's dew-catching statue (a real folly with a documented end: Weilue on the move of AD 237, Li He's poem),
  which gives the Classical era a third folly and the batch a non-European early one. Left out from the list:
  Bomarzo (no effect that was more than "+culture"), Desert de Retz and Hameau de la Reine (two more 18th-century
  garden follies next to the Hermitage and the Pineapple), Lucy the Elephant (the Big Duck tells the same joke and
  gave architecture a word), Watts Towers and Las Pozas (two outsider-art follies are enough: Cheval and Nek Chand),
  the Moon Museum, Humanity Star and Orbital Reflector (the teapot is the space folly; the Humanity Star's best joke
  would have been an early ObsoleteTech, a trap for the player).
* **Spread.** Classical 3 (x36, x36, x40), Medieval 1 (x44), Renaissance 2 (x52, x58), Industrial 3 (x62 NW, x67,
  x68), Atomic 2 (x74 NW, x82), Stellar 1 (x128). The player's game is in the Ancient era, so the weight is early; no
  real folly fits Prehistoric or Ancient (the team-lead's brief said Classical to Stellar). Information, Nanotech and
  Transhuman are empty.
* **Names.** "Sarah Winchester's House" rather than "Winchester Mystery House" (the attraction's name is a business
  name, and Winchester alone is a firearms brand; the pedia names the estate's own name, Llanada Villa). "The Big
  Duck" is the landmark's own name (listed building owned by Suffolk County), not a brand. "Ornamental Hermitage"
  does not collide with the live World Wonder "Hermitage" (museum, x59). "The Bronze Immortal" does not collide with
  the Persian Immortal unit (validator name check is on the whole name).
* **Mechanics vary**: culture per building (Eurysaces, Rock Garden), health plus a resource turned medicine
  (Immortal), happiness with a price (Nero), crime (Spire), happiness here and in the capital (Hellbrunn), gold per
  resource (Pineapple), happiness per building (Hermitage), espionage defence and spies (Winchester), worker speed
  (Cheval), free building everywhere (Duck), empire happiness and health (Teapot).

## Fact check (2026-11-12)

Two independent passes: my own (Wikipedia plus press / heritage pages: AP 2009 report on the Palatine find,
Hellbrunn visitor pages, Big Duck and Rock Garden press) and a delegated per-claim check (Wikipedia, zh.wikisource
Sanguozhi with Pei Songzhi's notes, hellbrunn.at, Landmark Trust, Gordon Campbell's The Hermit in the Garden as
reviewed, fr.wikipedia, India's official tourism site, and the Russell Collected Papers vol. 11 PDF). Corrections
made: Eurysaces' openings are "kneading basins or grain measures", his freedman status only probable, the frieze
starts with grain delivered (not bought), and the breadbasket inscription is only "probably his" (found beside the
tomb in 1838); the Crooked Spire's 45-degree twist is what makes the tip lean 2.9 m, and the lead was added in the
17th century (the herringbone-lead detail was dropped); the Wei-era move took "the old Han bronzes" - the heavy
figures abandoned at Bacheng were probably Qin Shi Huang's colossi, not the dew immortal, so the text no longer
says the immortal itself was left behind, and gives no year (237 in the Weilue, 233 in Li He's preface); the
Pineapple's stone fruit was probably added after the earl's return in 1776, its height is given only as "taller
than a house" (sources say 37, 46 or 53 feet), and the hire story is "by the day" (the only source, Fran Beauman,
says confectioners hired pineapples out by the day); the Painshill hermit is told as a legend, the fee as
"hundreds of guineas" (versions say 500 or 700 guineas or 700 pounds), and the text now says no advertisement has
been found; Cheval's inscription says "years of trials" (33 ans d'epreuves); Sarah Winchester built for about
twenty years, not until her death (after 1906 only repairs), and the doors and stairs to nowhere are partly damage
of the 1906 earthquake; the Big Duck's builders, Model T tail lights and two later moves are in; no year is given
for Learning from Las Vegas (first edition 1972, revised 1977); the Rock Garden's start is "the late 1950s"
(sources give 1952 to the early 1960s, most 1957).

A second fact-check pass (relayed by the coordinator, 2026-11-12) led to ten more text fixes, all applied: the
Rock Garden gives no present acreage (sources say 18 to 40 acres) and Nek Chand first gathered stones and scrap
(late 1950s) before building; Emperor Wu died "at nearly seventy" (birth year only, so 68 or 69) and the dew plate
broke "as it was being moved"; the Painshill terms follow the 1852 account (beard and nails, not hair), "many
fashionable" gardens had hermitages (not "no garden was complete without"), and the three weeks and the pub are
"it is said" / "in the version Painshill tells", also in the strategy line; the Crooked Spire's causes are "the
usual explanations", with the sun's part only "perhaps"; Winchester's earthquake "wrecked" the tower (it was
demolished later); the Pineapple's 1761 date is "carved over its arch" of a pavilion standing among the urn
chimneys (which came after 1776), not "above" them.

## Uncertainties

1. **Stories told as stories.** The Painshill hermit's terms go back to a retelling first known from 1852; Gordon
   Campbell thinks the whole affair may be apocryphal, and Painshill tells it as a legend - so does the pedia now.
   The same caution for confectioners hiring out pineapples by the day (one modern source) and for Hellbrunn's rule
   that guests could not rise before the host (tour-guide tradition, "the guides say").
2. **The Bronze Immortal.** The dew-and-jade detail is from the Sanfu huangtu (hedged as "later writers say"); which
   bronzes were left at Bacheng in the Wei move is read differently by scholars, so the pedia says only that "the
   heaviest figures" stayed behind. Li He's poem and preface (the immortal weeps as it is loaded) are certain. This
   is still the entry I would most like a second reader for.
3. **The Big Duck's free flocks.** Flocks of Duck already carries `FreeBuilding` = itself, so a player who has caught
   a wild duck and built one flock already has flocks everywhere; for that player the Duck only adds its own +2 gold,
   +2 culture and tourism. That is fine for a folly (the Duck is the no-hunting route to the same flocks), but it
   means the wonder's value varies a lot between games. If +1 food +1 culture in every Earth city looks too generous
   for an Atomic National Wonder, drop the Duck's own gold and culture rather than the flocks. Engine consequence of
   the same self-reference (`CvPlayer::changeFreeBuildingCount` 13583): every free flock adds 1 to the free count, so
   the flocks stay even if the Duck is later destroyed - exactly what a hand-built live flock already does.
4. **Nero's +25 percent maintenance** has no live World Wonder precedent (positive values exist only on the Guild
   National Wonders, +5); the AI may value the wonder a little low. In a capital the cost is small by design.
5. **Continuous gates**: the Pineapple switches off (culture included) in a city that loses every one of its 13
   fruits; Hellbrunn needs fresh water (does not change). The Bronze Immortal obsoletes at Medicine (x67) and then
   loses everything, as obsolete live wonders do.
6. **Russell's Teapot** costs the house price of its column (35,755) for a deliberately modest +1 happiness, +1
   health in all cities and 20 culture; the AI will rarely build it. Its splash request asks for an almost
   invisible teapot - the joke depends on the painter keeping it tiny.
7. **Tone.** Hellbrunn's splash shows a prince-archbishop in red; the joke is on a host's privilege, not on his
   church, and the text says so. Russell's essay is described only as being about claims and the burden of proof
   (its title is left out) so that the teapot cannot read as mockery of belief. Eurysaces' wife "laid to rest in a
   breadbasket" is the one death-adjacent line in the batch, told tenderly.
8. **Era gaps.** Nothing in Information, Nanotech or Transhuman; the brief's space follies other than the teapot
   were left out on purpose (see Design decisions).

## Core-file changes needed

None.
