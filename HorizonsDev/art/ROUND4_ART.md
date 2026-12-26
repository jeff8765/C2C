# Round 4 "Curiosities" artwork - addendum to ART_GUIDE.md, ROUND2_ART.md and ROUND3_ART.md

Read `ART_GUIDE.md` first (the painter, the kit, coordinates, the style rules), then the "Files and commands" part of
`ROUND2_ART.md` and all of `ROUND3_ART.md` (rendering through `build_art.py`, contact sheets, hand-back). Everything
there still holds. `HZ` = the `HorizonsDev` folder; this folder is `HZ\art`.

## The subject of this round

The strange, funny and wonderful side of real history: follies (a house shaped like a pineapple, an elephant you can
live in, a duck-shaped shop, a park of stone monsters, fountains that soak the guests), cabinets of curiosity (a
narwhal tusk sold as a unicorn horn, a chess-playing automaton in a turban, an unreadable manuscript), happy accidents
(a mouldy dish, a melted chocolate bar, goats that dance), hoaxes and bloodless wars (bat-winged people on the Moon,
a soup kettle with a bullet hole, a pig in a potato patch), famous animals (a dog waiting at a station, a bear
carrying a shell, a sheep, a duck and a rooster in a balloon basket) and travelling players.

**This round may be funny.** A picture should tell its joke at a glance: the comic moment, the absurd object, the
surprised face. Keep the house style (bold shapes, clean light, readable at 64 px) and let the subject carry the
humour - exaggerated scale, one expressive pose, a telling detail (the hermit's long beard, the dry seat in the middle
of the soaked garden). Nothing gory, nothing cruel, no text or numerals anywhere.

Most pictures are one of three kinds of view:

1. **An odd building in its landscape** (follies, curiosity houses) - the real silhouette exaggerated just enough to be
   recognised: a giant pineapple on a garden pavilion, a six-storey elephant with a howdah, a white duck building
   by a road, a broken stone column with windows. Daylight, a bit of sky and ground, people for scale.
2. **An interior or a stage** (cabinets, theatres, laboratories) - `K.interior` with shelves, specimens, a stage
   curtain, a lab bench; one strong focal object.
3. **A scene with people or animals** (events, players) - two to five figures or animals in a simple setting, one
   clear action. Draw animals with care: they are the stars of batch QZ.

## What to paint, where, and how it is finished

Your list of scene ids is `HZ\art\r4_ids_<name>.txt` (one id per line). What each id shows is in the request table of
its batch, `HZ\staging\<BATCH>\art_requests_<BATCH>.tsv` (columns `id, kind, title, subject, notes`, sometimes a sixth
column `item`); the content itself is under `HZ\staging\<BATCH>\` if you want to know more.

| batch | what | kinds per id | finish |
|---|---|---|---|
| QF (follies) | World and National Wonders | `icon` + `splash` from ONE scene function | World Wonder `fin(cv, 'gold', 'gold')`, National Wonder `fin(cv, 'silver', 'silver')` (the class is in the building XML: `iMaxGlobalInstances` = World, `iMaxPlayerInstances` = National) |
| QC (cabinets of curiosity) | wonders, ordinary buildings, a set wonder | wonders `icon` + `splash`, buildings `icon` | wonders as QF; ordinary buildings `fin(cv, 'bronze')` |
| QP (travelling players) | units (and maybe a mission button) | `icon` | units `fin(cv, 'jade')`; a mission or other button `fin(cv, 'violet')` |
| QA, QH, QZ (events) | event pictures | `event` (256 px) | `fin(cv)` |
| QZ memorial buildings | ordinary buildings granted by events | `icon` | `fin(cv, 'bronze')` |

Put your scenes in ONE new module `HZ\art\icons_r4_<name>.py` with `ICONS = {'<id>': function, ...}`. Do not edit any
other module, `paint.py`, the kits or `build_art.py`. Scene ids must be exactly the ids of your list. Render, review
and hand back exactly as `ROUND3_ART.md` says (sheet file names `out\r4_<name>_<mode>.png`).
