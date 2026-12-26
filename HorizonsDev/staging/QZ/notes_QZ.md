# Horizons batch QZ - famous animals (round 4 "Curiosities")

14 one-time random event triggers, one true animal story each (Prehistoric to Information, 6 of 14 in the first three
eras), 45 events (42 button choices + 3 chance follow-ups), 4 memorial buildings that no city can build and exactly
one event choice can grant, 88 text keys, 18 picture requests. Pure XML, no Python hooks, no core file changes.

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_QZ_CIV4EventTriggerInfos.xml` | 14 triggers, grouped by era |
| `Modules\Horizons\Horizons_QZ_CIV4EventInfos.xml` | their 45 events |
| `Modules\Horizons\Horizons_QZ_CIV4BuildingInfos.xml` | 4 memorial buildings (`<iCost>-1</iCost>`, no PrereqTech) |
| `XML\GameText\Modules\Horizons\Horizons_QZ_CIV4GameText.xml` | 88 keys (English) |
| `art_requests_QZ.tsv` | 14 `event` rows (256x256, item `event`) + 4 `icon` rows (64x64, item `building`) |
| `_work\gen_qz.py` | **single source of truth.** All five files above are generated from its data block; edit there and run `python gen_qz.py` (`--table` prints the table). It refuses to finish if a batch rule is broken. Do not hand-edit the XML. |
| `_work\verify_qz.py` | independent post-emit check against the live XML and the DLL source (does not import the generator): schema order, identifiers, tech windows and building replacements, choice and follow-up rules, memorial rules, the DLL grant path, text, art rows |
| `_work\test_costless.py` | negative test of the "costs nothing" rule (the pre-fix Incitatus and geese choices must fail it) |
| `_work\*.py` (others) | survey helpers used while designing (tech table, building facts, unbuildable-building survey, validator corpus) |

Integration: the three info files go to `Assets\Modules\Horizons\`, the text file to
`Assets\XML\GameText\Modules\Horizons\`, the pictures to `Assets\Art\Event_Images\Horizons\hz_qz_<name>.dds`; the
four building icons get generated art defines (`ART_DEF_BUILDING_HZ_*`, ids `hz_riderless_mare_statue`,
`hz_sacred_goose_pen`, `hz_marble_stall`, `hz_hachiko_statue`). No core file changes.

Old saves: `CvGame::isEventActive` tests a saved list of INACTIVE triggers (`m_aeInactiveTriggers`, filled at game
start), so triggers added later are active in an existing game. The user's Ancient-era game can therefore meet the
Ancient and Classical triggers, and the honeyguide if Apiculture is not yet known; the wolf (ends at Canine
Domestication) needs a new game.

## Trigger table

All triggers: `bPickCity` (one city, named in the text), not recurring, not global, so each fires at most once per
player per game; `iPercentGamesActive` 100. "festival" = `iHappyTurns` (+1 happy for N turns), "anger" = `iHurryAnger`,
gold `bGameSpeedScale` 1 (a range a-b = `iGold` a plus up to `iRandomGold`). Windows are tech columns (x) from
`verify_qz.py`.

| # | Trigger (EVENTTRIGGER_HZ_QZ_...) | Era and window | Condition | Choices: effects | iWeight |
|---|---|---|---|---|---|
| 1 | WOLF_AT_THE_FIRE | Prehistoric, x3-16 (Controlled Fire .. Canine Domestication) | any city | throw it the bones: **1 free Subdued Wolf** / the children keep it: +1 happy, 1 anger / paint it on every shield: +60 culture | 15 |
| 2 | HONEYGUIDE | Prehistoric into Ancient, x2-22 (Gathering .. Apiculture) | a forest, jungle or savanna plot of the city (plot trigger) | leave it the wax: +1 food on that plot (the honey tree) / take everything: +25-40 gold, 50 pct follow-up "the bird remembers" (leopard): 2 anger / learn its call: +10 pct research | 15 |
| 3 | RIDERLESS_MARE | Ancient, x23-35 (Hippodrome .. Stirrup) | Hippodrome | prize to the owner, statue to her: -60 gold, **Statue of the Riderless Mare** / crown the mare: 10 festival / disqualify her: +50-80 gold, 1 anger | 20 |
| 4 | SACRED_GEESE | Ancient to Classical, x16-41 (Poultry Domestication .. Medieval Lifestyle) | Palisade, Earth Wall, Walls or High Walls | feed the geese forever: -50 gold, **Pen of the Sacred Geese** / golden litter: 8 festival / fine the sentries: +40-60 gold, 1 anger | 15 |
| 5 | BUCEPHALUS | Classical, x34-41 (Horse Breeding .. Medieval Lifestyle) | Stable or Knight's Stable | let the boy try: **1 free Subdued Horse**, 5 festival / buy him, teach the trick: -150 gold, every mounted unit (now and later) gets Sentry / sell him on: +80-120 gold | 15 |
| 6 | INCITATUS | Classical, x33-41 (Aristocracy .. Medieval Lifestyle) | Palace (capital) | the marble but not the consulship: -120 gold, **Marble Stall of Incitatus** / senators pay you to drop it: +80-120 gold / dinner in his name: -80 gold, +120 culture, 8 festival | 12 |
| 7 | DURER_RHINOCEROS | Renaissance, x51-58 (Printer's Workshop .. Zoology) | Printer's Workshop | print it as it is: +300-600 gold / see the real beast first: -300 gold, +10 pct research / hang the first print: +500 culture, 5 festival | 30 |
| 8 | BALLOON_PASSENGERS | Renaissance into Industrial, x59-72 (Hot Air Balloon .. Flight) | Palace (capital) | send up all three: 10 festival / pension the sheep: -300 gold, +1 happy / send it up empty: +10 pct research, 35 pct follow-up "pitchforks": 2 anger | 30 |
| 9 | CLEVER_HANS | Industrial, x61-69 (Industrial Lifestyle .. Psychology) | University | let the student test him: +10 pct research / grand tour: +600-1000 gold / the great square: +1000 culture, 5 festival | 30 |
| 10 | HACHIKO | Atomic, x71-86 (Atomic .. Information Lifestyle) | Railroad Station | statue while he can see it: -1000 gold, **Statue of Hachiko** / leave him in peace: 10 festival / his story in every school: +1200 culture | 30 |
| 11 | EMU_WAR | Atomic, x73-80 (Automatic Weapons .. Ecology) | a Farm plot of the city (plot trigger) | send in the machine guns: -500 gold, +1500 culture, 80 pct follow-up "the emus win": 2 anger / long fence: -1200 gold, +2 food on that farm / concede: **1 free Subdued Emu** (the regiment's mascot) | 30 |
| 12 | WOJTEK | Atomic, x71-86 (Atomic Lifestyle + Artillery .. Information Lifestyle) | Barracks, Garrison or Military Base | enlist him: -600 gold, every siege unit (now and later) gets Combat I / company badge: +1200 culture, 5 festival / a quiet zoo: +1 happy | 30 |
| 13 | MAYOR_STUBBS | Information, x90-99 (Online Community .. Nanotech Lifestyle) | any city | confirm the mayor: +1 happy / on every poster: +1500-2500 gold / office, sash, press secretary: -1000 gold, +2500 culture | 30 |
| 14 | MOON_TARDIGRADES | Information into Nanotech, x93-101 (Commercial Spaceport .. Lunar Colonization) | Commercial Spaceport | claim the first Moon colony: +2000 culture, 5 festival / send a lander to look: -1500 gold, +10 pct research / leave them be: 8 festival | 30 |

Every trigger has a choice that **costs nothing at all and can never be greyed out**: no gold cost, anger, disorder,
loss of happiness, health, population or yield, no research percent or tech gate, no culture (refused near the int32
culture ceiling), no building grant, and no chance of a follow-up that costs something. They are: wolf 1, honeyguide
1, mare 2, geese 2, Bucephalus 1 and 3, Incitatus 2, rhinoceros 1, balloon 1, Hans 2, Hachiko 2, emus 3, Wojtek 3,
Stubbs 1 and 2, tardigrades 3 (`verify_qz.py` prints this list and fails a trigger without one). Catalogue
cross-check fix: Incitatus had none (the senators' bribe carried 2 anger) - choice 2 now pays a smaller +80-120 gold
with no anger; under the stricter rule the geese had none either (the litter gave culture) - the golden litter is now
an 8-turn festival.

## Memorials (event-only buildings)

| Building | Name | Granted by (only) | Effects | The joke |
|---|---|---|---|---|
| BUILDING_HZ_RIDERLESS_MARE_STATUE | Statue of the Riderless Mare | RIDERLESS_MARE choice 1 (-60 gold) | +1 happy, +2 culture, +2 XP for mounted units trained there | the mare won without a rider; riders who touch her hoof fall off less |
| BUILDING_HZ_SACRED_GOOSE_PEN | Pen of the Sacred Geese | SACRED_GEESE choice 1 (-50 gold) | +1 happy, +1 culture, +5 espionage defense | the geese heard what the sentries and dogs missed |
| BUILDING_HZ_MARBLE_STALL | Marble Stall of Incitatus | INCITATUS choice 1 (-120 gold) | +1 happy, +3 culture, **-1 gold** | purple blankets do not pay for themselves |
| BUILDING_HZ_HACHIKO_STATUE | Statue of Hachiko | HACHIKO choice 1 (-1000 gold) | +1 happy, +3 culture, +1 trade route | the statue is Tokyo's favorite meeting place |

Each is a regular building: `MAPCATEGORY_EARTH`, `iCost` -1, no PrereqTech, no ObsoleteTech, no prerequisite or
continuous condition of any kind, `iConquestProb` 100 (statues stay with the city), `bNukeImmune`, `iAsset` 1.

### How the live mod makes a building that cannot be built, and why the event grant works (verified in the DLL source)

* **Live pattern: no `<iCost>`.** 698 live buildings carry no `iCost` (survey column `NOT_BUILDABLE(no iCost tag)`):
  `SpecialBuildings` (Academy, achievements, civic effects, crime/education effects ...), `zFolklore`, `zAnimals`,
  `zProviders`, `zCultures`. `CvBuildingInfo::read` reads `iCost` with default -1, and
  `CvPlayer::canConstructInternal` returns false for cost -1 unless `bIgnoreCost`; `CvCity::canConstruct` defaults
  `bIgnoreCost` to false, and only `CvUnit::canConstruct` passes true (subdued animals and great people building the
  buildings listed in their own `<Buildings>`). The memorials are listed by no unit, so no city and no unit can ever
  build them.
* **Why `<iCost>-1</iCost>` instead of no tag:** the Horizons validator errors on a building without `iCost`
  ("could never be constructed"). The DLL reads the explicit -1 exactly like the missing tag. With no PrereqTech the
  validator's cost table is not applied; it warns "no PrereqTech" four times (accepted, see below).
* **The grant path:** `CvPlayer::applyEvent` -> `canDoEvent` -> `CvCity::canApplyEvent` (for a positive
  `iBuildingChange` it only requires that the city does not have the building yet) -> `CvCity::applyEvent` ->
  `changeHasBuilding(eventBuilding, true)` -> `setHasBuilding(.., true, owner, year)` -> `processBuilding(+1)`. No
  cost, tech or `canConstruct` test anywhere on that path; the grant is skipped on modifier replays
  (`!adjustModifiersOnly`), and the building then lives in the city's building list like any other.
* **It stays on:** `CvCity::checkBuildings` switches a building off only for replacement, missing bonuses, war,
  civics, power, fresh water, population and banned religion. The memorials have none of these.
* **Live precedent:** `EVENT_CONTROVERSIAL_PHILOSOPHER_3` grants `BUILDING_ACADEMY`, which has no `iCost`, by the same
  `Building` + `iBuildingChange` 1. `verify_qz.py` re-checks all of the above in the source text on every run.
* AI and help text: `CvPlayerAI::AI_eventValue` values a cost -1 building at 300 x hammer percent (so AI players take
  the memorial when they can pay); `CvGameTextMgr` shows "TXT_KEY_EVENT_BONUS_BUILDING" with the memorial's name.

## Free units: subdued animals

Three choices give one subdued animal (`UNIT_SUBDUED_WOLF`, `_HORSE`, `_EMU`: `UNITCOMBAT_SUBDUED`, `iCost` -1, Earth
only). `CvCity::applyEvent` spawns event units in the picked city with the unit's default AI (`initUnit`, not repeated
on replays). No live event grants a subdued animal yet; the FreeUnit path does not care about cost (core events grant
great people the same way). What they are good for, from their own `<Buildings>` lists: the wolf can found a Military
Standard (Animal mascot), Governor's Pets and, after Canine Domestication, Dog Kennels, Dog Breeder or a Hunting /
Herding / War Dog Trainer; the horse a Horse Breeder, Herd (Horse) or Military Standard; the emu a Zoo, bird or
herbivore enclosure, Herd (Ratite) or Folklore building (the Military Standard goes obsolete at Aviation, x74, early
in the emu window).

## Design decisions

1. **True stories, set in the player's city.** Every popup retells the real story with the real animal's name (Aura,
   Bucephalus, Incitatus, Hans, Hachiko, Wojtek, Stubbs) and leaves people unnamed ("the ruler's young son", "a retired
   schoolmaster"); the four memorial pedias tell the history with names, dates and sources. Legends are marked as
   such: "the old women say" (honeyguide revenge), "it is whispered" (Incitatus as consul, from Suetonius' "it is
   said"), "they swear" (Wojtek's shells), "the story goes" (Stubbs' write-in election), "Nobody can say" (tardigrades).
   Sources: Pausanias 6.13.9 (Aura), Livy 5.47 and Plutarch (geese), Plutarch's Alexander 6 (Bucephalus), Suetonius'
   Caligula 55 (Incitatus), the 1515 Lisbon rhinoceros and Durer's woodcut, the Versailles flight of 19 September 1783
   (sheep, duck, rooster) and the Gonesse balloon attacked with pitchforks (August 1783), von Osten and Pfungst (Hans),
   Hachiko 1925-35, the Emu War 1932, Wojtek 1942-47, Stubbs 1997-2017, the Beresheet lander 2019.
2. **Tone.** No story is about an animal's death: the rhinoceros' shipwreck, Hachiko's and Wojtek's later lives,
   Jumbo, Laika and Felicette are left out. The Emu War is told as the emus' victory (no kill counts, nobody hurt in
   the picture). Follow-ups are comic, not cruel (a leopard the gatherers outrun, farmers with pitchforks, newspapers).
3. **Subjects and overlaps.** Checked against the live GameText, rounds 1-3 and the staged QA / QH files: no other
   event on these subjects. The Montgolfier Workshop (round 1) mentions the 1783 animal flight in one pedia sentence;
   the event is about the passengers, not the workshop. Dropped from the guide's list for space: Hanno (the rhinoceros
   covers the same papal menagerie), Jumbo, Balto, Greyfriars Bobby (Hachiko is the dog who waited), Robot of Lascaux,
   Unsinkable Sam, Felicette, Arabella, Paul the octopus. Added from outside the list: the honeyguide (a documented
   bird-human partnership), Aura (Pausanias) and the Capitoline geese (Livy), to put weight on the early eras.
4. **Gates and windows.** Every trigger has `ObsoleteTechs`; gates are buildings the story needs (Hippodrome, walls,
   stables, palace, printer, university, station, barracks, spaceport), a plot (forest for the honeyguide, a farm for
   the emus) or techs. Any-of building lists include the replacement chain inside the window (Stable -> Knight's Stable,
   Palisade -> Earth Wall -> Walls -> High Walls, Barracks -> Garrison -> Military Base); `verify_qz.py` fails a
   trigger whose required building can be replaced by an unlisted one inside its window. Two windows end on a joke:
   the riderless mare at Stirrup, the Emu War at Ecology.
5. **Engine rules** (memory note `c2c-event-authoring-gotchas.md`): city effects only through `bPickCity` (on trigger
   and every event); no `BuildingExtraHappies/Healths`, `iFood`, `iFoodPercent`, building-specific bonuses or Python;
   permanent effects (happy, plot yields, promotions, memorials) only on these one-time triggers; one choice per
   trigger that costs nothing at all (see above); follow-ups one level deep, always applicable, each with a `LocalInfoText`; `PlotExtraYields` only on the
   two plot triggers (elsewhere they would land on the city tile); `iTechPercent` at most 10 and never near the
   Kardashev capstone (latest window ends at x101).
6. **Player-wide promotions** (two, both paid, both once per player): Bucephalus gives Sentry to mounted units (the
   same unit combat and promotion as the core horse-whispering quest, `EVENT_HORSE_WHISPERING_DONE_2`); Wojtek gives
   Combat I to siege units (core `EVENT_RIFLED_CANNON_1` gives Combat I to cannons). `setFreePromotion` makes them
   apply to later units too.
7. **Magnitudes** stay inside the round-2 bands from same-era core events (EE / EL notes): gold Prehistoric up to 40,
   Ancient 90, Classical 240, Renaissance 1000, Industrial 1800, Atomic 2500, Information 5000; culture bursts 60-150
   early, 500-2500 late; research 10 percent; permanent happiness +1; anger 1-2; festival 5-10 turns. Memorials: +1
   happy and +1 to +3 culture plus one small extra.
8. **Weights**: 12-20 for the early triggers (core early one-time triggers use 5-30; EE used 10-20), 30 for the later
   ones (EL used 30-45). Each is rare: an event fires in roughly one turn in ten to fourteen per player, shared among
   every eligible trigger.

## Things I am not sure about

* **The four "no PrereqTech" warnings** are deliberate: a memorial has no build path, and a PrereqTech would make the
  validator apply its cost table to `iCost` -1. The memorials therefore show up in the pedia without a tech. If the
  coordinator prefers a PrereqTech for pedia placement, the validator needs an exemption for `iCost` -1.
* **Explicit `<iCost>-1</iCost>` is new in the mod** (live unbuildable buildings omit the tag). It is equivalent by
  the DLL's read default; I found no code that treats an explicit -1 differently.
* **Per player, not per world.** Every civilization (AI included) can have its own Bucephalus or Hachiko. The AI
  always takes the memorial or the free animal when it can (they score 300 / 200 x hammer percent in
  `AI_eventValue`). `bGlobal` on the triggers would make each story unique in the world but rarer for the human.
* **Narrow or rare windows:** the riderless mare (Hippodrome, which needs a Chariot Workshop, x23-35), Incitatus
  (capital only, x33-41), the rhinoceros (x51-58) and Clever Hans (x61-69) will be missed in many games. Plot triggers
  (honeyguide, emus) fire less often than their weight: the DLL picks the city first and gives up if it has no
  qualifying plot.
* **Stubbs** was meant for a small town, but `iMaxPopulation` has a single live use (the validator wants two), so the
  text calls it "the river district" of any city.
* **The balloon event** joins two real events of 1783: the Versailles flight with the animals (choices 1-2) and the
  unmanned hydrogen balloon that villagers at Gonesse attacked with pitchforks (choice 3 and its follow-up).
* **Facts I could not double-check from here** and phrased cautiously: Plutarch's goose carried on a litter "in his
  own day"; the 1515 rhinoceros as the first in Europe "for more than a thousand years" (since Roman times); the usual
  explanation of why a sheep, a duck and a rooster were chosen; "a few thousand" tardigrades on the lander.
* **Stories placed in any civilization**: "temple geese", "the senate" and an outback emu migration are flavour and
  may read oddly for some civilizations, like the core events do.
* **Missing pictures:** as in earlier rounds, every trigger names an `EventArt` file that the art step must paint
  before the module is switched on.

## Validator

```
python HZ\tools\hz_validate.py HZ\staging\QZ
  files: 4  (BuildingInfo x1, EventInfo x1, EventTriggerInfo x1, TEXT x1)
  new buildings: 4 (WW 0, NW 0, regular 4); events: 45; triggers: 14; text keys: 88
  ERRORS: 0   WARNINGS: 4        (the four memorials have no PrereqTech, by design)

python HZ\tools\hz_validate.py HZ\staging
  files: 93 ... new buildings: 322; events: 486; triggers: 155; text keys: 2459
  ERRORS: 0   WARNINGS: 6        (2 known LD leader-name warnings + the 4 QZ memorials)

python HZ\staging\QZ\_work\gen_qz.py      -> self-check OK
python HZ\staging\QZ\_work\verify_qz.py   -> verify_qz: all checks passed
```
