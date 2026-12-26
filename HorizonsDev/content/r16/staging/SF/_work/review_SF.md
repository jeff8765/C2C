# Review of batch SF (round 16 "Sunward") - r16-rev-x, 2026-12-08

Validator before `ERRORS: 0  WARNINGS: 0`, after `ERRORS: 0  WARNINGS: 0`. `verify_sf.py`: 0 problems before and after.

## FIXLIST X3 - DONE

`gen_sf.py`: the five stage stories (GLITTER, ARCS, RINGS, VEIL, ENTIRE) now carry a rule ("stage_k: the world's
current stage is k (decision 11.2)") -> `<PythonCanDo>hzSunwardStory</PythonCanDo>` on each; their BuildingsRequired
STAGE_k gate is kept, as r16-py asked (INTERFACE_CHANGES 2026-12-08). The key names are SW's own: `HzSunwardData.STORIES`
maps EVENTTRIGGER_HZ_SW_GLITTER..ENTIRE -> stage_1..stage_5 (checked in the staged SW). `verify_sf.py` learned the
exemption (`STAGE_RULE`: the plan rows still say "none"). Diff of the trigger file: exactly five added PythonCanDo lines.
Consequence (intended by decision 11.2): a player who joins late, or a turn on which the stage jumps by two, skips the
stage story it missed.

## Gifts against the column (171-188)

Settled great specialists (1-2), culture 10,000-15,000, gold +10,000 / -15,000 speed-scaled, 15-20 happy turns, +2
health; one free choice each; no iTechPercent / iFood / Properties. Inside round 15 LP's band at the same columns. Sound.

## Facts

Spot-checked in the fetched pages: IKAROS 21 May / 10 June 2010; MESSENGER 18 March 2011, 100 % map 6 March 2013, impact
30 April 2015; Goldstone 1975 = 30 kW DC over 1.5 km, 26 m dish, 7.3 x 3.5 m rectenna, 80 % (Wireless power transfer);
Dyson 3 June 1960; 9.08 uN/m2, IKAROS 196 m2 / 1.12 mN; L = 3.828e26 W, 1 in 2.2 billion; Kardashev 4e12 / 4e26 W;
2009 collision 11.7 km/s, 789 km. No living person named, no brand.

## Changed (gen_sf.py, texts only)

1. **Mirrors over Mars**: the Znamya 2 spot of 4 February 1993 is told by three live texts (BX, TD, LB) AND by ST's
   Mirror Beam pedia, which the player reads in the same moment (the story fires on those markers). The body now
   keeps Oberth (his own 1923 claim: a 100 km mirror making the cold north habitable) and the Znamya 2.5 of 5 February
   1999 (25 m, a spot 7 km wide as bright as five to ten full moons, caught on its supply ship's antenna, tore, burned
   up) - `web\Space mirror (geoengineering).txt`, `web\Znamya (satellite).txt`. 101 words (window 60-110). `names_r16.py --batch SF`: exit 0.
2. **The Survey of the Stations**: dropped the closing geostationary-slot comparison (told by MF's berth pedia, by the
   live BZ text and again by SF's own "A Rival Field"); it now ends "There are only so many, and nobody can chart
   more: whoever fills the most of them will lead the swarm."

## Overlaps left as they are

A Rival Field (Outer Space Treaty article II wording, Bogota 1976 abandoned) - different details from BZ; Close to
the Fire (Parker's shield) - RS / RZ tell the probe, not the shield; Driver Sings (O'Neill 1974, Mercury's 9 MJ/kg) -
BI tells Mass Driver 1. Acceptable.

## For the bench

Each stage story fires once, only while its stage is current; a late joiner gets only the current stage's story;
The Driver Sings' second choice adds one field's mass (callback, SW).
