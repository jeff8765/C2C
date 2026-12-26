# -*- coding: utf-8 -*-
"""Batch AS (Horizons round 6 "Atlas"): Wonders of the Solar System - 18 natural wonders.

ONE table (WONDERS) holds every name, number and text; this script writes
  Modules/Horizons/Horizons_AS_CIV4FeatureInfos.xml
  XML/GameText/Modules/Horizons/Horizons_AS_CIV4GameText.xml
  art_AS.tsv
relative to the batch folder (the parent of _work). Run: python gen_as.py

ORDER MATTERS. NaturalWonders.placeNaturalWonders() places features in feature-index order (= file order inside this
module) and refuses any plot within 2 plots of a wonder already placed. So the wonders whose bodies are smallest come
first (9-plot moons, then 21-plot moons, Titan, the Moon, the inner planets; on a shared body the wonder with fewer
candidate plots first: Tycho before Shackleton, Valles Marineris before Olympus Mons), the giant planets after their moons, and
the two free-space wonders last (Arrokoth before Halley, because KBO plots are scarce and Halley's outer-system plots
are everywhere, including next to the moons).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BATCH = os.path.dirname(HERE)

SOUND = "ASSS_ASTEROIDS_SELECT_AMB"   # live value of 21 of the 25 Pepper2000 space features

# Each row:
#  NAME, display name, body, terrains, (food, production, commerce), iMovement, iDefense, extra flags dict,
#  pedia text, art: (model subject, model brief), (icon subject, icon brief), (splash subject, splash brief)
WONDERS = [
# ---------------------------------------------------------------- 9-plot moons (5 plots on Duel to Small maps)
dict(
 name="LOKI_PATERA", display="Loki Patera", body="IO", terrains=["TERRAIN_IO"],
 yields=(0, 3, 2), move=1, defense=0, flags={},
 pedia="Loki Patera is the largest lava lake known in the Solar System: a horseshoe of dark, crusted lava about 200 km across, wrapped around islands of colder rock. Io is volcanic because Jupiter's tides knead its interior. The first sign came in March 1979, when Linda Morabito spotted an eruption plume in a Voyager 1 navigation picture, and Loki was among the hot spots Voyager found. Since then telescopes on Earth have watched it brighten and fade as its crust founders and sinks in slow waves. In December 2023 and February 2024 Juno passed within about 1,500 km of Io and saw sunlight glint off a lava surface as smooth as glass.",
 model=("Horseshoe lava lake on Io",
  "LOW RELIEF, not a mountain. Plan: a dark lava lake shaped like a thick horseshoe or letter D, filling about 75 percent of the plot, wrapped around a large flat island of paler rock in its middle (island about one third of the lake's width) plus two or three small islets; the lake lies in a shallow depression with a low cliff rim (rim height at most 10 percent of the game mountain). Colours: lake crust near-black glassy basalt (RGB 28,24,22) with a glossy specular finish so it catches the light; a thin glowing line of molten lava along the inner and outer shores, emissive orange-red (255,110,30) fading to dull red (150,40,20) - exaggerate this glow, it is what makes the wonder read; island pale greyish yellow (195,185,140). Ground around it is Io's sulphur crust: mottled mustard yellow (215,195,90), white sulphur-dioxide frost patches (235,235,220), rusty orange-red sulphur streaks (200,100,50) and a few small black pits; no atmosphere, hard shadows."),
 icon=("Glowing horseshoe of lava",
  "A black horseshoe-shaped lake seen from above on a mustard-yellow ground, its edges traced by a thin glowing orange line, a pale island in the middle. Simple, high contrast, readable at 64 pixels."),
 splash=("Loki's lava lake from orbit",
  "View from low orbit over Io, Jupiter's banded disc huge and pale in a black sky at the top. Below, the dark horseshoe of Loki Patera spreads across the yellow, orange and white sulphur plains; fine orange-red glowing cracks line its shores, and a streak of sunlight glints off the glass-smooth lava surface. Far off on the curved horizon a faint blue-white umbrella-shaped volcanic plume rises from another vent."),
),
dict(
 name="CONAMARA_CHAOS", display="Conamara Chaos", body="EUROPA", terrains=["TERRAIN_EUROPA"],
 yields=(1, 0, 3), move=1, defense=0, flags={},
 pedia="Conamara Chaos looks like a pane of ice smashed and refrozen before the pieces could drift apart: rafts of old, ridged crust up to about 13 km across, shifted and turned, set in a lumpy matrix stained reddish brown. NASA's Galileo orbiter photographed it in February and December 1997, and it was named after Connemara in western Ireland. Many rafts can be fitted back together like a jigsaw, which suggests they once floated in water, slush or soft warm ice. That is part of the evidence that Europa hides a salty ocean under its shell; the reddish material may be salts from below. Europa Clipper, launched in 2024, is due to study Europa from 2030.",
 model=("Broken ice rafts on Europa",
  "LOW RELIEF. Plan: eight to twelve flat-topped polygonal ice plates of very different sizes (the largest about one third of the plot wide) scattered across most of the plot, slightly tilted and rotated, standing 5 to 15 percent of the game mountain's height above a lower, lumpy, hummocky matrix that fills the gaps; one small twin-peaked block of ice pokes up higher than the rest. The tops of the plates keep fine parallel grooves and ridges that once lined up from plate to plate (show two such ridge lines broken and offset between neighbouring plates). Colours: plates white with a faint blue cast (225,228,232); the matrix reddish brown and rough (150,95,60) grading to darker brown in the deepest gaps (110,70,45). Ground around: smooth cream-white ice (232,226,214) crossed by long brown double ridges (165,115,80). Hard shadows, black sky."),
 icon=("Jigsaw of ice rafts",
  "Five or six white, slightly bluish polygonal ice plates like broken jigsaw pieces, separated by reddish-brown cracks, seen from above. Clean shapes, strong contrast."),
 splash=("Chaos terrain of Europa",
  "From a few hundred kilometres above Europa: a field of white ice rafts with crisp shadows lies jumbled in reddish-brown rubble, long brown ridges running off to a curved horizon. In the black sky Jupiter hangs as a huge striped crescent, its Great Red Spot visible. Cold, quiet, sharply lit."),
),
dict(
 name="TIGER_STRIPES", display="Tiger Stripes of Enceladus", body="ENCELADUS", terrains=["TERRAIN_ENCELADUS"],
 yields=(1, 0, 4), move=1, defense=0, flags={},
 pedia="From four parallel cracks at the south pole of Enceladus, a moon only about 500 km wide, jets of water vapour and ice grains shoot into space and feed one of Saturn's rings. The cracks, nicknamed the tiger stripes, are each about 130 km long and some 35 to 40 km apart; they are warmer than the ice around them and, in enhanced-colour pictures, blue-green with coarse fresh ice. Cassini discovered the plumes in 2005 and later flew through them as low as 50 km. The grains carry salt, silica, organic molecules and phosphate, signs of a global ocean under the ice that touches a rocky floor. These are ingredients for life; no life has been found.",
 model=("Four fractures with ice plumes",
  "RELIEF PLUS PLUMES. Plan: four parallel, gently curved trenches crossing the plot from edge to edge at equal spacing (about one fifth of the plot apart); each trench is a narrow V-shaped groove flanked by two low raised ridges (ridge height about 10 percent of the game mountain). From each trench rise two or three thin vertical jets: translucent, soft-edged white columns (white 245,248,255 at the base fading to fully transparent) about 1.5 times as tall as the game mountain, slightly fanning out at the top - they must stay translucent so they do not hide neighbouring plots. Colours: the ground is the brightest snow-white of any body (240,242,245) with fine grooves; the trenches and their ridges are tinted pale blue-green (150,200,200) - this is how they appear in the famous enhanced-colour pictures and is what makes them readable; in true colour they would be only slightly greyer than the white ice. Black sky, hard shadows."),
 icon=("Four blue stripes, white jets",
  "Four parallel blue-green stripes on brilliant white ice, with thin white jets spraying up from them against a black sky. Simple and crisp."),
 splash=("Backlit plumes of Enceladus",
  "Enceladus seen as a thin bright crescent against the black sky, lit from behind by the distant Sun, with dozens of fine glowing jets of ice spraying from its south pole into a soft fan-shaped glow. Saturn's rings cross the background as a thin bright line, and the planet itself is a pale banded arc at one edge."),
),
# ---------------------------------------------------------------- 21-plot moons (9 on Duel and Tiny)
dict(
 name="WUNDA", display="Wunda Crater", body="UMBRIEL", terrains=["TERRAIN_UMBRIEL"],
 yields=(1, 0, 2), move=1, defense=0, flags={},
 pedia="Wunda is a crater on Umbriel, the darkest of the large moons of Uranus, and on its floor lies the brightest thing on that sombre face: a ring of pale material at least 10 km wide. The crater is about 131 km across and lies near Umbriel's equator. Voyager 2 photographed it in January 1986; it is still the only spacecraft to have visited Uranus, so those few distant pictures are all we have. What the bright ring is remains uncertain. One recent suggestion is a deposit of carbon dioxide frost, trapped and kept in the cold of the crater. It is named after Wunda, a dark spirit in Aboriginal Australian mythology.",
 model=("Dark crater, bright floor ring",
  "SHALLOW CRATER. Plan: a round crater filling about 75 percent of the plot with a low, soft, rounded rim (rim height about 15 percent of the game mountain; exaggerate the depth a little so it reads as a bowl); on its flat floor a bright ring, like a pale doughnut, whose outer edge is about two thirds of the crater's width and whose band is about one sixth of the crater's width - this ring is the whole point of the wonder. Colours: everything else very dark charcoal grey (68,66,64) with a faint brown tint, softly cratered; the ring off-white with a faint cream tone (215,210,198), slightly fuzzy at its edges as if frosted. Ground around: the same dark charcoal surface with a few small, softened craters. Dim light: the Sun is faint this far out."),
 icon=("Bright ring in dark crater",
  "A dark grey disc of a crater with a glowing pale ring on its floor, on near-black ground. Minimal, like a pale halo in darkness."),
 splash=("Umbriel's bright ring",
  "Umbriel seen from orbit: a dark grey moon, faintly lit by a distant small Sun, with the pale ring of Wunda standing out near the edge of its sunlit side like a bright halo. Behind it the pale blue-green, featureless disc of Uranus and its thin dark rings."),
),
dict(
 name="TRITON_GEYSERS", display="Geysers of Triton", body="TRITON", terrains=["TERRAIN_TRITON"],
 yields=(1, 0, 3), move=1, defense=0, flags={},
 pedia="On one of the coldest surfaces ever measured, about minus 235 degrees Celsius, columns of dark gas and dust rise some 8 km straight up and then stream about 150 km sideways on the thin wind. Voyager 2 found at least four of these plumes on Neptune's moon Triton in August 1989, two of them later named Hili and Mahilani, and dozens of dark streaks on the pinkish nitrogen ice of the southern polar cap may mark older eruptions. The usual explanation is sunlight passing through clear nitrogen ice and warming dark material beneath it until trapped gas bursts out; others suspect heat from inside Triton. No spacecraft has gone back to see whether they still erupt.",
 model=("Dark plumes on pink ice",
  "PLUMES ON A FLAT SURFACE. Plan: flat, slightly undulating ground of pinkish nitrogen ice (225,200,190) with paler, bluish-white patches (230,232,238); on it two or three dark plumes, each a thin column (no wider than 5 percent of the plot) rising straight up to about the height of the game mountain, then bending sharply at the top and trailing sideways as a thin horizontal dark streamer about half a plot long, all in the SAME direction - like a smoke column hitting a ceiling wind. Plume colour dark grey-brown (90,75,70), semi-transparent, softer and thinner towards the far end. On the ground, dark fan-shaped streaks (110,90,85), some long, some short, all pointing roughly the OPPOSITE way to the streamers (Voyager found the plume tails blowing west at plume-top height while the surface fans point mostly north-east: the low winds blow the other way) - do not line them up with the streamers. Exaggerate the plume height and the sharp right-angle bend: that is the recognisable shape. Faint light, black sky."),
 icon=("Dark plume bent by wind",
  "One dark column rising from pink ice and bending sharply sideways at the top into a streamer, dark fan-shaped streaks below it. Black sky."),
 splash=("Geysers on Triton's polar cap",
  "Standing on Triton's southern polar cap: a wide plain of pink and white nitrogen frost streaked with dark fans. Two thin dark plumes rise straight up from the plain in the distance and bend sideways at the same height into long trailing streamers, both streaming the same way - the opposite way to the fans on the ground. In the black sky the blue disc of Neptune hangs large and half lit; the Sun is a very bright star."),
),
dict(
 name="VALHALLA", display="Valhalla Basin", body="CALLISTO", terrains=["TERRAIN_CALLISTO"],
 yields=(0, 1, 3), move=1, defense=0, flags={},
 pedia="Valhalla is the largest multi-ring impact structure known in the Solar System: a bright, smooth centre some 600 km across, surrounded by broken rings of ridges and troughs that reach out about 1,900 km from the middle, nearly 3,800 km across in all. A large body struck Callisto long ago; its crust of ice and rock was probably too weak to hold a deep crater and instead rippled outward and froze. Voyager 1 discovered it in March 1979. Callisto's surface is among the oldest and most heavily cratered we know, so Valhalla's age is only estimated, at between 2 and 4 billion years. It is named after the hall of slain heroes in Norse myth.",
 model=("Bright bullseye of rings",
  "VERY LOW RELIEF, mostly a pattern. Plan: a bright, smooth, round central patch about one third of the plot's width, surrounded by six to eight concentric rings that reach to the plot's edges; the rings are NOT perfect circles - they are broken, wavy, partly missing, made of low ridges and narrow troughs (raise them only 3 to 6 percent of the game mountain, enough to cast thin shadows). Colours: central patch pale grey-white (200,195,185) fading outward; ground between the rings dark brownish grey (85,80,75); everywhere, the dark ground is peppered with small bright white crater dots (230,230,225) - Callisto's signature. Exaggerate the contrast between the bright centre and the dark rings."),
 icon=("Bright bullseye on dark moon",
  "A pale round centre with several thin, broken concentric rings on dark brown-grey ground dotted with tiny white craters. Clean, symmetrical, readable."),
 splash=("Valhalla on Callisto",
  "Callisto from orbit, a dark brown-grey moon covered in bright little craters, with Valhalla near the middle of the lit face: a pale bullseye surrounded by faint rings that spread across a third of the disc. Distant Jupiter, small and banded, in the black sky."),
),
# ---------------------------------------------------------------- Titan (37 plots on Standard)
dict(
 name="SHANGRI_LA", display="Shangri-La Dune Sea", body="TITAN", terrains=["TERRAIN_TITAN"],
 yields=(0, 2, 2), move=2, defense=0, flags={"bNoCoast": 1},
 pedia="Shangri-La is a sea of sand on Saturn's moon Titan, and the sand is probably not rock but grains of organic material that settled out of Titan's thick orange haze. Long, parallel dunes about 100 m high run across this dark equatorial plain for hundreds of kilometres, a few kilometres apart. Cassini's radar, which could see through the haze, discovered Titan's dune fields in 2005, the year the Huygens probe parachuted down near this region. NASA's Dragonfly rotorcraft is planned to land among these dunes in the 2030s. Titan may also have ice volcanoes, with Sotra Patera the strongest candidate, but none has been seen erupting: Titan's cryovolcanism is possible, not proven.",
 model=("Long parallel dunes, dark sand",
  "LOW RELIEF. Plan: eight to ten long, straight, parallel dune ridges running across the whole plot from west to east (left to right), evenly spaced, each a smooth rounded crest; exaggerate their height to about 10 percent of the game mountain so they cast clear shadows. In one corner a small island of pale bright ground (a low rounded knoll of water ice, about one fifth of the plot) splits the dunes, which bend around it and rejoin behind it in a teardrop - this obstacle makes the scale and the wind direction readable. Colours: dune sand very dark brown (55,45,35), troughs between dunes slightly lighter and smoother (95,80,60), the ice knoll pale tan (170,150,110). The whole scene is lit through orange haze: soft light, no hard shadows, a warm orange-brown cast overall."),
 icon=("Parallel dark dunes, orange haze",
  "Five parallel dark dune ridges seen from slightly above under an orange sky. Warm, soft, simple."),
 splash=("Dunes of Shangri-La",
  "Standing among the dunes of Titan: long dark ridges of organic sand run to the horizon in straight parallel lines under a thick, glowing orange haze; the light is dim and diffuse, like a smoggy dusk, with no visible Sun. A pale knoll of ice rises in the middle distance with dunes flowing around it. Fine details: rounded crests, soft ripples, no rocks."),
),
# ---------------------------------------------------------------- the Moon (69 plots on Standard)
dict(
 name="TYCHO", display="Tycho Crater", body="MOON", terrains=["TERRAIN_LUNAR_HIGHLAND"],
 yields=(0, 1, 3), move=1, defense=0, flags={},
 pedia="Tycho is young for a lunar crater: about 108 million years old, it formed while dinosaurs walked the Earth, and the bright rays of rock it threw out run for up to about 1,500 km across the Moon. At full Moon they can be seen from Earth with the naked eye. The crater is about 85 km wide and nearly 5 km deep, with terraced walls and a central peak about 2 km high. Giovanni Riccioli named it after Tycho Brahe in 1651. Surveyor 7 landed on its ejecta, about 30 km north of the rim, in January 1968. Its age comes from Apollo 17 samples of a landslide probably set off by Tycho's debris.",
 model=("Rayed crater with central peak",
  "CRATER RELIEF. Plan: a round crater filling about 70 percent of the plot; sharp raised rim (about 30 percent of the game mountain's height), steep inner walls stepped into two or three terraces, a fairly flat floor, and in the centre a cluster of two or three peaks about half as high as the rim. Exaggerate depth: make the crater about one sixth as deep as it is wide (in reality about one eighteenth). Colours: rim and walls bright fresh grey-white (205,205,200); floor medium grey (120,120,118) with smooth dark patches of frozen impact melt (75,73,70); a narrow dark collar of ejecta just outside the rim (95,93,90); then bright straight rays (225,225,220) radiating from the rim to the edges of the plot as a flat painted pattern - the rays are what make Tycho Tycho, keep them crisp and thin, ten to fifteen of them. Ground around: light grey highland (165,163,158) with small craters. No atmosphere: hard black shadows."),
 icon=("Crater with radiating rays",
  "A round crater with a central peak, bright rays shooting out from it in all directions across grey ground. Strong, star-like, simple."),
 splash=("Tycho at lunar morning",
  "From a low lunar orbit at local morning: Tycho's terraced walls cast long black shadows across its floor while the sunlit central peak catches the light; bright rays streak away across the grey highlands toward the horizon. Earth hangs as a blue and white half-disc in the black sky."),
),
dict(
 name="SHACKLETON", display="Shackleton Crater", body="MOON", terrains=["TERRAIN_LUNAR_HIGHLAND", "TERRAIN_LUNAR_REGOLITH"],
 yields=(1, 1, 2), move=1, defense=0, flags={},
 pedia="Shackleton Crater lies almost exactly on the Moon's south pole, and the Sun never rises high enough to light its floor: the inside has probably lain in darkness for billions of years, far colder than any Antarctic winter, while parts of its rim are sunlit for most of the year. The crater, about 21 km across and several kilometres deep, is named after the explorer Ernest Shackleton. In 2012 NASA's Lunar Reconnaissance Orbiter mapped it by laser and found its floor brighter than expected: perhaps a thin frost of ice, perhaps only undisturbed soil. How much ice it holds is still argued over. Candidate landing regions for the Artemis astronauts lie on the ridges around it.",
 model=("Pitch-dark bowl, sunlit rim",
  "DEEP SIMPLE BOWL. Plan: a perfectly round, bowl-shaped crater (no central peak, no terraces) filling about 75 percent of the plot, with smooth, steep walls; exaggerate the depth to about one third of its width so it reads as a deep pit. The key effect is painted, not lit: the WHOLE interior is near-black (20,22,28) regardless of the game's light direction, with a very faint bluish sheen on the floor (55,62,75) hinting at frost; one arc of the rim (about a third of its circumference) is bright sunlit grey (195,193,187) as if lit by a sun skimming the horizon, the rest of the rim mid-grey (120,118,115). Ground around: rough grey regolith (140,138,134) with small craters, their insides also dark on the same side. Hard, low-angle shadows."),
 icon=("Black bowl, bright rim arc",
  "A black circular pit with a thin bright crescent of sunlit rim along one side, on grey ground. Stark and simple."),
 splash=("The Moon's south pole",
  "Standing on the sunlit rim of Shackleton: the Sun lies on the horizon, throwing kilometres-long shadows across a grey, cratered landscape; at our feet the crater drops away into absolute blackness that no light has reached for ages. Earth sits low on the horizon, half lit. A few distant peaks glow gold in the grazing light."),
),
# ---------------------------------------------------------------- inner planets
dict(
 name="CALORIS", display="Caloris Basin", body="MERCURY", terrains=["TERRAIN_MERCURY"],
 yields=(0, 2, 2), move=1, defense=0, flags={},
 pedia="Caloris Basin is one of the largest impact scars in the Solar System: a ring of mountains about 1,550 km across, blasted into Mercury some 3.8 to 3.9 billion years ago. Its name comes from the Latin for heat, because at every second perihelion the Sun stands almost straight overhead there. Mariner 10 saw only half of it in 1974; MESSENGER showed the whole basin in January 2008. Lava later flooded its floor, and at its centre a spray of troughs called Pantheon Fossae radiates around a small crater. On the opposite side of Mercury lies a jumbled, hilly terrain, probably shaken up by the shock of the same impact.",
 model=("Ringed basin with spider troughs",
  "LOW RELIEF, wide. Plan: a ring of knobby, irregular hills (the basin rim) close to the plot's edge, enclosing a smooth plain that fills most of the plot; rim hills about 25 percent of the game mountain's height, broken into separate blocks, a faint second ring of low ridges just inside. In the very centre a small crater (one tenth of the plain's width) from which thin dark troughs radiate outward like the legs of a spider (twenty or more thin straight lines, half the way to the rim) - the unique sign of Caloris. A few wrinkle ridges snake across the plain. Colours, true and subtle: plain a warm light tan-grey (155,142,124), rim hills darker grey-brown (115,108,100) with a few dark bluish spots of low-reflectance material (75,77,85), troughs dark (70,65,60). Ground around: Mercury's grey-brown cratered crust (125,118,110). Harsh bright sunlight, black shadows."),
 icon=("Ringed plain with spider troughs",
  "A round tan plain inside a ring of dark hills, thin dark lines radiating from a small central crater like a spider. Clean and symmetrical."),
 splash=("Caloris under a fierce Sun",
  "From orbit over Mercury: the vast round plain of Caloris, ringed by broken mountains, spreads to the curved horizon under a huge, blinding Sun; dark troughs radiate from its centre. The light is harsh and white, the shadows black, the sky black."),
),
dict(
 name="MAXWELL_MONTES", display="Maxwell Montes", body="VENUS", terrains=["TERRAIN_VENUS_HIGHLANDS"],
 yields=(0, 1, 3), move=2, defense=25, flags={},
 pedia="Maxwell Montes is the highest ground on Venus, rising about 11 km above the planet's average surface, higher above its world than Everest stands above the sea. No eye has ever seen it: it lies under unbroken clouds and was found in 1967 by radar from the Arecibo radio telescope, then mapped by Pioneer Venus and, in detail, by Magellan from 1990 to 1994. Its upper slopes are unusually bright to radar, probably because some metal compound condenses there like frost; which compound is still debated. On its eastern flank lies the large crater Cleopatra. It is named after the physicist James Clerk Maxwell, one of only three features on Venus not named after a woman or a goddess.",
 model=("Venus' highest mountain massif",
  "MOUNTAIN MASSIF, about 1.2 times the game mountain's height. Plan: an elongated block, about 1.6 times as long as wide, set diagonally across the plot; the western side rises in a steep, abrupt front, the eastern side descends in a long gentle slope; the whole massif is ribbed with many parallel folded ridges and valleys running along its length (like corrugated iron, crisp and regular). On the gentle eastern slope a round crater about one fifth of the massif's width, with an inner ring (a crater within a crater). Colours: Venus's surface seen through its clouds is lit orange: ground dark basalt in burnt-orange tones (150,105,60), ridges lighter (180,135,85), valleys darker (110,75,45); the highest ridges carry a pale, slightly metallic silvery-white sheen (210,200,180) like a thin frost - this marks the radar-bright summit and is what makes the wonder recognisable. Diffuse orange light, soft shadows, no sky visible."),
 icon=("Ridged massif with silvery crest",
  "An orange-brown mountain massif with parallel ridges, its summit glinting silvery-white, under a dim orange sky. Bold and simple."),
 splash=("On the slopes of Maxwell",
  "Standing on the slopes of Maxwell Montes: ridge after ridge of dark rock climbs into a low, glowing yellow-orange cloud ceiling; everything is bathed in dim orange light without shadows, and the high crests carry a faint silvery shine. The air shimmers with heat; there is no sun, no blue."),
),
dict(
 name="VALLES_MARINERIS", display="Valles Marineris", body="MARS", terrains=["TERRAIN_MARTIAN_ROCKY", "TERRAIN_MARTIAN_BARREN", "TERRAIN_MARTIAN_DESERT"],
 yields=(0, 2, 3), move=2, defense=25, flags={},
 pedia="Valles Marineris would reach from New York to Los Angeles: a system of canyons about 4,000 km long, up to 200 km wide and up to 7 km deep, along the Martian equator, a fifth of the way around the planet. It is named after Mariner 9, whose cameras discovered it in 1971 and 1972. Unlike the Grand Canyon it was not cut by a river. It is a crack in the crust, torn open as the Tharsis volcanic bulge rose, then widened by landslides and collapse, and perhaps in places by water. Layered rocks in its walls and floor mounds record billions of years of Martian history; some layers hold minerals that formed in water.",
 model=("Great canyon with layered walls",
  "CANYON cut DOWN into the plot (it must not rise above the surrounding ground). Plan: a main trench running across the whole plot from west to east, about one third of the plot wide, with one or two narrower parallel side chasms; at the western end it frays into a maze of short intersecting troughs. Exaggerate the depth to about 40 percent of the game mountain's height. Walls steep and spurred, with horizontal layered bands; three or four landslide fans spill from the walls onto the floor; in the middle of the floor a flat-topped mesa of light-toned layered rock. Colours: plateau rim rusty orange (180,105,65); wall layers alternating dark brown (110,70,50) and light tan (190,150,110); canyon floor darker with dark grey-brown dune patches (85,60,50); the mesa light cream-tan (200,170,130). Thin morning haze lying in the canyon floor (very faint white) is welcome. Ground around: flat orange-red plateau with a few craters."),
 icon=("Deep canyon in red plateau",
  "A deep, branching canyon with striped walls cutting across a red-orange plateau, seen from above at an angle. Strong shadows, simple."),
 splash=("Dawn over Valles Marineris",
  "From orbit at dawn: an immense canyon system stretches to the curved Martian horizon, its walls lit pink and gold, its depths filled with pale morning mist; landslide fans and layered mesas show on the floor. Thin blue-white band of atmosphere on the horizon, black space above."),
),
dict(
 name="OLYMPUS_MONS", display="Olympus Mons", body="MARS", terrains=["TERRAIN_MARTIAN_ROCKY", "TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_BARREN"],
 yields=(0, 1, 4), move=2, defense=25, flags={},
 pedia="Olympus Mons is the tallest volcano known in the Solar System: its summit stands about 22 km above the Martian datum, two and a half times as high as Everest, and its base is about 600 km wide. Yet its slopes are so gentle that a walker on its flanks would hardly know it was a mountain. Cliffs up to about 8 km high ring its edge, and its summit holds a nest of collapsed calderas about 80 km across and 3 km deep. Astronomers knew it as a bright spot called Nix Olympica, the Snows of Olympus; Mariner 9 revealed it as a volcano in 1971 and 1972, once a planet-wide dust storm cleared.",
 model=("Giant shield volcano with scarp",
  "SHIELD VOLCANO filling nearly the whole plot. Real proportions are far too flat to read (about 40 times wider than high), so exaggerate: a broad dome rising to about 80 percent of the game mountain's height, with the recognisable profile kept - a ring of sheer cliffs about one third of the total height all round its base (the basal scarp), then a smooth, gently convex dome above it, and at the top a cluster of five or six overlapping round collapse pits (calderas) with flat floors and steep walls, together about one sixth of the dome's width, one larger than the rest. Faint radial lava-flow ridges run down the dome. Colours: butterscotch-red dust (185,110,70), darker basalt streaks on the flanks (125,78,55), caldera floors dark (95,65,50), cliff faces rust-brown (140,85,55). Ground around: rusty orange plain (175,100,60) with a ridged, lobed apron of grooved terrain beyond the scarp on one side."),
 icon=("Shield volcano with summit calderas",
  "A broad red-orange dome with a dark cluster of round calderas at its top and a cliff around its base, seen from slightly above. Simple, heroic."),
 splash=("Olympus Mons above the haze",
  "From orbit at a low angle: the vast red shield of Olympus Mons rises above a thin layer of dusty pink haze, its summit calderas in sharp shadow, the ring of cliffs at its base casting a long dark line. The curved horizon of Mars shows a thin blue-white band of atmosphere against black space; morning light."),
),
# ---------------------------------------------------------------- giant planets (after their moons)
dict(
 name="GREAT_RED_SPOT", display="Great Red Spot", body="JUPITER", terrains=["TERRAIN_JUPITER"],
 yields=(0, 1, 3), move=1, defense=0, flags={},
 pedia="The Great Red Spot is a storm wider than the Earth that has raged on Jupiter without a break since at least the 1830s. It is an anticyclone, a high-pressure vortex turning once every few days, with winds at its edge of more than 400 km/h. Whether the spot Giovanni Cassini saw in 1665 was the same storm is doubtful; a 2024 study argues it was not. In the late 1800s it was some 40,000 km long; by 2017 it had shrunk to about 16,000 km, and it is growing rounder. Juno found that it reaches a few hundred kilometres below the cloud tops. Why it is red is still not known for certain.",
 model=("Red storm oval (flat decal)",
  "FLAT TRANSLUCENT DECAL on the cloud deck, not a solid object (at most a very slight dome, 5 percent of the game mountain's height). Plan: an oval about 1.4 times as long (east-west) as wide, filling about 70 percent of the plot's width; inside, a spiral cloud texture turning ANTICLOCKWISE seen from above (north at the top of the plot); a calm, smoother core. Colours: core salmon-red (190,95,70), main body brick orange-red (200,120,80), a thin pale cream collar around the oval (235,215,185); outside it, white-cream cloud bands (230,220,200) streaming past the oval left and right, with a turbulent, swirly, chaotic wake trailing off to the west (left) side. Soft edges everywhere; may be animated as a slow rotation of the texture if the art step can, otherwise static."),
 icon=("Red oval storm on bands",
  "A brick-red oval with a cream rim set in pale tan and white bands of cloud. Instantly recognisable, simple."),
 splash=("The Great Red Spot close up",
  "Looking down on Jupiter's cloud tops from a passing spacecraft: the vast red-orange oval of the Great Red Spot fills the middle of the picture, its spiral arms and cream edge in fine detail; turbulent white and tan bands swirl past it, smaller white ovals nearby. Rich, saturated colours, a sense of colossal scale."),
),
dict(
 name="SATURN_HEXAGON", display="Saturn's Hexagon", body="SATURN", terrains=["TERRAIN_SATURN"],
 yields=(0, 1, 3), move=1, defense=0, flags={},
 pedia="Saturn's Hexagon is a six-sided jet stream around the planet's north pole, each side about 14,000 km long, more than the width of the Earth. Voyager pictures from 1980 and 1981 first showed it. Cassini watched it from 2006 to 2017 and found it unchanged in shape, its winds around 320 km/h, with a hurricane-like vortex spinning at the pole inside it. Between 2012 and 2016, as northern summer approached, the inside of the hexagon turned from blue to gold, probably as sunlight made more haze. Spinning tanks of fluid in laboratories form polygons too, so a meandering jet stream is the likely explanation; why exactly six sides, and why it lasts, are still studied.",
 model=("Hexagonal jet stream (flat decal)",
  "FLAT TRANSLUCENT DECAL on the cloud deck. Plan: a large REGULAR hexagon (exact straight sides, equal angles - the geometry must be perfect, it is the whole point) filling about 85 percent of the plot, drawn as a band of cloud about one twelfth of its width with crisp straight edges and fine streaks along it; inside the hexagon smoother golden-tan cloud (205,180,120) darkening towards the middle; at the centre a small dark spiral vortex (80,70,60) with a few thin bright spiral arms (225,210,170), about one eighth of the hexagon's width. The band itself pale cream (230,215,175) edged with thin darker lines (150,130,95). Outside: pale butterscotch Saturn cloud (225,205,160) with faint bands. No relief; soft overall lighting."),
 icon=("Hexagon with central vortex",
  "A perfect pale hexagon on golden clouds with a small dark spiral at its centre. Geometric, crisp."),
 splash=("The hexagon from above",
  "Looking straight down on Saturn's north pole in summer light: the giant six-sided jet stream frames a golden interior with a dark spiral storm at the centre; beyond it the pale banded clouds curve away, and the rings stretch as thin bright arcs across one corner of the picture."),
),
dict(
 name="GREAT_DARK_SPOT", display="Great Dark Spot", body="NEPTUNE", terrains=["TERRAIN_NEPTUNE"],
 yields=(0, 1, 2), move=1, defense=0, flags={},
 pedia="The Great Dark Spot was a storm about as wide as the Earth on Neptune, and it no longer exists. Voyager 2 photographed it in August 1989: a dark oval about 13,000 by 6,600 km, edged by bright white clouds, probably of methane ice, hanging beside it like clouds over a mountain. Neptune's winds, the fastest measured on any planet, reach about 2,000 km/h. When the Hubble Space Telescope looked in 1994, the spot was gone. Hubble has since watched other dark spots appear and fade, including ones found in 1994 and 2018, each lasting a few years. They are thought to be high-pressure vortices; why they are dark is still studied.",
 model=("Dark blue oval (flat decal)",
  "FLAT TRANSLUCENT DECAL on the cloud deck with a few raised wisps. Plan: a dark oval about twice as long (east-west) as wide, about 60 percent of the plot's width, with a slightly darker core and soft edges. Along its southern edge (bottom of the plot) and trailing beyond its eastern end, bright white streaky companion clouds - thin, elongated, like lenticular clouds - raised slightly above the deck (5 percent of the game mountain's height) so they cast faint shadows on the blue: these white clouds are what made the spot famous in Voyager's pictures. Colours: oval deep blue (30,45,110), core darker (20,30,80); surrounding cloud deck azure (60,100,190) with faint lighter bands (90,130,210); companion clouds white (245,245,250). Dim, cool light."),
 icon=("Dark oval with white clouds",
  "A dark blue oval on bright azure with a streak of white cloud along its lower edge. Cool, clean, simple."),
 splash=("Neptune in 1989",
  "Neptune's blue disc seen from Voyager 2's approach: the dark oval of the Great Dark Spot near the left limb, with brilliant white streaks of cloud beside it and a smaller white patch further south; the rest of the planet deep azure with faint bands. Black space, the light faint and cold."),
),
# ---------------------------------------------------------------- free space beyond Neptune (last)
dict(
 name="ARROKOTH", display="Arrokoth", body="KUIPER_BELT", terrains=["TERRAIN_TRANSNEPTUNIAN_SPACE", "TERRAIN_KUIPER_BELT_OBJECT"],
 yields=(0, 1, 3), move=1, defense=0, flags={},
 pedia="Arrokoth is the most distant world any spacecraft has visited: two lumps of red ice, about 36 km long together, that drifted into each other so gently they stuck rather than shattered. New Horizons flew past it on 1 January 2019, about 6.6 billion km from the Sun, after the Hubble Space Telescope found it in 2014. It has barely changed since the planets were forming some 4.5 billion years ago, a fossil of how planets were built. Its deep red colour probably comes from organic compounds made by radiation. The name is a word of the Powhatan people of the Chesapeake region, given with the consent of Powhatan elders; it is usually translated as sky.",
 model=("Red contact binary in space",
  "A SMALL BODY FLOATING above the plot (space terrain, no ground): two lobes joined at a narrow neck, total length about 60 percent of the plot, hovering at about half the game mountain's height and tilted about 30 degrees. Larger lobe (Wenu): a rounded, flattened but fairly thick lens or pancake (about 21 x 20 x 12 in proportion), its surface covered in many low rounded mounds of similar size; smaller lobe (Weeyo): roughly a sphere (about 15 across), with one large round crater on its far end; the large lobe has about twice the volume of the small one. (Shape from Porter et al. 2026, which revised the thinner 2020 model.) The two lobes touch edge to edge; around the neck a thin brighter collar. Colours: matte deep red-brown (150,75,55) with slight variations (130,65,50 to 170,90,65), the neck collar paler (200,150,120). Lit by a faint distant Sun from one side: strong contrast, deep black shadows. No glow, no tail."),
 icon=("Red two-lobed snowman",
  "A matte red two-lobed body like a snowman, one lobe a thick pancake, the other a ball, lit from one side against black space with a few stars. Simple."),
 splash=("New Horizons meets Arrokoth",
  "Arrokoth seen from close by in faint, low sunlight: a broad, flattened red lobe and a rounder smaller one joined at a bright neck, softly mottled with mounds and one crater, against a black sky full of stars; the Sun is only a very bright star behind the viewer. Quiet, primeval, very cold."),
),
dict(
 name="HALLEY", display="Halley's Comet", body="BEYOND_NEPTUNE", terrains=["TERRAIN_OUTER_SOLAR_SYSTEM", "TERRAIN_TRANSNEPTUNIAN_SPACE"],
 yields=(1, 0, 3), move=1, defense=0, flags={},
 pedia="Halley's Comet was the first comet shown to come back. Edmond Halley argued in 1705 that the comets of 1531, 1607 and 1682 were one object and predicted its return; it reappeared on Christmas night 1758, after his death. It has been recorded at every return since at least 240 BC and flies across the Bayeux Tapestry. The Soviet Vega probes and then Europe's Giotto saw its nucleus in March 1986: a dark, peanut-shaped lump about 15 km long, blacker than coal, with jets of gas and dust bursting from its sunlit side. It swings out beyond Neptune's orbit, about 35 times the Earth's distance from the Sun, where it turned back in December 2023. It returns in 2061.",
 model=("Dark peanut nucleus, faint coma",
  "A SMALL BODY FLOATING above the plot (space terrain, no ground): an elongated, peanut-shaped nucleus about 50 percent of the plot long (proportions roughly 15 x 8 x 8), hovering at about half the game mountain's height; lumpy, with a few hills and pits. Colour matte black-brown (30,28,26), darker than anything around it, with a few slightly paler patches (60,55,50). From one side two or three thin, faint, bright jets (white, 230,235,240, semi-transparent) and a faint, translucent bluish-white glow around the nucleus (the coma; very transparent, it must not hide the plot), plus a short, faint, pale tail pointing away from the map centre. Note: this far out the real comet is frozen and inactive; the faint coma and jets are artistic licence so it reads as a comet - keep them subtle."),
 icon=("Dark nucleus with jets",
  "A black peanut-shaped comet nucleus with two thin white jets and a faint glow, on black space. Simple, recognisable."),
 splash=("Halley's nucleus, 1986",
  "The nucleus of Halley's Comet seen close up as Giotto saw it in 1986: a dark, potato-shaped body, its sunlit side bursting with bright jets of dust and gas that fan into a glowing haze; the Sun's glare beyond, stars faint in the background. Dramatic contrast of black ice and brilliant jets."),
),
]

# --- the one body -> terrain map the checker uses (what C2C_Sol.py really puts on each body; ENGINE_FACTS A5)
BODY_TERRAINS = {
    "MOON": ["TERRAIN_LUNAR_REGOLITH", "TERRAIN_LUNAR_MARE", "TERRAIN_LUNAR_HIGHLAND", "TERRAIN_LUNAR_RILLE", "TERRAIN_LUNAR_DOME"],
    "MERCURY": ["TERRAIN_MERCURY"],
    "VENUS": ["TERRAIN_VENUS", "TERRAIN_VENUS_LOWLANDS", "TERRAIN_VENUS_HIGHLANDS"],
    "MARS": ["TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_BARREN", "TERRAIN_MARTIAN_ROCKY", "TERRAIN_MARTIAN_PERMAFROST",
             "TERRAIN_MARTIAN_DESERT", "TERRAIN_MARTIAN_DUNES", "TERRAIN_MARTIAN_ICE"],
    "JUPITER": ["TERRAIN_JUPITER"], "IO": ["TERRAIN_IO"], "EUROPA": ["TERRAIN_EUROPA"], "CALLISTO": ["TERRAIN_CALLISTO"],
    "SATURN": ["TERRAIN_SATURN"], "TITAN": ["TERRAIN_TITAN"], "ENCELADUS": ["TERRAIN_ENCELADUS"],
    "UMBRIEL": ["TERRAIN_UMBRIEL"], "NEPTUNE": ["TERRAIN_NEPTUNE"], "TRITON": ["TERRAIN_TRITON"],
    "KUIPER_BELT": ["TERRAIN_TRANSNEPTUNIAN_SPACE", "TERRAIN_KUIPER_BELT_OBJECT"],
    "BEYOND_NEPTUNE": ["TERRAIN_OUTER_SOLAR_SYSTEM", "TERRAIN_TRANSNEPTUNIAN_SPACE"],
}


def feature_xml():
    out = []
    out.append('<?xml version="1.0" encoding="UTF-8"?>')
    out.append('<!-- Horizons round 6 "Atlas", batch AS: Wonders of the Solar System. Written by _work/gen_as.py - edit the table there, not this file. -->')
    out.append('<!-- File order = placement order (NaturalWonders.py places features by index): smallest bodies first, free space last. -->')
    out.append('<Civ4FeatureInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">')
    out.append('\t<FeatureInfos>')
    for w in WONDERS:
        n = w["name"]
        out.append('\t\t<!-- %s (%s) -->' % (w["display"], w["body"].replace("_", " ").title()))
        out.append('\t\t<FeatureInfo>')
        out.append('\t\t\t<Type>FEATURE_PLATY_HZ_NW_%s</Type>' % n)
        out.append('\t\t\t<Description>TXT_KEY_FEATURE_HZ_NW_%s</Description>' % n)
        out.append('\t\t\t<Civilopedia>TXT_KEY_FEATURE_HZ_NW_%s_PEDIA</Civilopedia>' % n)
        out.append('\t\t\t<ArtDefineTag>ART_DEF_FEATURE_HZ_NW_%s</ArtDefineTag>' % n)
        out.append('\t\t\t<YieldChanges>')
        for y in w["yields"]:
            # live tag name (core CIV4FeatureInfos.xml, Great Barrier); SetYields reads the children by position
            out.append('\t\t\t\t<iYieldChange>%d</iYieldChange>' % y)
        out.append('\t\t\t</YieldChanges>')
        out.append('\t\t\t<iMovement>%d</iMovement>' % w["move"])
        out.append('\t\t\t<iSeeThrough>1</iSeeThrough>')
        # -1 takes the wonder out of CvGame::normalizeAddExtras' start sweetening (CvGame.cpp:1912, 2050 test > -1)
        # and out of every random feature pass (CvMapGenerator.cpp:554, CvMapGeneratorUtil.py:1220: rand < -1 never)
        out.append('			<iAppearance>-1</iAppearance>')
        if w["defense"]:
            out.append('\t\t\t<iDefense>%d</iDefense>' % w["defense"])
        if w["flags"].get("bNoCoast"):
            out.append('\t\t\t<bNoCoast>1</bNoCoast>')
        out.append('\t\t\t<bNoCity>1</bNoCity>')
        out.append('\t\t\t<bNoImprovement>1</bNoImprovement>')
        out.append('\t\t\t<bNoBonus>1</bNoBonus>')
        out.append('\t\t\t<bNukeImmune>1</bNukeImmune>')
        out.append('\t\t\t<bIgnoreTerrainCulture>1</bIgnoreTerrainCulture>')
        out.append('\t\t\t<TerrainBooleans>')
        for t in w["terrains"]:
            out.append('\t\t\t\t<TerrainBoolean>')
            out.append('\t\t\t\t\t<TerrainType>%s</TerrainType>' % t)
            out.append('\t\t\t\t\t<bTerrain>1</bTerrain>')
            out.append('\t\t\t\t</TerrainBoolean>')
        out.append('\t\t\t</TerrainBooleans>')
        out.append('\t\t\t<WorldSoundscapeAudioScript>%s</WorldSoundscapeAudioScript>' % SOUND)
        out.append('\t\t</FeatureInfo>')
    out.append('\t</FeatureInfos>')
    out.append('</Civ4FeatureInfos>')
    return "\n".join(out) + "\n"


def text_xml():
    out = []
    out.append("<?xml version='1.0' encoding='UTF-8'?>")
    out.append('<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">')
    for w in WONDERS:
        k = "TXT_KEY_FEATURE_HZ_NW_" + w["name"]
        for tag, s in ((k, w["display"]), (k + "_PEDIA", w["pedia"])):
            out.append('\t<TEXT>')
            out.append('\t\t<Tag>%s</Tag>' % tag)
            out.append('\t\t<English>%s</English>' % s)
            out.append('\t</TEXT>')
    out.append('</Civ4GameText>')
    return "\n".join(out) + "\n"


def art_tsv():
    rows = ["id\tkind\tsubject\tbrief"]
    for w in WONDERS:
        aid = "hz_nw_" + w["name"].lower()
        for kind in ("model", "icon", "splash"):
            subj, brief = w[kind]
            rows.append("\t".join((aid, kind, subj, brief)))
    return "\n".join(rows) + "\n"


def write(rel, s):
    p = os.path.join(BATCH, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    s.encode("ascii")  # ASCII only, fail loudly
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("wrote", p)


if __name__ == "__main__":
    write(os.path.join("Modules", "Horizons", "Horizons_AS_CIV4FeatureInfos.xml"), feature_xml())
    write(os.path.join("XML", "GameText", "Modules", "Horizons", "Horizons_AS_CIV4GameText.xml"), text_xml())
    write("art_AS.tsv", art_tsv())
