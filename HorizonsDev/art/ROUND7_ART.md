# Round 7 "Tapestry" artwork - addendum to ART_GUIDE.md and ROUND2-6_ART.md

Read `ART_GUIDE.md` first (the painter, the kit, coordinates, the style rules), then the "Files and commands" part of
`ROUND2_ART.md` and all of `ROUND3_ART.md` (rendering through `build_art.py`, contact sheets, hand-back). Everything
there still holds. `HZ` = the `HorizonsDev` folder; this folder is `HZ\art`. The round itself is described in
`HZ\content\ROUND7_GUIDE.md`; what the tools changed for it is in `HZ\tools\R7_TOOLS.md`.

## The subject of this round

Round 7 weaves 141 new **technologies** into the mod's tech tree, in 19 threads (the Loom, the Hearth, the Tally, the
Chart, the Hour, the Keel, the Remedy, the Song, the Scales, the Purse, the Arch, the Furrow, the Forge, the Word,
the Lamp, the Naturalist, the Engine, the Orbit, the Deep), with the buildings and wonders each technology unlocks,
new civics, new map resources and stories. The mood is craft: hands, tools, workshops, instruments - how things are
MADE and KNOWN. Keep the house style (bold shapes, clean light, readable small). No text or numerals anywhere (a
page of a book or a dial may carry strokes that suggest writing or ticks, never letters or digits); no flags of
present-day nations; no logos.

## Kinds of picture and their finish

| what | kind | finish |
|---|---|---|
| technology (`hz_tech_<name>`) | `icon` | `fin(cv, 'azure')` - an EMBLEM, not a scene: ONE object of the craft, large, on a calm backdrop (`K.parchment` for the ages before the Industrial era, `K.interior` or a plain graded field after it, `K.space` for the space threads). It is shown at 48 to 64 pixels in the tech tree next to 1,000 other tech icons: a bold silhouette in two or three colours. No frame badge. |
| ordinary building | `icon` | as ART_GUIDE: `'bronze'` before the Industrial era, `'steel'` from it on; space buildings by body |
| World Wonder | `icon` + `splash` from ONE scene function | `fin(cv, 'gold', 'gold')` |
| National Wonder (each thread's capstone hall and others) | `icon` + `splash` | `fin(cv, 'silver', 'silver')` |
| unit | `icon` | `fin(cv, 'jade')` |
| civic (`hz_civic_<name>`) | `icon` | `fin(cv, 'copper')` - a symbol of the institution (scales, a seal, a ballot urn, a sheaf, a key), one per civic, the civics of one category clearly different from each other |
| map resource (`hz_bonus_<name>`) | `icon` | the resource language of ART_GUIDE: `K.interior(...)` backdrop + `K.token(...)` medallion + the thing itself, `fin(cv, 'steel', vig=0.15)` |
| story (event) | `event` (256) | `fin(cv)` |

A technology and the main building it unlocks are often the same subject (Water Clocks and a clepsydra court). Make
them different pictures: the technology icon shows the OBJECT or principle (the dripping vessel with its float), the
building icon shows the PLACE (the court with the clock in it).

## Lists, modules, rendering

Your lists of scene ids are `HZ\art\r7_ids_<name>_<kind>.txt` (one id per line; an id in both the icon and the
splash list is ONE scene function drawn in two modes). What each id shows is in the request table of its batch,
`HZ\staging\<BATCH>\art_<BATCH>.tsv` (`id, kind, subject, brief`) - the brief was written by the author who
researched the subject; follow it, and read the item's Civilopedia text in the batch's GameText file when the brief
is thin. Real buildings and machines must be recognisable as themselves: the right number of towers, the right
silhouette, the right colours.

Put your scenes in ONE new module `HZ\art\icons_r7_<name>.py` with `ICONS = {'<id>': function, ...}`. Do not edit any
other module, `paint.py`, the kits or `build_art.py`; if a tool does not know one of your ids or kinds, say so in
your report and go on with the next picture. Render in batches (ALL your scenes of one mode in ONE command - Python
start-up costs one to three minutes here and other painters render at the same time), review with contact sheets and
the Read tool in at least two rounds as `ROUND3_ART.md` describes (sheet file names `out\r7_<name>_<mode>.png`; at
most 9 splashes or 15 icons or 8 event pictures per sheet). Never wait for a "completion notice" of a background
render: start it, then stay in a foreground wait loop until its output appears.

## Hand back

Final message: the module path, how many scenes of each kind are rendered (and any that are not, with the reason),
the paths of your final contact sheets, and an honest list of the pictures you are least satisfied with.
