# Round 5 "Epics" artwork - addendum to ART_GUIDE.md, ROUND2_ART.md, ROUND3_ART.md and ROUND4_ART.md

Read `ART_GUIDE.md` first (the painter, the kit, coordinates, the style rules), then the "Files and commands" part of
`ROUND2_ART.md` and all of `ROUND3_ART.md` (rendering through `build_art.py`, contact sheets, hand-back). Everything
there still holds. `HZ` = the `HorizonsDev` folder; this folder is `HZ\art`.

## The subject of this round

The grand side of history: **world races** (the first to stand at the Pole, on the summit, at the bottom of the ocean,
in orbit, on the Moon; the Longitude Prize; a race round the world against the clock) and **sagas** that run through
all of history (the Library, the Stars, Flight, the Silk Road, the Map, Healing) ending in legendary "crowns".

**This round is epic.** A picture should feel like the cover of a great book or a heroic poster: a strong silhouette
against a huge sky, dramatic low light (dawn, dusk, polar sun, lamplight, the glare of a rocket), deep space or vast
landscape for scale, one small human figure or one machine against the immensity. Keep the house style (bold shapes,
clean light, readable at 64 px). Respect the people in the scenes: real expeditions, real scholars, real crews - no
caricature this time, no text or numerals anywhere, no flags of real present-day nations (use plain coloured pennants).

Most pictures are one of four kinds:

1. **The moment of arrival** (race finishes) - a figure or a small team at the goal: a tent and a pennant on endless
   ice under a low sun; two climbers on a snow ridge above a sea of clouds; a bathyscaphe's lamp in the black deep; a
   capsule against the curve of the Earth; a boot print in grey dust. Huge setting, tiny people.
2. **The start of a race** - preparation and departure: ships leaving harbour at dawn, a sled team setting out, a
   rocket on its pad at night under floodlights, a clockmaker's bench with a sea clock.
3. **A saga chapter** - a scene of its age with one focal object: clay tablets on shelves by lamplight, a scholar at a
   star globe, a caravan crossing dunes at sunset, a mapmaker's table with a great chart, a kite over a city wall, a
   physician's study. Use the age's own materials and light; the later chapters move into space.
4. **Relics and crowns (icons)** - one iconic object, monumental and glowing: a tablet, an astrolabe, a sea clock, a
   gilded map, a golden caravan bell, a laurel of feathers, a crystal library, a ring of telescopes around the Sun.
   Crowns are the grandest icons of the pack: centred object, radiant light behind it.

## What to paint, where, and how it is finished

Your list of scene ids is `HZ\art\r5_ids_<name>.txt` (one id per line). What each id shows is in the request table of
its batch, `HZ\staging\<BATCH>\art_requests_<BATCH>.tsv` (columns `id, kind, title, subject, notes`); the content itself
is under `HZ\staging\<BATCH>\` if you want to know more.

| batch | what | kinds per id | finish |
|---|---|---|---|
| SR (world races) | event pictures (openings and finishes) | `event` (256 px) | `fin(cv)` |
| SR trophies | buildings granted to the winner | `icon` | `fin(cv, 'gold')` |
| SA, SB (sagas) | event pictures (openings and chapters) | `event` (256 px) | `fin(cv)` |
| SA, SB relics | buildings granted by a chapter | `icon` | `fin(cv, 'bronze')` |
| SA, SB crowns | the saga's final building | `icon` | `fin(cv, 'gold', 'gold')` |
| any expedition units | units | `icon` | `fin(cv, 'jade')` |

(If a request names another kind, follow the request and say so in your hand-back.)

Put your scenes in ONE new module `HZ\art\icons_r5_<name>.py` with `ICONS = {'<id>': function, ...}`. Do not edit any
other module, `paint.py`, the kits or `build_art.py`. Scene ids must be exactly the ids of your list. Render, review
and hand back exactly as `ROUND3_ART.md` says (sheet file names `out\r5_<name>_<mode>.png`).
