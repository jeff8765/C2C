# Round 13 "Deep Time" - design guide, VERSION 0 (2026-12-05, coordinator)

Version 0 is the intent, written before any research. Numbers and names here are working values; version 1 is
written from the Stage 1 papers in `content\r13\research\`. Where this guide and `content\r13\DECISIONS_R13.md`
differ, the decisions rule.

## The request and the shape

The player, 2026-12-05: "You've done a lot of great work on the mod, let's do another expansion! Be creative!"

Twelve rounds gave the player things to build, research, do and see. In all of them the MAP is a fixed stage:
what the map script lays down at turn 0 is, apart from what workers do, the world for 10,000 turns. Round 13
makes **the world itself a character with a history**. Caveman2Cosmos begins in the Pleistocene - so a new game
begins in an Ice Age world, and the land the player grows up on is not the land the player will end on.

Principles:

1. **The climate acts through the land, not through hidden numbers.** No invisible empire-wide modifiers. What
   changes is what the player can see on the map: ice, tundra, forest, desert margins, lakes, coast lines.
2. **Every change is forecast, has an upside for someone, and has counter-play.** Nothing the player built is
   destroyed without a warning several turns ahead and a way to respond. City plots are never changed.
3. **Cheap for the turn.** The world changes on a few scheduled turns per game, not every turn. No per-turn scans.
4. **Three acts, installable one by one**, so that a stop leaves finished things behind. No tech tree change is
   planned (no new technologies); no engine change unless a probe proves one is needed.
5. The player still plays the game of 4580 BC (Ancient era) and will start a NEW game when the mod is done
   (their words, 2026-11-16). Act I is for the new game; Act II must also come alive in the running game.
6. One question to the human at activation: "The world's climate: Living / Gentle / Still". Still = the round
   does nothing in that game.

## Act I - The Thaw (new games only)

A new game starts at the Last Glacial Maximum and thaws into the Holocene during the Prehistoric era.

- **Ice**: high latitudes of Earth start under ice sheet / permafrost / tundra, one belt colder than the map
  script's own ("Holocene") result. Mountain glaciers reach lower.
- **Low seas**: part of the shallow coast starts as land - shelf plains and land bridges (Beringia, Doggerland,
  Sunda, Sahul are the real models; on a generated map the rule is geometric). Shelf land carries a terrain whose
  NAME says that the sea will return.
- **Wet subtropics**: part of the desert belt starts green, with pluvial lakes (the Green Sahara, Lake Bonneville,
  Mega-Chad are the models).
- **The thaw**: in a handful of stages keyed to the world's progress (not to the calendar), the ice margin
  retreats, tundra becomes taiga and forest, the shelf drowns in meltwater pulses, lakes shrink to salt flats,
  the green desert dries. Each stage is announced beforehand. The Holocene map the script generated is the end
  state ("baseline"), stored per changed plot.
- A drowned plot the player owned is remembered (legend points; fishing banks where plains were - the Dogger Bank
  is real). Units on a drowning plot are moved, never lost. Cities are never founded on doomed land without a
  warning, and a city plot never drowns.
- Start positions are found on the glacial map (in our own `C2C_Sol.py`); on other map scripts the pass runs at
  game start and is clamped so that no start lies under ice.
- Content gated on the Ice Age world (inert in a game without it): stories of the late Pleistocene and early
  Holocene told from real finds, a small set of wonders / national wonders of the mammoth steppe and the
  drowning coasts, checked against the live mod for duplicates.

## Act II - The Long Seasons (all games, from where the game stands)

Climate epochs through history, in the real order, keyed to the world's progress: the Holocene optimum and the
drying of the Sahara, the 4.2-kiloyear drought, the Bronze Age crisis, the Roman optimum, the Late Antique Little
Ice Age (536), the Medieval warm period, the Little Ice Age, and single volcanic winters (Thera, Samalas 1257,
Huaynaputina 1600, Tambora 1815).

- An epoch shifts the map's margins by one or two plot rows against the stored baseline: the cold margin, the
  tree line, the desert margin, lake and marsh extent, sea ice. Warm epochs give the north and take from the
  subtropics; cold epochs the reverse. Everything is reversible and tracked per plot.
- Each epoch has stories with choices (true history), and a few things that can only be built while it lasts or
  because it happened (frost fairs, ice houses, nilometers, qanats, granary reforms ...), gated by a marker.
- A "World" page in the History screen (round 12): the climate curve so far, the present epoch, the forecast,
  what changed on the map.

## Act III - The Anthropocene (late game; built last, only if Acts I and II are in and proven)

From the Industrial era the world's own emissions drive the curve: warming, ice loss, sea-level rise in stages
against low coasts, desert spread. Counter-play: round 12's Earthworks get sea defences, world projects for
mitigation, geoengineering up to a sunshade at L1 (hard science fiction under real names), rewilding. The end
state "the Holocene restored" is a feat worth a wonder.

## How the round is run

Stage 1 research (three read-only agents) -> guide version 1 + content plan (coordinator) -> Stage 2 probes in
the real game on a test stage (an Ice Age world generated and photographed; a thaw stage with units and cities
on the plots; turn cost; AI growth with and without) BEFORE anything is written in volume -> Stage 3 the core
Python + map script + content batches + pictures + reviews -> Stage 4 bench on a test stage, install act by act,
catalogue, smoke-test steps, final report. The whole round should need about a dozen agents, not forty: the
account's weekly limit has stopped every big round so far.
