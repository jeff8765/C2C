# Round 6 "Atlas" artwork - addendum to ART_GUIDE.md and ROUND2-5_ART.md

Read `ART_GUIDE.md` first (the painter, the kit, coordinates, the style rules), then the "Files and commands" part of
`ROUND2_ART.md` and all of `ROUND3_ART.md` (rendering through `build_art.py`, contact sheets, hand-back). Everything
there still holds. `HZ` = the `HorizonsDev` folder; this folder is `HZ\art`. The round itself is described in
`HZ\content\ROUND6_GUIDE.md`; what the tools changed for it is in `HZ\tools\R6_TOOLS.md`.

## The subject of this round

The world gets wider: **natural wonders** on Earth and across the Solar System, **new peoples**, the **spirit of each
age**, and the slow road **outbound** to the stars. The mood is wonder at real places - a traveller's first sight of
something vast. Keep the house style (bold shapes, clean light, readable small), and paint real places truly: the
right colours of the rock, the right number of towers, the right sky for that world (Mars has a butterscotch sky and
a small pale Sun; the Moon, Io, Europa, Callisto, Enceladus, Triton, Umbriel have black skies and hard shadows; Titan
is orange haze; Venus is a furnace-yellow overcast). No text or numerals anywhere; no flags of present-day nations.

## What to paint, where, and how it is finished

Your lists of scene ids are `HZ\art\r6_ids_<name>_<kind>.txt` (one list per kind: `icon`, `splash`, `event`,
`portrait`, `flag`; one id per line; an id that is in both the icon and the splash list is ONE scene function drawn
in two modes, as the wonders of earlier rounds). What each id shows is in the
request table of its batch, `HZ\staging\<BATCH>\art_<BATCH>.tsv`, tab-separated columns `id, kind, subject, brief` -
the brief was written for you by the author who researched the place; follow it. Rows whose subject or brief starts
with `=` are aliases made by the tools (not yours), rows of kind `model` belong to the 3D modellers (but read the model brief
of a wonder before painting its picture: your painting and the model on the map must be the same place in the same
colours). The content itself is under `HZ\staging\<BATCH>\` if you want to know more.

| batch | what | kind | finish |
|---|---|---|---|
| AN, AS (natural wonders) | the discovery picture shown when a player first sees the wonder, and the wonder's button | `splash` (720x480) + `icon` from ONE scene function | splash: `fin(cv)` - a painting, no medal frame (if the house finish for splashes adds a class border, use the plainest one and say which); icon: `fin(cv, 'jade')` - the emblem the brief describes, readable at 64 px (it is also the icon of the wonder's "Wonder of Nature" building) |
| AA (spirit of the age) | one picture per era for the popup | `event` (256) | `fin(cv)` |
| AA spirits | 30 event-only buildings | `icon` | `fin(cv, 'gold')` - they are an age's emblem: one bold symbol each, three of an era clearly different in colour and shape |
| AB (generic landmark buildings) | 7 ordinary buildings | `icon` | as ordinary buildings of their age in ART_GUIDE |
| AO (outbound wonders) | 6 World Wonders | `icon` + `splash` from ONE scene function | `fin(cv, 'gold', 'gold')` |
| AO, AX, AY events | report, letter and survey popups | `event` (256) | `fin(cv)` |
| AX | the Worldship Yard (National Wonder: `icon` + `splash`), six worldships (`icon`, units), six memorials (`icon`) | as listed | yard `fin(cv, 'silver', 'silver')`, ships `fin(cv, 'jade')`, memorials `fin(cv, 'bronze')` |
| AP, AQ (peoples) | leader portraits and flag emblems | `portrait`, `flag` | exactly as round 2 did its twelve leaders and four flags: `ROUND2_ART.md`, section on portraits and flags (sizes, the "art of their own culture" rule, what the tools make from your masters) |

**The square rule for natural wonders (important).** The tools cut a centred square (480x480 of the 720x480 picture)
out of every natural-wonder painting and scale it to 256 for the event popup of that wonder's story. So compose each
wonder painting with the wonder itself inside the central square and only sky, foreground and setting in the two side
strips - the picture must work both as the wide painting and as the square crop. Check both in review:
`python build_art.py crop <ids or an r6_ids file>` writes the exact 256x256 squares the pack will cut
(`art\out\crop_<id>.png` and `crop_sheet.png`).

**Natural wonder paintings are landscapes, not icons.** One place, one viewpoint (the classic one the brief names), a
real sky, depth (foreground, the wonder, distance), one small sign of scale where the brief allows it (a figure, a
boat, a rover, a bird). Forty-six of them will sit side by side in the Civilopedia: vary time of day and palette
across your set so that they do not blur into each other.

Put your scenes in ONE new module `HZ\art\icons_r6_<name>.py` with `ICONS = {'<id>': function, ...}` (portraits and
flags as round 2 registered them - see how `build_art.py` finds them). Do not edit any other module, `paint.py`, the
kits or `build_art.py`; if a tool does not know one of your ids or kinds, tell the tools engineer (teammate
`r6-tools`) by message and go on with the next picture. Scene ids must be exactly the ids of your list. Render in
batches (ALL your scenes of one mode in ONE command - Python start-up costs one to three minutes here and other
painters render at the same time), review with contact sheets and the Read tool in at least two rounds, as
`ROUND3_ART.md` describes (sheet file names `out\r6_<name>_<mode>.png`; at most 9 splashes or 15 icons or 8 event
pictures or 6 portraits per sheet).

## Hand back

Final message: the module path, how many scenes of each kind are rendered (and any that are not, with the reason),
the paths of your final contact sheets, and an honest list of the pictures you are least satisfied with.
