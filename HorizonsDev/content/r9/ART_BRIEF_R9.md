# Round 9 "Firmament" - brief for a painter

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`, `R9` = `HZ\content\r9`. Your batches and your module name are in your task.

You paint the pictures of your batches with the pack's procedural painter (Python + numpy + Pillow: one scene
function per picture). Nothing is drawn by hand and nothing is downloaded: every picture is original, made from
shapes, light and colour in code.

## Read, in this order

1. `R9\AGENT_RULES_R9.md` (hard rules; rule 6 about long jobs matters for rendering. Its rule 2 is partly out of
   date: round 8 is CLOSED since 2026-11-16 01:55, so rendering is allowed - but still never the game, the bench or
   anything of `HZ\tools`);
2. `HZ\art\ART_GUIDE.md` (the painter, the kit, coordinates, the style rules - and its instruction to read
   `kit_test.py` / `extra_test.py` and look at the example sheets first);
3. `HZ\art\ROUND8_ART.md`, `HZ\art\ROUND7_ART.md` (the table of finishes for buildings and wonders holds),
   `HZ\art\ROUND3_ART.md` (round 3 was the first orbital round: contact sheets, review rounds, how space was painted);
4. two existing scene modules as models of good work: `HZ\art\icons_r6_outbound.py` (wonders: icon + splash from one
   scene function) and one round-3 module (`HZ\art\icons_r3_*.py`: habitats, hulls, districts);
5. your request tables `HZ\staging\<B>\art_<B>.tsv` (columns `id, kind, subject, brief`): every row of kind `icon`
   or `splash` is yours (rows of kind `glyph` or `model` are not). An id with both an `icon` and a `splash` row is
   ONE scene function, rendered in two modes. For what a thing IS, read its text in
   `HZ\staging\<B>\XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml` (the reviews changed some subjects
   after the request tables were first written - the tables were updated, but where table and text disagree the TEXT
   is right: paint the text and say so in your hand-back).

## The subject of this round, and its one danger

Round 9 gives orbital cities - free-flying habitats of hundreds of thousands of people - as much to build as cities
on Earth: observatories and laboratories, wardens and rescue, foundries, harbours, schools and kitchens and playing
fields, theatres and courts, charters, places bound to a reach of the Solar System, the first map resources of open
space, and 55 World Wonders, most of them real proposals (Noordung, Oberth, von Braun, Glaser, Pearson, Forward,
Shkadov ...).

**The danger is four hundred pictures of a grey machine on black.** Avoid it deliberately:

* A habitat has an INSIDE, and most of these buildings are inside it: a landscape that curves up and over, sunlight
  let in by mirrors in long strips, trees, water, streets, crowds. Daily life, culture, schools, markets, councils,
  clinics and most laboratories are painted as interiors with people at human scale - warm light, green, brick,
  cloth, water - with ONE sign that this is not Earth (the up-curving ground, a window strip of stars, a far side
  overhead).
* Outside scenes get a PLACE: the blue limb of the Earth for near-Earth things, a huge close Sun and hard shadows for
  the sunward line, tumbling rock for the belt, a banded giant, a small cold Sun and blue-black dark beyond Neptune.
  Vary the backdrop inside your module.
* One bold object per icon that reads at 48 pixels; neighbours on a sheet must differ in silhouette AND in main
  colour. Before rendering, write the list of your scenes with the one shape and the two colours of each, and change
  any two that are alike.
* Real proposals must be recognisable as themselves (a von Braun wheel is a wheel with spokes and a hub; a Stanford
  torus is not a Bernal sphere; an Echo balloon is a plain shining sphere). Check the brief and the pedia text.

No text, letters or digits anywhere; no flags of present-day nations; no logos; no likeness of a living person.

## Finishes

Buildings, National Wonders and World Wonders exactly as `ROUND7_ART.md` / `ROUND8_ART.md` (a wonder: icon + splash
from ONE scene function, `fin(cv, 'gold', 'gold')`). Additions:

| what | finish |
|---|---|
| a charter (`hz_charter_*`, batch BG) | the eight charters share ONE motif - a sealed charter plate held up before the part of the habitat it sets apart - and differ by the scene behind it and by colour; the four buildings of a charter's line take up that colour as an accent |
| map resource of open space (`hz_bonus_*`, batch BR) | `icon`: the thing itself, alone, large, on black with its place hinted (as round 7's resource icons, `fin(cv, 'steel')` unless ROUND7_ART names another finish for resources) |
| tile improvement (`hz_impr_*`, batch BR) | the worked plot seen from above at a slant, `fin(cv, 'steel')` |
| trade good (`hz_bonus_*` of batch BI) | the good itself, large, as round 3's trade goods (`HZ\art\icons_r3_*.py`) |

## Modules and rendering

One module: `HZ\art\icons_r9_<name>.py` with `ICONS = {'<id>': function, ...}` (`<name>` is in your task). Scene ids
are exactly the ids of the request tables. Render through your own module as the example modules do. At most TWO
render processes of yours at a time; all scenes of one mode in one command where the module allows it; sheet files
`HZ\art\out\r9_<name>_<mode>.png` (at most 15 icons or 9 splashes per sheet). Never wait for a "completion notice"
of a background render: start it, then stay in a foreground wait loop (one command of at most 9 minutes, repeated)
until its output appears. Before you start rendering, look for stray `python icons_r9_<name>.py` processes of an
earlier attempt and leave them to finish or stop them. Check `df -h /c` before large renders; delete superseded
sheets and scratch renders of your own.

Do not edit any other file in `HZ\art` and nothing outside it. Do not spawn agents.

Do the whole task in ONE turn: review with the contact sheets and the Read tool in two rounds at most (the second
only for pictures that failed the first look): fix whatever is unclear, cropped by the frame, hidden by the badge,
too dark, or too similar to a neighbour. At hand-back the ids of your module's `ICONS` and of your request tables
must match exactly (none missing, none extra) - check it with a few lines of Python and say the counts.

## Hand back

END YOUR TURN with your hand-back as your final text, at most ten lines: the module path; how many scenes of each
kind are rendered (and any that are not, with the reason); the paths of your final contact sheets; the pictures you
are least satisfied with; any request whose table and text disagreed.
