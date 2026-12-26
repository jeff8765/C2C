# Round 3 "Orbitals" artwork - addendum to ART_GUIDE.md and ROUND2_ART.md

Read `ART_GUIDE.md` first (the painter, the kit, coordinates, the style rules), then the "Files and commands" part of
`ROUND2_ART.md` (how to render through `build_art.py` and review with `r2_sheet.py`). Everything there still holds.
`HZ` = the `HorizonsDev` folder; this folder is `HZ\art`.

## The subject of this round

Cities that float in space. Almost every picture is one of three views; learn to draw each of them well once and
vary palette, angle, scale and what is next to the habitat from picture to picture:

1. **A habitat seen from outside** - a sphere, a wheel (torus with spokes), a cylinder with long mirror strips, a
   whole formation or belt of them - against black space with the Sun, the limb of Earth, the Moon, an asteroid or a
   comet. Hard light from one side, deep shadow on the other, no atmosphere haze. `K.space`, `K.stars`, `K.planet`,
   `K.limb`, `K.ring_station`, `K.cylinder_hab` exist in the kit; most hulls you will draw yourself.
2. **The inside of a spinning habitat** - the signature image of this round and the one a viewer has never seen:
   the ground curves UP to the left and to the right and closes overhead (a cylinder) or rises away in front of you
   like a valley that climbs into the sky (a torus). Fields, water, woods and towns lie on that inside-out landscape;
   light comes from a bright line or strip along the axis or from long window strips in the "sky" between land strips.
   Draw it as large concentric curved bands (land, window, land, window) wrapping round the picture with haze growing
   with distance - bold, readable, not fiddly. Write ONE good helper for this view in your module and reuse it.
3. **An object or people scene** indoors (a market, a council chamber, a workshop, a banner hall) on a simple backdrop
   (`K.interior`), with a hint of the curved floor or a window on space so that it could be nowhere else.

No text or numerals anywhere. No planets' surface scenes unless the request says so. Keep the light physically
plausible: in space shadows are black and one-sided; radiators glow dull red at most; mirrors are bright flat plates.

## What to paint, where, and how it is finished

Your list of scene ids is `HZ\art\r3_ids_<name>.txt` (one id per line). What each id shows is in the request table of
its batch, `HZ\staging\<BATCH>\art_requests_<BATCH>.tsv`, tab-separated columns `id, kind, title, subject, notes` (and
sometimes a sixth column `item`); the content itself (what the thing does, its Civilopedia text) is under
`HZ\staging\<BATCH>\` if you want to know more.

| batch | what | kinds per id | finish |
|---|---|---|---|
| OH (habitat hulls, life support, districts) | 29 ordinary buildings | `icon` | `fin(cv, 'steel')` |
| OW (wonders) | World and National Wonders | `icon` + `splash` from ONE scene function | World Wonder `fin(cv, 'gold', 'gold')`, National Wonder `fin(cv, 'silver', 'silver')` (the class is in the building XML: `iMaxGlobalInstances` = World, `iMaxPlayerInstances` = National; the batch notes list it too) |
| OP (power beaming, trade goods) | buildings and 3 resources | `icon` | buildings: `'steel'` in orbit, by body on a world as in ART_GUIDE (Earth `'steel'`, Mars / Titan `'copper'`, Luna `'steel'`); resources: `K.interior` + `K.token` medallion + emblem, `fin(cv, 'steel', vig=0.15)` |
| OT (tile improvements) | improvements, a unit, buildings | `icon` | improvements `fin(cv, 'violet')`, unit `fin(cv, 'jade')`, buildings `fin(cv, 'steel')` |
| OU (units) | 5 ships | `icon` | `fin(cv, 'jade')` |
| OE (events) | 18 event pictures | `event` (256 px) | `fin(cv)` |

Put your scenes in ONE new module `HZ\art\icons_r3_<name>.py` with `ICONS = {'<id>': function, ...}`. Do not edit any
other module, `paint.py`, the kits or `build_art.py`. Scene ids must be exactly the ids of your list.

Render (from this folder, in Bash; ALL your scenes of one mode in ONE command, 10-minute timeout, never one picture at
a time - Python start-up costs one to three minutes here and other painters are rendering at the same time):

    PAINT_MODE=icon   python build_art.py render id1 id2 ...
    PAINT_MODE=splash python build_art.py render id1 id2 ...
    PAINT_MODE=event  python build_art.py render id1 ...

Review with contact sheets and the Read tool (at least two review rounds; fix what does not read at 64 px, is cropped
by the frame or hidden by a wonder's badge, looks empty or cut off in the widescreen splash, or resembles a neighbour;
re-render only what you changed):

    python r2_sheet.py icon   r3_ids_<name>.txt out\r3_<name>_icon.png
    python r2_sheet.py splash r3_ids_<name>.txt out\r3_<name>_splash.png
    python r2_sheet.py event  r3_ids_<name>.txt out\r3_<name>_event.png

A sheet with many pictures is large: make sheets of at most 15 icons, 9 splashes or 8 event pictures (pass a
comma-separated id list instead of the file). `python build_art.py status` lists scene functions still missing.

## Hand back

Final message: the module path, how many scenes of each kind are rendered (and any that are not, with the reason),
the paths of your final contact sheets, and an honest list of the pictures you are least satisfied with.
