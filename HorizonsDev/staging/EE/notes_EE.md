# Horizons batch EE: random events of the early ages (notes for the reviewer)

28 triggers (7 each for the Prehistoric, Ancient, Classical and Medieval eras, one milestone per era), 82 events
(80 button choices + 2 chance follow-ups), 141 text keys, 10 picture requests. Pure XML; no Python hook anywhere.

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_EE_CIV4EventTriggerInfos.xml` | 28 triggers, grouped by era |
| `Modules\Horizons\Horizons_EE_CIV4EventInfos.xml` | their 82 events |
| `XML\GameText\Modules\Horizons\Horizons_EE_CIV4GameText.xml` | 141 keys (English) |
| `art_requests_EE.tsv` | 10 `event` pictures, `id kind title subject notes`; each row names the triggers that use it |
| `_work\gen_ee.py` | **single source of truth.** All four files above are generated from its data block. To change a number or a sentence, edit it there and run `python gen_ee.py` (`--table` prints the table below). It stops with a list if a batch rule is broken. Do not hand-edit the XML. |
| `_work\verify_ee.py` | independent post-emit check against the live mod XML: schema child order, every referenced Type exists and no tech is disabled, obsolete tech later than every prerequisite (tech or gate building), text keys defined once and all used, one art row per EventArt id. It prints each trigger's tech window. |
| `_work\early_core.py`, `_work\dump_events.py` | calibration helpers (core trigger windows and weights; core events dumped to `core_*.txt`) |

Integration: the two info files go to `Assets\Modules\Horizons\`, the text file to `Assets\XML\GameText\Modules\Horizons\`,
the pictures to `Assets\Art\Event_Images\Horizons\<id>.dds` (EventArt is written `Art/Event_Images/Horizons/<id>.dds`, as in
round 1). Four triggers carry no picture on purpose (FLINT_SEAM, MINE_COLLAPSE, WATER_THIEVES, MILL_TOLL). No core file
needs to change. A new game is needed (the "active" flag of each trigger is rolled at game start).

## Trigger table

| Trigger (EVENTTRIGGER_HZ_...) | Era | Weight | Condition | Choices |
|---|---|---|---|---|
| LONG_WINTER | Prehistoric | 20 | tundra, taiga or permafrost in the city radius; Persistence Hunting | kill the whole herd (+1 pop, anger) / take only the weak (festival) / follow the herd (15 pct research) |
| HEARTH_GOES_OUT | Prehistoric | 15 | Fire Pit in the city | borrow an ember (1 turn disorder) / fire from the shaman, with a rite (gold; culture) |
| PAINTED_CHAMBER | Prehistoric | 15 | Cave Paintings in the city | seal it for the shamans (+1 happy; anger) / open it to all (culture, festival) / send the painter out (10 pct research) |
| STRANGERS_AT_THE_FIRE | Prehistoric | 12 | a foreign people met and at peace | feed them and send gifts (gold; +1 attitude both ways) / trade for flint and furs (gold) |
| BITTER_ROOT | Prehistoric | 12 | Wild Herbs Gatherer in the city | give the root (+1 health; 30 pct: disorder and anger) / isolate the sick (anger) / move the camp (1 turn disorder; +1 health) |
| FLINT_SEAM | Prehistoric | 15 | hills in the city radius; Flint Knapping | work the seam (+1 production on the hill) / trade the blades (gold) / arm axemen (needs Axe Making; free Stone Axeman) |
| CHRONICLE_STANDING_STONE | Prehistoric | milestone (-1) | Megalith Construction learned | midwinter gathering (culture, festival) / sky-watchers keep the stone (free Priest) / raise more stones (15 pct research) |
| BLACK_POTTERY | Ancient | 15 | Potter's Hut in the city | learn the secret (gold; +1 gold on the Potter's Hut) / sell it as charms (gold) / give it to the shrine (culture) |
| RIVER_NEW_COURSE | Ancient | 15 | flood plains in the city radius; Agriculture | plant the silt (+1 food on the plot; anger) / resettle the villages (+1 food on the plot; 1 turn disorder) / weir (needs Irrigation; gold; +1 food on the plot) |
| CARAVAN_WINTERS | Ancient | 10, recurring | Caravan Post in the city | charge them (gold; anger) / feast them (gold; culture, festival) / buy the donkeys (gold; free Trade Caravan) |
| RIVAL_SCRIBES | Ancient | 15 | School of Scribes in the city | back the old masters (festival) / back the sound-signs (15 pct research; anger) / fund both (gold; culture) |
| STRONG_BEER | Ancient | 15 | Brewery in the city | brew it for all (+1 happy, -1 health) / tax every jar (gold; anger) / festivals only (festival) |
| MINE_COLLAPSE | Ancient | 8, recurring | a mine in the city radius; Mining | every hand digs (1 turn disorder) / hire diggers (gold; iAIValue 400 so the AI usually pays instead of losing a citizen) / seal the gallery (-1 pop) |
| CHRONICLE_FIRST_WRITING | Ancient | milestone (-1) | Writing learned | teach the temple children (free Scientist) / write down the laws (culture, festival) / count the granaries (gold) |
| LIGHTHOUSE_KEEPER | Classical | 15 | Lighthouse in the city; Ship Building | toll for the light (+2 gold on the Lighthouse; anger) / honor the keeper (culture, festival) / second keeper (gold; +1 food on the Lighthouse) |
| PLAGUE_SHIP | Classical | 8, recurring | Harbor or Port in the city; Classical Lifestyle | turn it away (anger) / let them land (gold; 40 pct: 2 turns disorder and anger) / buy the grain by boat (gold; festival) |
| THE_CENSUS | Classical | 12 | Courthouse in a city of size 6 or more | tax the new rolls (gold; anger) / enroll a levy (needs Copper Working; 2 free Spearmen; anger) / forgive arrears (culture, festival) |
| GREAT_COMET | Classical | 10 | Calendar | a sign of favor (festival) / offerings (gold; culture) / let the astronomers chart it (12 pct research; anger) |
| DEBASED_COIN | Classical | 12 | Palace (capital); Currency | debase the coin (gold; anger) / keep it honest (+1 gold on the Palace) |
| WATER_THIEVES | Classical | 12 | Aqueduct in the city | fine the thieves (gold; anger) / sell water licenses (+2 gold on the Aqueduct, -1 health) / pipe to the poor (gold; +1 health) |
| CHRONICLE_GREAT_CITY | Classical | milestone (-1) | first city of size 8 or more, after Classical Lifestyle | games for the city (culture, festival) / great public works (free Engineer) / a city charter (+1 happy) |
| GUILD_QUARREL | Medieval | 15 | Guild Hall in the city | rule for the weavers (+1 production on the Guild Hall; anger) / for the dyers (+1 gold on the Guild Hall; anger) / open the fair (gold; anger) |
| PILGRIM_ROAD | Medieval | 10, recurring | Shrine in the city; Theology | toll the road (gold; anger) / hostels (gold; culture, festival) / leave it to the shrine keepers (nothing) |
| MILL_TOLL | Medieval | 12 | Windmill in the city | enforce the mill (+1 gold on the Windmill; anger) / lower the toll (gold; +1 happy) |
| TOURNAMENT | Medieval | 10, bGlobal | Knight's Stable in the city; Chivalry; once in the whole world | sharp lances (all mounted units get Combat I; anger) / blunted lances and a feast (gold; culture, festival) / forbid it (gold) |
| TOWN_CHARTER | Medieval | 12 | a city of size 8 or more; Charters | grant it (+1 happy) / sell it (gold) / grant it for militia service (needs Engineering; 2 free Crossbowmen; anger) |
| TOWN_AND_GOWN | Medieval | 15 | University in the city | side with the scholars (+2 research on the University; anger) / side with the town (festival) / fine both (gold; anger) |
| CHRONICLE_CLOCK | Medieval | milestone (-1) | Clockworks learned | clock in the church tower (culture, festival) / workshop for the clockmaker (free Engineer) / regulate the market hours (gold) |

"festival" = `iHappyTurns` (+1 happy for N turns); "anger" = `iHurryAnger`; "disorder" = `iRevoltTurns`; "+N <yield> on X" =
`BuildingExtraYields/Commerces` on that building in the picked city; "+1 food on the plot" = `PlotExtraYields` on the plot the
trigger picked; "free Priest / Scientist / Engineer" = one permanent free specialist in the city.

## Tech windows (verify_ee.py, grid x of prerequisite .. obsolete)

Prehistoric x3..21 (ends at Sedentary Lifestyle, Agriculture or Pottery), Ancient x20..35 (ends at Classical Lifestyle,
Currency, Alphabet, Construction or Literature), Classical x32..43 (ends at Medieval Lifestyle, Engineering, Feudalism or
Rudder), Medieval x42..55 (ends at Humanism, Gunpowder, Divine Right, Mercantilism or Scientific Method). Era column ranges in
this build: Prehistoric 1-18, Ancient 19-31, Classical 32-40, Medieval 41-49. Several medieval windows run a few columns into
the early Renaissance on purpose: with a strict end at x50 the Guild Hall (x45), University (x48) and Charters (x47) events
would have had five columns of life and would rarely fire at all.

## Design decisions

1. **Every trigger picks a city** (`bPickCity` on trigger and on all 82 events) so every effect is local and the text can name
   the city. Gates are what the city has: a building (`BuildingsRequired` + `iNumBuildings` 1), a plot in its radius (four
   triggers: `iNumPlotsRequired` 1 + `bOwnPlot` + terrain / feature / improvement / `iPlotType` 1 = hills; with `bPickCity` the
   DLL picks the city first and then a qualifying plot inside that city's radius, `CvPlayer::initTriggeredData`), a city size
   (`iMinPopulation`, checked per city when `bPickCity` is set, `CvCity::isEventTriggerPossible`), techs (`AndPreReqs`), or a
   met foreign people (`bPickPlayer`, STRANGERS only).
2. **Era gating**: every trigger has `ObsoleteTechs` (the self-check refuses a trigger without one); milestones too, so that a
   civilization spawned late (revolution, split empire) with a full tech list does not replay old chronicle beats.
3. **Permanent effects only on non-recurring triggers** (`iHappy`, `iHealth`, free specialists, building extra yields and
   commerces, `PlotExtraYields`, `UnitCombatPromotions`): the engine remembers an event once per city, so a permanent effect
   earned twice from a recurring trigger would come back only once after a recalculation. The four recurring triggers
   (CARAVAN_WINTERS, MINE_COLLAPSE, PLAGUE_SHIP, PILGRIM_ROAD; GREAT_COMET made one-time in review) use only gold, culture bursts, festival, anger,
   disorder, population, research percent and free units.
4. **Building bonuses only where the trigger requires exactly that one building** (round-1 rule; checked).
5. **`PlotExtraYields` only on plot triggers**: on any other `bPickCity` trigger the "event plot" is the city tile itself.
   `CvPlot::setExtraYield` adds (does not overwrite), so it stacks safely with core landmark events.
6. **Every trigger has a choice with no gold cost, no tech, no research percent, no culture and no population loss**, so the
   popup can always open and a -1 milestone is always marked fired. Choices behind a tech (fire drill, weir, stone axemen,
   spearmen, crossbowmen) are extras; the button greys out without the tech.
7. **Milestones** (weight -1, not recurring, fire for every player including AI): Megalith Construction, Writing, the first
   city of size 8 after Classical Lifestyle, Clockworks. All three choices are positive and of different kinds; none has a
   downside (checked).
8. **No `iFood` / `iFoodPercent`** (re-applied on every modifier recalculation), **no `BuildingExtraHappies/Healths`** (they
   overwrite every building in the city), **no free buildings** (`Building` + `iBuildingChange` bypasses the building's own
   prerequisites).
9. **Relations**: STRANGERS_AT_THE_FIRE uses `iOurAttitudeModifier` + `iAttitudeModifier` (both, because `canDoEvent` greys
   out an attitude choice against a human player when `iOurAttitudeModifier` is 0) and an `OtherPlayerPopup` that tells the
   other people what happened (its `%s1_civ_adjective` / `%s2_city` are the event owner's adjective and city).
10. **TOURNAMENT** mirrors the core Bowyer / Horseshoe pattern: `bGlobal` (once in the world) with a player-wide
    `UnitCombatPromotions` (mounted units get Combat I now and when built later, `CvPlayer::setFreePromotion`).
11. **Magnitudes** (all gold `bGameSpeedScale` 1) follow same-era core events: Prehistoric gold 20-40 (core GREAT_BEAST -150,
    BONUS_TAX +80 at x13), Ancient 30-90, Classical 60-240, Medieval 100-300 (core SCHOLARS -250, CONTROVERSIAL_PHILOSOPHER
    -400, FAMINE -1000). City culture bursts 80-300 (core GREAT_STORY 233, COMMUNITY_BOND 130). Research 10-15 percent
    (core GREAT_STORY 5, KNOWLEDGE_INHERITANCE 35, COOKING 70, PAPYRUS 80); the overflow guard of round 1 is not needed here
    because every trigger offering it is obsolete before x36. Building bonuses +1 or +2 (core MASTER_SMITH +2 production,
    MONEY_CHANGERS +2 gold, GREAT_STORY +1 culture). Festival 6-15 turns, anger 1-2, disorder 1-2 (core 5-10, 1-3, 1).
12. **Weights**: one-time triggers 10-20, recurring hazards 6-10 (core early triggers: 5-30 typical; GREAT_STORY 15,
    HEALING_PLANT 12, BEST_HUNTERS 20, MASTER_SMITH 30, POOR_HARVEST 10, FRIENDLY_LOCALS 12). The engine rolls one random event
    per player in about 13-14 turns in these eras (`iEventChancePerTurn` 7-8 of 100), so no trigger can fire every few turns;
    the recurring ones are also bounded by their tech windows. `iPercentGamesActive` 100 like 477 of 479 core triggers.
13. **Follow-ups** (BITTER_ROOT, PLAGUE_SHIP): one level deep, no gold cost, no tech, no population loss, so a rolled
    follow-up always applies; each has a `LocalInfoText` (otherwise the player is never told).

## Hostile re-read (what I checked and changed)

* Fires where it makes no sense? Mammoth winter needs cold land in the city radius; plague ship needs a Harbor; mine collapse a
  mine plot; river event a flood-plains plot; the comet needs Calendar but no building (a comet is visible anywhere). Changed:
  the weir and the levies now need Irrigation / Copper Working / Engineering so nobody gets a unit or a work before its time.
* Repeats? 24 triggers are one-time per player (TOURNAMENT once per world); 4 recurring ones carry only transient effects.
* Accidentally empire-wide or permanent? All events are city events. The only player-wide permanent effect is TOURNAMENT's
  promotion (intended, once per world). No effect uses the non-city branch of `CvPlayer::applyEvent`.
* No downside? Changed: sealing the painted chamber now costs anger; the river event's "dig it back" (60 gold for 8 festival
  turns, dominated by the others) became "resettle the villages" (+1 food on the plot, 1 turn of disorder), so the three
  choices are three ways to pay for the same gain. Remaining all-upside choices are deliberate windfalls (flint seam,
  painted chamber's other two, milestones) where the trade-off is now versus lasting, or gold versus kind.

## Things I am not sure about

* **Gold calibration in the Prehistoric era** (20-40 gold) is a judgment: C2C early treasuries are small but I could not look
  at one. Scale in `gen_ee.py` if a play test says otherwise.
* **Frequency of the narrow windows**: BUILDING-gated one-time events whose building comes late in its window (School of Scribes
  x28 ending at Alphabet x33, Aqueduct x37 ending at Engineering x42, Knight's Stable + Chivalry x48 ending at Gunpowder x51)
  will be missed in many games. That is the price of tight era gating; widen by changing one ObsoleteTech each.
* **Plot triggers fire less often than their weight suggests**: the city is picked at random first, and if that city has no
  qualifying plot the trigger simply does not happen that turn (same as core plot triggers with `bPickCity`).
* **STRANGERS_AT_THE_FIRE** may pick any people we have met and are at peace with, even a distant one; the text speaks of lost
  hunters, so it reads acceptably. It never fires before first contact.
* **CHRONICLE_GREAT_CITY** depends on a city reaching size 8 between Classical Lifestyle and Medieval Lifestyle; in a slow-growth
  game it may never fire. Lower `minpop` if so.
* **TOWN_AND_GOWN / CHRONICLE_CLOCK** end at Scientific Method (x55), a few columns into the Renaissance (see windows above).
* **Picture sharing**: `hz_ee_council` serves 8 triggers from Ancient to Medieval, so its brief asks for era-neutral dress. If the
  painter cannot make one picture that fits a clay-tablet scribe school and a medieval guild, split it (we have no picture
  budget left) or drop the tag on the medieval ones.
* **Missing pictures**: as in round 1, I do not know what the popup does if an `EventArt` file is absent; make sure all 10 exist
  before the module is switched on (or blank the tag).
* `iHurryAnger` length scales with game speed; festival and disorder turns and city culture do not (engine design; same note as
  round 1).

## Validator

```
python HZ\tools\hz_validate.py HZ\staging\EE
  files: 3  (EventInfo x1, EventTriggerInfo x1, TEXT x1)
  new buildings: 0 (WW 0, NW 0, regular 0); events: 82; triggers: 28; text keys: 141
  ERRORS: 0   WARNINGS: 0

python HZ\tools\hz_validate.py HZ\staging\EE HZ\staging\EL HZ\staging\EV HZ\staging\HI HZ\staging\HR HZ\staging\HT
  ERRORS: 0   WARNINGS: 0          (all event batches together: no Type or text-key collisions)

python HZ\tools\hz_validate.py HZ\staging
  ERRORS: 203   WARNINGS: 0        (every error is in staging\PJ and staging\LD, batches still being written by
                                    other authors - missing text keys for their projects, great-person names and leaders;
                                    none in EE)

python HZ\staging\EE\_work\gen_ee.py      -> self-check OK
python HZ\staging\EE\_work\verify_ee.py   -> verify_ee: all checks passed
```
