# Round 8 "Crescendo" artwork - addendum to ART_GUIDE.md and ROUND2-7_ART.md

Read `ART_GUIDE.md` first (the painter, the kit, coordinates, the style rules), then the "Files and commands" part of
`ROUND2_ART.md`, all of `ROUND3_ART.md` (contact sheets, review rounds, hand-back) and `ROUND7_ART.md` (its table of
finishes holds unless this file says otherwise). `HZ` = the `HorizonsDev` folder; this folder is `HZ\art`. The round
itself is described in `HZ\content\ROUND8_GUIDE.md`.

## The subject of this round

Round 8 makes every part of the game louder and gives it endings: twenty more threads of technology (sport, the
visual arts, theatre, literature, hospitality, optics, chemistry, mining, land transport, flight, statecraft,
intelligence and policing, fortification, public safety, philosophy, animals, gardens, weather, the home, the mind),
five destinies for the end of the game (the Swarm, the Voyage to other stars, the Garden of living worlds, the
Concord of the Solar System, the Chronicle of humankind), the Great Filters (crises), and things the pack never made
before: about a hundred units, about a hundred promotions, six religions, eight corporations, three specialists,
sixteen animals, twenty-four native cultures, improvements, projects, civics, stories. Keep the house style (bold
shapes, clean light, readable small). No text, letters or digits anywhere; no flags of present-day nations; no logos;
no likeness of a living person; no religious figure drawn as a person where the faith forbids images.

## Kinds of picture and their finish (additions to ROUND7_ART)

| what | kind | finish |
|---|---|---|
| unit | `icon` | `fin(cv, 'jade')` - the unit as ONE figure or craft in its setting, its era readable (dress, weapon, hull). Space units on `K.space`; Earth units on their ground or sea |
| promotion / unit combat (`hz_promo_*`, `hz_ucombat_*`) | `promo` | an EMBLEM that reads at 32 pixels: one bold object (a crossed pair, a shield, a wing, a lamp ...) on a plain round field, two colours, `fin(cv, 'jade')`. The ranks of one line are ONE emblem with a growing number of small marks (pips, chevrons, stars - never digits). Lines of one batch clearly different from each other |
| religion (`hz_rel_*`) | `icon` | the faith's sign, large, on a calm field, `fin(cv, 'gold')`; its greyed twin (id ending `_d`) is produced by the tools, do not paint it. Follow the author's brief exactly (e.g. Bon is a mountain under a sun, not its swastika-like sign) |
| corporation (`hz_corp_*`) | `icon` | a trade sign of the firm (goods, a ship, a crate, a sail ...), `fin(cv, 'copper')` |
| specialist (`hz_spec_*`) | `icon` | the person at work, half-figure, `fin(cv, 'bronze')` |
| project (`hz_proj_*`) | `icon` + `splash` from ONE scene function | `fin(cv, 'gold', 'gold')` like wonders |
| improvement / route (`hz_impr_*`) | `icon` | the worked tile seen from above at a slant, `fin(cv, 'steel')` |
| culture wonder / culture unit (batch WC) | `icon` | as wonders / units; the people's own art and dress, respectfully |
| animal (batch WA) | `icon` | the animal in its habitat, whole and recognisable, `fin(cv, 'jade')` |
| marker of a destiny (granted station) | `icon` | an emblem of the achievement (a sail leaving a sun, a green planet ...), `fin(cv, 'silver')` |
| `glyph`, `reskin`, `model` | - | NOT for painters: glyphs (font signs), re-skinned textures and 3D models are made by other agents |

Everything else (technologies, buildings, wonders, civics, stories) as `ROUND7_ART.md`.

## Modules and rendering

One module per painter: `HZ\art\icons_r8_<name>.py` with `ICONS = {'<id>': function, ...}` (`<name>` is given in
your task). Scene ids are exactly the ids of the request tables. Render through your own module as the example
modules do; the round-8 packing step will be added to the tools later and packs your pictures from your module, so
an id must not change once rendered. At most TWO render processes of yours at a time (many painters render at once
and the machine runs out of memory otherwise); ALL scenes of one mode in one command where the module allows it;
sheet files `out\r8_<name>_<mode>.png` (at most 15 icons, 9 splashes or 8 event pictures per sheet). Never wait for
a "completion notice" of a background render: start it, then stay in a foreground wait loop (one command of at most
9 minutes, repeated) until its output appears. Before you start rendering, look for stray `python icons_r8_<name>.py`
processes of an earlier attempt of yours and leave them to finish or stop them.

## Hand back

Final message: the module path, how many scenes of each kind are rendered (and any that are not, with the reason),
the paths of your final contact sheets, and an honest list of the pictures you are least satisfied with.
