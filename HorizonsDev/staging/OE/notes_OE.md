# Horizons batch OE - random events of orbital megacities (round 3 "Orbitals")

18 triggers, 58 events (54 button choices + 4 chance follow-ups), 98 text keys, 18 event pictures requested. Pure XML:
no Python hook. Every trigger picks an orbital city (`bPickCity`) and has a population floor (`iMinPopulation` 20-300).

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_OE_CIV4EventTriggerInfos.xml` | 18 triggers: A = 3 census milestones, B = 15 events of life in a spinning world |
| `Modules\Horizons\Horizons_OE_CIV4EventInfos.xml` | their 58 events |
| `XML\GameText\Modules\Horizons\Horizons_OE_CIV4GameText.xml` | 98 keys (English) |
| `art_requests_OE.tsv` | 18 rows of kind `event` (256x256), `id kind title subject notes`, one per trigger, id = `hz_<trigger name>` = the `EventArt` file name |
| `_work\gen_oe.py` | **single source of truth** (derived from `EV\_work\gen_ev.py` and `EL\_work\gen_el.py`). All four files above are generated from its data block. Edit there and run `python gen_oe.py` (`--table` prints the trigger table). It refuses to finish quietly if a batch rule is broken. Do not hand-edit the XML. |
| `_work\verify_oe.py` | independent post-emit check (adapted from `EV\_work\verify_out.py`): schema child order, every referenced building exists live and is orbital-only (or is an OH roster Type from `ROUND3_GUIDE.md`, listed separately), no disabled tech, gotcha rules, follow-up rules, no unsafe tags, text keys/placeholders/word counts, Type and key collisions with every other staged batch, the art table |

Integration: the two info files go to `Assets\Modules\Horizons\`, the text file to `Assets\XML\GameText\Modules\Horizons\`,
the pictures to `Assets\Art\Event_Images\Horizons\<id>.dds`. No core file changes. A fresh game is needed (the per-game
active flag of a trigger is rolled at game start). **OE must ship together with batch OH** (12 of its Types are required).

## Trigger table

Gates: "core" = `BUILDING_SPACE_COLONY_CISLUNAR` or `BUILDING_SPACE_COLONY_DEEP_SPACE`. "spin hull" = any of the six OH
hulls (Bernal Sphere, Stanford Torus, Cylinder Archipelago, Habitat Constellation, Habitat Belt, Sunward Habitat Shell) or
the live Cislunar / Deep Space O'Neill Cylinder, Deep Space McKendree Cylinder, Deep Space Bishop Ring. "cylinder" = HZ
Cylinder Archipelago or the two live O'Neill cylinders or the McKendree cylinder. "festival" = `iHappyTurns`, "anger" =
`iHurryAnger`, "disorder" = `iRevoltTurns`. All gold has `bGameSpeedScale` 1; "gold 30000-45000" = `iGold` + `iRandomGold`.

| Trigger (EVENTTRIGGER_HZ_...) | Gate | Size | iWeight | Recurring | Choices: effects |
|---|---|---|---|---|---|
| ORBITAL_CENSUS_100 | core | 100+ | -1 (milestone) | no | census festival (15000 culture, 20 festival) / plan for growth (+6 health) / city bond (gold 30000-45000) |
| ORBITAL_CENSUS_200 | core | 200+ | -1 (milestone) | no | festival of the districts (30000 culture, 25 festival) / a council for every district (+10 happy) / naming rights (gold 60000-90000) |
| ORBITAL_CENSUS_300 | core | 300+ | -1 (milestone) | no | day of light (60000 culture, 30 festival) / room for all who come (+10 happy, +10 health) / dividend (gold 100000-150000) |
| SPIN_UP_DAY | spin hull | 20+ | 30 | yes | ring the bell (10 festival) / light show on the axis (-8000; 6000 culture, 15 festival) / sell the broadcast (gold 6000-12000; 4 anger) |
| FIRST_RAIN | cylinder | 40+ | 150 | no | rain holiday (8000 culture, 15 festival) / scheduled rain for the farms (+4 health) / rain-day passages (gold 12000-18000; 4 anger) |
| LONG_HOT_WEEK | HZ_RADIATOR_VANE_ARRAY | 30+ | 40 | yes | shut the foundries (1 turn disorder) / fly in coolant (-12000 to -16000) / keep working (+6000; 40 percent: 3 turns disorder + 6 anger) |
| DARK_VALLEY | spin hull | 30+ | 35 | yes | lamps and patience (4 anger) / riggers out today (-9000 to -12000) / lantern festival (-3000; 3000 culture, 10 festival) |
| DAY_LENGTH_VOTE | HZ_HABITAT_ASSEMBLY_HALL | 40+ | 150 | no | confirm the vote (+4 happy) / confirm with seasons (-12000; +3 happy, +3 health) / overrule it (gold 14000-20000; 6 anger) |
| AXIS_FLYERS | HZ_AXIAL_PARK | 40+ | 150 | no | flying hall and league (-12000; +300 culture on the Axial Park in this city) / nets and licenses (+3 health; 4 anger) / let them fly (5000 culture; 30 percent: 6 anger) |
| NEWCOMER_LINER | core | 50+ | 35 | yes | sponsored only (+2 population; 5 anger) / take them all (+8 population; 10 anger, 1 turn disorder) / emergency berths (-16000 to -20000; +6 population, 5 festival) |
| BORN_IN_SPIN | spin hull | 60+ | 150 | no | let them be (+6 happy) / compulsory journey (6000 culture; 9 anger) / a great Earth hall (-12000; 4000 culture, 15 festival) |
| CISTERN_SCANDAL | HZ_COMET_CISTERN | 40+ | 150 | no | public trial (1 turn disorder; +4 happy) / repay the wards in water (-12000; +4 health) / hush it up (gold 10000-16000; 6 anger) |
| WILDERNESS_PREDATORS | HZ_WILDERNESS_CYLINDER | 60+ | 30 | yes | cull the lynx (8 anger) / ship in prey (-8000 to -12000; 2000 culture, 5 festival) / let nature balance (35 percent: 1 turn disorder + 8 anger) |
| LIGHT_TERRACES | spin hull; obsolete at TECH_STELLAR_ENGINE | 50+ | 150 | no | limit residence (+5 health; 8 anger) / spin-gyms (-12000; +6 health) / fund a study (+6 percent of current research; -3 health) |
| NITROGEN_DEBT | core | 40+ | 35 | yes | thin air for a season (5 anger) / buy a tanker (-12000 to -18000) / ration and wait (40 percent: 2 turns disorder + 5 anger) |
| SHADOW_LINE | cylinder | 80+ | 150 | no | keep the shadow line (+5 happy) / build the towers (+6 population; -3 health, 10 anger) / mirrored towers (-15000; +4 population) |
| FLAWLESS_FIBER | HZ_FREEFALL_INSTITUTES; obsolete at TECH_STELLAR_ENGINE | 30+ | 150 | no | publish (+8 percent of current research) / drawing towers (+400 research on the Freefall Institutes in this city) / sell the spools (gold 16000-24000) |
| FAR_SIDE | spin hull | 70+ | 150 | no | split every budget evenly (-10000; +6 happy) / a match on the axis (15 festival) / back the richer side (gold 12000-16000; 10 anger) |

Subjects: 13 triggers on 11 subjects from the brief's list (Spin-Up Day, first rain, radiator leak, dark valley,
day-length vote, axis flyers, immigrant liner, born in spin, cistern scandal, wilderness predators, census x3) and 5 of
my own: the light terraces (bone loss near the axis), the nitrogen debt (air leaks, nitrogen is the scarce volatile in
space), the shadow line (towers shade the valley because cylinder light comes in sideways), the flawless fiber
(fluoride glass drawn in freefall, after the real ZBLAN experiments), and the far side (the half of the city that hangs
overhead). The census takes three of the 18 slots, so own subjects are 5 rather than 6. Not used from the list: the topsoil shipment, the hull merger, the spin bearing,
the bazaar currency, the festival of lights, hull art, the riggers' strike. No EV subject is repeated (EV's low-gravity
games are a competitive sport; AXIS_FLYERS is muscle flight as transport and craze; EV's spaceborn charter is political,
BORN_IN_SPIN is about gravity and sky).

## Design decisions

1. **Only orbital cities.** Every gate is a colony core of the two orbital categories, a spin hull, or one OH building
   (all orbital-only; `verify_oe.py` checks `MapCategoryTypes` of every live gate building). Luna, Mars, Venus and Titan
   surface colonies never qualify. Spin-dependent stories (spin-up, mirrors, terraces, far side, born in spin) require a
   spin hull, so a Mercury or Ceres surface city with only the deep-space core does not get them. Weather and sideways
   light (FIRST_RAIN, SHADOW_LINE) require a big cylinder, as the brief asked.
2. **Population floors** (`iMinPopulation`, read in `CvCity::isEventTriggerPossible`: with `bPickCity` it is tested on
   the picked city) follow the guide's scale (about 50 at the end of Nanotech, 130 at the end of Transhuman, 340 late in
   Stellar): 20-40 for events that come with a Nanotech-era building, 50-80 for megacity stories, 100 / 200 / 300 for
   the census. `iMaxPopulation` is not used.
3. **Census milestones** copy round 1's Sol Chronicle pattern (EV section A) and EE's CHRONICLE_GREAT_CITY (-1 weight +
   `iMinPopulation`): weight -1, not recurring, so each player gets each beat once, the first time any of its orbital
   cities passes the size. All three choices are free and positive (culture + festival / permanent happy or health /
   gold). Wording stays vague ("more people than any city of old Earth", "more than whole nations", "the greatest city
   people have ever built, by any reckoning we know"): no figures.
4. **Gotchas, applied:**
   - Building-specific bonuses (`BuildingExtraCommerces`) appear twice, each on a trigger that requires exactly that one
     building and is one-time: +300 culture on the Axial Park, +400 research on the Freefall Institutes (city-local).
   - No `iFood` / `iFoodPercent`, no `BuildingExtraHappies` / `BuildingExtraHealths`, no free buildings, no Properties,
     no free specialists (round-1 review called them traps beside gold), no Golden Age.
   - Permanent effects (`iHappy`, `iHealth`, building commerce) only on the 13 non-recurring triggers. The 5 recurring
     triggers use only gold, culture bursts, festival, anger, disorder and population.
   - `iTechPercent` (6 and 8) only on LIGHT_TERRACES and FLAWLESS_FIBER, both with `ObsoleteTechs` TECH_STELLAR_ENGINE
     (x135, a mandatory prerequisite of Kardashev Ascension), so they can never fire during the 6M-beaker victory tech.
   - Every trigger has a choice with no gold cost, tech, research percent, culture or population loss. No choice loses
     population at all.
   - Follow-ups (4) are one level deep, roll 30-40 percent, have a `LocalInfoText`, and never cost gold, culture, tech
     or population, so they always apply.
   - All gold is `bGameSpeedScale` 1; `iRandomGold` always has an `iGold` of the same sign.
5. **Magnitudes.** Gold costs 8,000-16,000 and gains 6,000-24,000 for ordinary events (EV used 5,000-20,000 for
   Nanotech/Transhuman space events; slightly higher here because these are megacities). Census gold 30,000 / 60,000 /
   100,000 (+50 percent random), sitting under EV's Stellar milestones (40,000-150,000). Culture bursts 3,000-8,000,
   census 15,000 / 30,000 / 60,000. Building bonuses +300 culture / +400 research (raised from 30 / 40 in review, 2026-11-12: at 340
   citizens the Axial Park makes about 510 culture and the Institutes about 680 research, so 30 / 40 for 12,000 gold
   took some 400 turns to repay against a free 5,000 culture; both triggers fire once per game, so the bonus cannot
   pile up). Happiness, health, anger and population follow the megacity scale of decision 6.
6. **Megacity scale (rescaled 2026-11-12 at the lead's request).** `iHurryAnger` gives a flat 1 unhappy citizen per
   unit (`getHurryPercentAnger`), `iHappy` / `iHealth` a flat point each, and `iHappyTurns` a flat +1 happy
   (TEMP_HAPPY 1). Measured in the game, a 450-citizen orbital city carries about 490 unhappiness and 456 ill health,
   so values of 1-3 were noise. The rules now, enforced by `gen_oe.py` (bands) and `verify_oe.py` (floors):
   - Permanent `iHappy` / `iHealth` (non-recurring triggers only) by the trigger's minimum size: 20-45 -> 3-4,
     50-80 -> 5-6; census 100 -> 6, 200 -> 10, 300 -> 15 split as +10 happy and +10 health (a choice giving both gets
     about two thirds of the single value each, e.g. DAY_LENGTH_VOTE +3/+3). Penalties -3.
   - `iHurryAnger` (temporary): 20-45 -> 4-6, 50-80 -> 8-10; a mild choice sits at about half of the greedy one of the
     same trigger (NEWCOMER_LINER 5 / 10, NITROGEN_DEBT 5 with its follow-up 5 on top of disorder).
   - `iHappyTurns` stays as flavour but is never the only reward of a gold-costing choice (WILDERNESS_PREDATORS' "ship
     in prey" gained 2,000 culture; AXIS_FLYERS' "nets and licenses" now gives +3 health instead of a festival).
   - Population gifts: NEWCOMER_LINER +2 / +8 / +6, SHADOW_LINE +6 / +4. A city without spare food loses such newcomers
     again over the following turns (space food consumption is 4 + 0.2 x (pop - 1) per citizen). That is intended: the
     event is an opportunity for a city that has just built a hull and has food to spare.
   - Disorder (`iRevoltTurns`) is unchanged: 1 turn as the free-but-painful option of hazards, 1-3 turns in follow-ups.
     It stops the whole city's output and is the heaviest cost in the batch. LONG_HOT_WEEK's gamble was raised from 2 to
     3 turns of disorder in the first self-review, so that it does not beat the safe choice in expectation.
7. **Weights.** Recurring 30-40 (EV hazards 40-75), one-time 150 (EV's one-time space events 200). With the EV
   orbital hazards already in the same pool, a player with many orbital cities should see one of these every few dozen
   turns. The engine rolls at most one random event per player per roll, so the weights only shift shares.
8. **Text**: popup bodies 72-84 words, each names the city; no `%s5_building` (OH display names are not final, and two
   are plural, so the building is described in words); ASCII, no percent sign, no quotes or brackets. Physics checked:
   radiators shed heat as infrared (not a red glow); air at the axis is nearly (not fully) as dense as at the rim; rain
   in a cylinder is bent by the spin; nitrogen, not oxygen, is the scarce volatile; spin-born youth dislike Earth weight
   only because their hulls spin below 1 g (the text says so); no fire in the habitat (Spin-Up Day has a light show).
9. **Art**: 18 briefs, one per trigger as asked (EE/EL shared pictures; this batch does not). Each says what to show
   inside the habitat (land curving up on both sides and meeting overhead, window strips or mirrors, the axis), what the
   people do, palette, and "no text".

## OH Types referenced (staged in batch OH since 2026-11-12)

BUILDING_HZ_AXIAL_PARK, BUILDING_HZ_BERNAL_SPHERE, BUILDING_HZ_COMET_CISTERN, BUILDING_HZ_CYLINDER_ARCHIPELAGO,
BUILDING_HZ_FREEFALL_INSTITUTES, BUILDING_HZ_HABITAT_ASSEMBLY_HALL, BUILDING_HZ_HABITAT_BELT,
BUILDING_HZ_HABITAT_CONSTELLATION, BUILDING_HZ_RADIATOR_VANE_ARRAY, BUILDING_HZ_STANFORD_TORUS,
BUILDING_HZ_SUNWARD_HABITAT_SHELL, BUILDING_HZ_WILDERNESS_CYLINDER (12 Types, 40 references). All 12 exist in
staging\OH, and OH uses no ReplacementBuildings, so the Axial Park and Freefall Institutes bonuses stay active.
Validating OE alone still reports these 40 references (the validator does not see other batches); the whole tree
resolves them.

## Things I am not sure about - please look at these

* **OH dependency.** OE must ship with OH. If OH later renames a Type or adds a ReplacementBuildings entry for the Axial
  Park or the Freefall Institutes, `gen_oe.py` and the two building bonuses must follow.
* **Spin gravity.** BORN_IN_SPIN assumes the city's hulls spin below 1 g; LIGHT_TERRACES assumes tall terraces climbing
  toward the axis. Both are generic enough for any hull, but OH's pedia texts may describe 1 g hulls; the texts say
  "a little gentler than Earth", which most real designs (and all smaller ones) would be.
* **The Bishop Ring** has no roof (the air is held in by walls) and no mirrors in the usual sense; it is in the spin
  hull list, so DARK_VALLEY ("the great mirrors") can fire for a city whose only hull is a Bishop Ring. Rare, because
  OH's hull chain will usually be present too. Drop it from `SPIN_HULLS` if that bothers you.
* **Census on small-body colonies.** The census texts speak of hulls, mirrors and spin; a pop-100 deep-space city on
  Ceres without any hull would get them too. Unlikely in practice (OH hulls carry the population).
* **Gold calibration** is a judgment, as in every event batch; scale all gold in `gen_oe.py` by one factor if needed.
* **Frequency**: one-time weight 150 against the late-game pool is an estimate; I did not simulate the pool.
* **Pictures**: the lead confirmed all 18 will be painted before installation; trigger names and art ids are frozen.
* **AI**: the AI values gold at face value and research percent at zero, so it will mostly take gold or the free choice.

## Validator (after the megacity rescale)

```
python HZ\tools\hz_validate.py HZ\staging\OE
  files: 3  (EventInfo x1, EventTriggerInfo x1, TEXT x1)
  new buildings: 0 (WW 0, NW 0, regular 0); events: 58; triggers: 18; text keys: 98
  ERRORS: 40   WARNINGS: 0        <- all 40 are the OH references above (other batches are not loaded in this run)

python HZ\tools\hz_validate.py HZ\staging
  files: 67 ... new buildings: 304; events: 340; triggers: 109; text keys: 2076
  ERRORS: 5   WARNINGS: 2         <- none in OE: the 5 errors are UNIT_HZ_* references of
                                     BUILDING_HZ_ORBITAL_MIGRATION_AUTHORITY (another round-3 batch, units not staged);
                                     the 2 warnings are LD leader names. No Type or text-key collision.

python HZ\staging\OE\_work\gen_oe.py     -> self-check OK (now also enforces the megacity bands)
python HZ\staging\OE\_work\verify_oe.py  -> verify_oe: all checks passed
```
