# -*- coding: ascii -*-
"""Generator for Horizons batch AN (round 6 "Atlas"): Wonders of nature, Earth - 28 natural wonders as map features.

    python gen_an.py

ONE table (SPEC) -> Modules\\Horizons\\Horizons_AN_CIV4FeatureInfos.xml, the game text, art_AN.tsv and _work\\table_AN.md.
Edit here and re-run; do not hand-edit the generated files.

Rules (ROUND6_GUIDE "Natural wonders", ENGINE_FACTS_R6 A2-A6):
* Type FEATURE_PLATY_HZ_NW_<NAME>; art define ART_DEF_FEATURE_HZ_NW_<NAME> (generated later by the art step).
* common tags on every wonder: iSeeThrough 1, bNoCity, bNoImprovement, bNoBonus, bNukeImmune, bIgnoreTerrainCulture 1.
* land wonders: bRequiresFlatlands 1 (water wonders list only water terrains, coast first).
* yields F/P/C total 2..5, mostly commerce; the bCountsAsPeak wonders get 5 (they are yield-less and closed until
  Mountaineering), the others 3-4.
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
AN = os.path.dirname(HERE)

OUT_XML = os.path.join(AN, 'Modules', 'Horizons', 'Horizons_AN_CIV4FeatureInfos.xml')
OUT_TXT = os.path.join(AN, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AN_CIV4GameText.xml')
OUT_ART = os.path.join(AN, 'art_AN.tsv')
OUT_TAB = os.path.join(HERE, 'table_AN.md')

# Soundscapes: all live values (CIV4TerrainInfos / CIV4FeatureInfos use them; AudioSoundscapeScripts.xml defines them).
S_OASIS, S_DESERT, S_PLAINS, S_GRASS, S_FOREST, S_JUNGLE = ('ASSS_OASIS_SELECT_AMB', 'ASSS_DESERT_SELECT_AMB',
    'ASSS_PLAINS_SELECT_AMB', 'ASSS_GRASSLAND_SELECT_AMB', 'ASSS_FOREST_SELECT_AMB', 'ASSS_JUNGLE_SELECT_AMB')
S_TUNDRA, S_PEAK, S_COAST, S_OCEAN = ('ASSS_TUNDRA_SELECT_AMB', 'ASSS_PEAK_SELECT_AMB', 'ASSS_COAST_SELECT_AMB',
    'ASSS_OCEAN_SELECT_AMB')

# One row per wonder.
#   name, display, region, terrains (TERRAIN_ omitted, order kept), water?, yields (F, P, C), movement,
#   extra flags (dict of tag -> value, written in the fixed tag order below), soundscape,
#   pedia text, art: (subject, model brief, icon brief, splash brief)
SPEC = []


def W(name, display, region, terrains, water, yields, move, flags, sound, pedia, subject, model, icon, splash):
    SPEC.append(dict(name=name, display=display, region=region, terrains=terrains.split(), water=water,
                     yields=yields, move=move, flags=flags, sound=sound, pedia=' '.join(pedia.split()),
                     subject=subject, model=' '.join(model.split()), icon=' '.join(icon.split()),
                     splash=' '.join(splash.split())))


PEAK = {'bCountsAsPeak': 1, '_hills': 1}   # review A AN-1: peaks may stand on hills too
DEF = {'iDefense': 25}

# ---------------------------------------------------------------------------------------------------------------
W('GRAND_CANYON', 'Grand Canyon', 'N America (Arizona)', 'ROCKY BADLAND DESERT SCRUB', False, (0, 1, 3), 2, DEF, S_DESERT,
  """Here a single river has laid nearly two billion years of the Earth's history open to the sky. The Colorado has
  cut a gorge about 446 kilometres long, up to 29 kilometres wide and more than 1,800 metres deep. From the rim one
  sees layer below layer of red, buff and grey rock stepping down to a thin green thread of water. Most of the cutting
  happened in the last five or six million years. The Havasupai still live in its depths. The Hopi, who call it
  Ongtupqa, say their people emerged into this world at the Sipapuni within it, and that the spirits of the dead dwell
  here. Hopi guides led the first European expedition here in 1540.""",
  'Striped canyon cut into a plateau',
  """A flat-topped plateau block filling the whole plot (footprint square, about 1.0 x 1.0 plot, top surface
  roughly one third of a mountain's height) with a deep, winding gorge cut through it diagonally from corner to corner;
  the gorge is about one third of the plot wide at the rim and narrows to a thin V at the bottom, where a ribbon of
  muddy green river (RGB 90,110,80) runs. The gorge walls are not smooth: they step down in alternating sheer cliffs and
  sloping ledges, with free-standing flat-topped buttes and temples left standing inside the gorge. Colour bands from
  the top down: thin cream-white caprock (225,215,190), buff-tan (200,160,110), a thick sheer band of brick red
  (165,70,45), pale grey-green ledges (150,140,115), red again, and at the very bottom dark grey-black schist (60,55,55)
  around the river. The plateau top is dotted with dark green juniper and pine specks (60,80,50). Exaggerate the depth
  of the gorge and the contrast of the bands so the stripes read from above; keep the rim edges crisp.""",
  """A gorge seen from the rim: stepped red and buff walls descending to a thin river, under a blue sky; strong bands
  of red, cream and dark grey; no text.""",
  """Classic view from the South Rim at late afternoon: a vast maze of red, orange and buff stepped cliffs and isolated
  temple-buttes receding into blue haze, a glimpse of the green Colorado River far below, a gnarled juniper on the rim
  in the foreground, long shadows emphasising every terrace; painterly, deep perspective, no people, no text.""")

W('MONUMENT_VALLEY', 'Monument Valley', 'N America (Utah / Arizona)', 'DESERT SCRUB BADLAND ROCKY DUNES', False, (0, 1, 2), 1, DEF,
  S_DESERT,
  """Red sandstone towers stand alone on a flat red plain, some rising about 300 metres above the valley floor. Two
  of them, the Mittens, look like a pair of giant gloves with thumbs raised. Each butte is what remains of a plateau that
  wind and water have worn away over millions of years; a hard layer of sandstone shelters the softer rock below, so the
  sides stay steep while the plain spreads out around them. The valley lies on the border of Utah and Arizona inside the
  Navajo Nation, whose people call it Tse Bii' Ndzisgaii, the valley of the rocks, and still herd sheep among the
  monuments. The Navajo Nation made it a tribal park in 1958.""",
  'Red buttes on a desert plain',
  """Three free-standing buttes on a flat orange-red sand plain (180,95,55) dotted with grey-green sage bushes
  (130,140,110). Two of them are the Mittens: each a tall block with vertical sides, about twice as tall as wide, with a
  thin separate spire (the thumb) standing close to one side, one third the block's width, nearly as tall; place them
  side by side, thumbs both pointing the same way. The third, Merrick Butte, is a wider flat-topped mesa with a steep
  upper cliff. Each butte stands on a broad sloping skirt of debris (talus) that takes up the lower third of its height
  and is a paler orange (200,130,80); above it the sheer cliff is deep rust red (160,65,35), topped by a thin darker
  cap (110,60,40). Total height of the tallest butte about two thirds of a game mountain; footprint about 0.8 plot.
  Exaggerate the verticality of the cliffs and the gap between block and thumb so the mitten shape reads from above.""",
  """Two red mitten-shaped buttes with their thumbs, silhouetted against an orange evening sky over a flat plain; no
  text.""",
  """The classic view across the valley floor at sunset: the East and West Mittens and Merrick Butte glowing deep red
  against a pale blue sky, long shadows across the orange sand, sagebrush and a dirt track in the foreground, a small
  hogan (domed log-and-earth Navajo dwelling) far off; painterly, wide and empty; no text.""")

W('BEAR_LODGE', 'Bear Lodge (Devils Tower)', 'N America (Wyoming)', 'PLAINS GRASSLAND', False, (0, 1, 2), 1, DEF,
  S_PLAINS,
  """A grey stump of rock rises about 265 metres from its base above the pine forest and prairie of north-east
  Wyoming, its sides fluted with hundreds of tall columns. It formed some 40 to 50 million years ago when molten rock
  forced its way into softer sediments and cooled, cracking into columns; the soft rock has since washed away. More than
  twenty peoples hold it sacred. The Lakota call it Mato Tipila, Bear Lodge. In one Kiowa telling, seven sisters chased
  by a giant bear climb a rock that rises to save them; the bear's claws score its sides, and the girls become the stars
  of the Pleiades. In 1906 it became the first national monument of the United States.""",
  'Columnar rock tower above pines',
  """One massive flat-topped stump of rock rising from a low wooded hill: the tower is round in plan, about 0.45 plot
  wide at the base, slightly narrower at the top, and as tall as a game mountain (height about twice its base width);
  the top is flat and gently domed with a little grass. Its sides are made of many tall, parallel, vertical columns
  (draw them as deep grooves, 25-30 visible around the circumference, like a bundle of pencils), grey-buff in colour
  (165,155,135) with rust-orange and lichen-green streaks (150,110,70 / 120,130,90). Around its foot lies a ring of
  broken grey column blocks (a boulder apron), then a skirt of dark green ponderosa pines (40,70,45) on a reddish-brown
  slope (150,90,60), then pale gold prairie grass (200,180,110) to the plot edges. Exaggerate the column grooves so they
  read as vertical stripes; this is the feature that makes it recognisable.""",
  """A grey fluted tower with flat top rising above dark pines, the seven stars of the Pleiades above it on a deep blue
  sky; no text.""",
  """The tower seen from the prairie in warm evening light: grey-gold columnar sides glowing, dark ponderosa pines at
  its foot, a red-earth slope and the meandering Belle Fourche River with cottonwoods in the foreground, the first stars
  of the Pleiades appearing in the darkening sky above; painterly; no people, no text.""")

W('GIANT_SEQUOIAS', 'Giant Sequoias', 'N America (California)', 'GRASSLAND TAIGA LUSH', False, (1, 1, 2), 2,
  {'iHealthPercent': 100}, S_FOREST,
  """These are the largest trees on Earth by volume. The greatest, named General Sherman, stands about 84 metres
  tall, and its trunk holds some 1,500 cubic metres of wood. In a grove the traveller walks between cinnamon-red columns
  as broad as houses, under crowns of blue-green scale leaves far overhead. Some trees are more than 3,000 years old.
  Bark up to about 90 centimetres thick shields them from fire, and the heat of a low blaze opens their cones and clears
  the ground for seedlings. They grow wild only in seventy to eighty groves on the western slopes of the Sierra Nevada in
  California, the homeland of the Western Mono and Yokuts peoples.""",
  'Grove of enormous red trunks',
  """A grove of five to seven giant trees on a gently sloping forest floor, standing well above an ordinary game forest
  (the tallest about as high as a game mountain; three times the height of the game's forest trees). Trunks are thick,
  straight, slightly tapering columns, the widest about one sixth of the plot across at the base with a flared, buttressed
  foot, fibrous deeply-furrowed bark in cinnamon red-brown (160,75,45) with a black fire scar on one trunk; NO branches on
  the lower two thirds. Crowns are narrow, rounded and irregular, clumpy blue-green foliage (70,100,75) high at the top.
  Between them a few much smaller ordinary firs (dark green, 35,60,40) to show scale, ferns and a carpet of brown needles
  (120,90,60) with patches of snow optional. Exaggerate trunk thickness and the red colour so the grove reads as 'huge red
  columns' from above; keep crowns small so the trunks stay visible.""",
  """Three huge cinnamon-red trunks rising out of frame, a tiny human-sized fir at their feet for scale, green light;
  no text.""",
  """Looking up in a sequoia grove at morning: massive red-brown trunks soaring into shafts of sunlight and mist, crowns
  lost far above, ferns and dogwood flowers on the forest floor, a fallen giant log in the foreground with its root plate
  standing on end; painterly, reverent; no people, no text.""")

W('GREAT_GEYSIR', 'Great Geysir', 'Iceland', 'TUNDRA TAIGA PERMAFROST ROCKY', False, (0, 2, 2), 1, {}, S_TUNDRA,
  """Every geyser on Earth is named after this one. Geysir, from an old Icelandic word for gushing, lies in the valley
  of Haukadalur in southern Iceland, where water heated by the hot rock beneath a young volcanic island boils up through
  cracks in the ground. Its round pool of clear blue water sits on a pale mound of silica laid down by its own water. In
  its strongest periods it has thrown water 60 metres or more into the air; today it is mostly quiet, while its neighbour
  Strokkur shoots up a column of water and steam every few minutes. Written records mention new hot springs in
  Haukadalur after earthquakes in 1294.""",
  'Erupting geyser on silica mound',
  """A low, broad, gently domed mound of grey-white silica sinter (215,210,195) filling the centre of the plot (about 0.5
  plot across, very flat - one tenth of a mountain's height), with a round, perfectly clear turquoise-blue pool at its top
  (60,170,190; deeper blue 30,90,150 in the centre). From the pool rises a tall white column of water and steam (230,235,
  240), as tall as a game mountain, slightly widening and drifting at the top (animate or semi-transparent if possible).
  Around the mound: rust-orange and ochre mineral crusts (190,120,60), small steaming vents and a second, smaller steaming
  pool, then brown-green moss and low grass (110,115,75) on dark volcanic soil (70,60,55), a low bare hill behind.
  Exaggerate the height of the water column and the blue of the pool; the column is what makes it readable.""",
  """A white column of boiling water shooting up from a turquoise pool on a pale mound, against a grey-blue northern
  sky; no text.""",
  """The great geyser at the moment of eruption: a towering white column of water and steam bursting from a blue
  pool on a pale sinter mound, other steaming pools and orange crusts around, dark hills and a low grey Icelandic sky
  behind, sun breaking through; painterly; no people, no text.""")

W('TORRES_DEL_PAINE', 'Torres del Paine', 'S America (Chile)', 'TUNDRA TAIGA PLAINS', False, (0, 2, 3), 2, PEAK, S_PEAK,
  """Three pale granite towers stand side by side above a small glacial lake in Chilean Patagonia, their sheer walls
  rising far above the ice and scree around them. The granite is young for a mountain: molten rock pushed up into darker
  sedimentary layers about 12.5 million years ago, cooled underground, and was laid bare by glaciers that ground away the
  softer rock around it. On the neighbouring Horns of Paine the dark layers still cap the pale granite. The land was home
  to the Aonikenk, or Tehuelche, in whose language paine is said to mean blue. Guanacos graze the steppe below and condors
  ride the wind. Chile made it a national park in 1959.""",
  'Three granite towers, glacier lake',
  """Three slender, near-vertical granite towers standing in a row on a shared rocky ridge, filling the plot; each
  tower is a narrow blade-like spire, about four times as tall as it is wide, the middle one the tallest (the whole group
  slightly taller than a game mountain), with small gaps (notches) between them. The towers are pale grey-pink granite
  (200,190,180) with darker vertical cracks; a little snow on ledges and summits (245,245,250). Below them a steep grey
  scree slope (130,125,120) with a small hanging glacier (white-blue 210,225,235), and at the foot a small round
  milky turquoise lake (90,170,170). The plot edges are tawny Patagonian steppe grass (175,150,95) with a few dark
  green southern-beech shrubs (55,80,50). Exaggerate the height and separation of the three towers - three distinct
  fingers must read from above at an angle.""",
  """Three pale granite fingers above a turquoise lake, pink dawn light on their tips; no text.""",
  """Sunrise at the lookout below the towers: the three granite spires lit red-orange by the first sun, a milky
  turquoise glacial lake and grey moraine below, scraps of cloud and a wide pale sky, an Andean condor gliding; painterly;
  no people, no text.""")

W('SALAR_DE_UYUNI', 'Salar de Uyuni', 'S America (Bolivia)', 'SALT_FLATS DESERT BARREN', False, (0, 1, 2), 1,
  {'bNoRiver': 1}, S_DESERT,
  """The largest salt flat on Earth: more than 10,000 square kilometres of white crust, about 3,650 metres up on the
  Altiplano of Bolivia, so level that its height varies by about a metre from one side to the other. Dry, it cracks into
  a net of low salt ridges in five- and six-sided shapes; after rain a thin film of water turns it into a mirror of the
  sky. Rocky islands rise from it, the best known covered in giant columnar cacti. The salt is what remains of great
  prehistoric lakes that dried out. The Aymara tell that it formed from the tears and milk of Tunupa, the mountain who
  stands on its northern shore.""",
  'White salt polygons, cactus island',
  """A dead-flat brilliant white salt surface (245,245,240) covering almost the whole plot, patterned with a net of
  slightly raised, darker grey-white ridges (200,200,195) forming hexagons and pentagons each about one tenth of the plot
  across; one quarter of the surface is a mirror-thin sheet of water reflecting the sky (pale blue 170,200,230). Off
  centre rises a small rocky island (about 0.3 plot across, one fifth of a mountain high) of dark brown-grey coral-like
  rock (100,85,75), covered with a dozen tall green columnar cacti (70,110,70), each a straight, sometimes branched
  pillar. Exaggerate the polygon ridges and the whiteness so the plot reads clearly differently from desert sand; keep
  the island small.""",
  """A white hexagon-cracked plain with a blue reflecting sky and a small cactus island; no text.""",
  """The salt flat in the wet season at dusk: an endless mirror reflecting a pink and violet sky and white clouds, the
  horizon lost, a distant volcano reflected upside down, on the left the dry part with crisp white salt hexagons and a
  rocky island bristling with giant cacti; painterly, dreamlike; no people, no text.""")

W('IGUAZU_FALLS', 'Iguazu Falls', 'S America (Argentina / Brazil)', 'LUSH GRASSLAND MUDDY', False, (1, 0, 3), 2,
  {}, S_JUNGLE,
  """The Iguazu River breaks over the edge of a lava plateau in a curved line nearly three kilometres long, on the
  border of Argentina and Brazil, split into some 150 to 300 separate falls as the water rises and falls. At its heart is the Devil's Throat, a narrow horseshoe where much
  of the river plunges about 80 metres into a cloud of spray that hangs rainbows over the forest. Swifts nest behind the
  curtains of water, and toucans and coatis live in the rainforest that walls the gorge. The cliff is made of layers of
  ancient basalt. The Guarani named the river y guasu, big water. The Spanish explorer Alvar Nunez Cabeza de Vaca reached
  the falls in 1541.""",
  'Horseshoe falls in rainforest',
  """A wide U-shaped (horseshoe) cliff edge curving across the plot, the open end of the U facing the viewer: on the
  high side a broad, calm brown river (150,110,70) flows in from one plot edge, dotted with small green forested islets,
  and pours over the whole curved lip in many separate white curtains (240,240,235) of different widths, divided by
  dark green, forested rock buttresses; the drop is about one third of a mountain's height and splits in two tiers on one
  side. At the closed end of the U (the Devil's Throat) the falls are continuous and the base is hidden in a dome of white
  spray mist (semi-transparent, 230,235,240) with a faint rainbow. The lower river runs out of the U in a narrow dark
  gorge. Cliffs: dark grey-brown basalt (75,65,60); everything else dense rainforest canopy (40,95,45 to 70,130,60).
  Exaggerate the U-shape and the white of the falls; the spray dome is optional but helps.""",
  """A horseshoe of white waterfalls plunging into mist with a rainbow, framed by green jungle; no text.""",
  """Looking down into the Devil's Throat: a semicircle of thundering brown-white water falling into boiling mist, a
  bright rainbow across the spray, swifts darting, lush green forest on the cliffs, a toucan perched on a branch in the
  foreground; painterly, full of motion; no people, no text.""")

W('PERITO_MORENO', 'Perito Moreno Glacier', 'S America (Argentina)', 'TUNDRA PERMAFROST ICE TAIGA', False, (0, 1, 3), 2,
  {}, S_TUNDRA,
  """A wall of blue and white ice about five kilometres wide and some 70 metres high ends in the grey-green water of
  Lago Argentino in Argentine Patagonia. Blocks the size of houses split from its face with a crack like gunfire and crash
  into the lake. The glacier flows down from the Southern Patagonian Ice Field, the largest body of ice in the southern
  hemisphere outside Antarctica, and for decades it held steady while glaciers around it shrank. At irregular intervals
  its front pushes across the lake to the far shore and dams one arm of it, until the trapped water breaks through in a
  roaring collapse. It is named after the Argentine explorer Francisco Moreno.""",
  'Blue ice wall into lake',
  """A broad tongue of glacier ice entering the plot from one corner and ending in a straight, sheer ice cliff across
  the middle of the plot; in front of the cliff the remaining third of the plot is milky grey-green lake water
  (120,150,140) with a few floating ice chunks. The glacier surface is rough and jagged, a field of crowded white
  seracs and crevasse ridges (235,240,245) with grey dirt stripes (moraine, 140,135,130) running down its length; the
  cliff face is vertical, about one third of a mountain high, white at the top grading to intense blue in its cracks and
  lower part (90,160,210 and 40,110,180). On both flanks low dark-green southern-beech forest (50,75,45) and grey rock.
  Exaggerate the blue of the cliff and the jaggedness of the surface; the blue wall above water is the signature.""",
  """A jagged wall of blue-white ice above grey-green water with a falling ice block; no text.""",
  """The glacier front seen across Lago Argentino: a jagged white and electric-blue ice wall stretching across the
  picture, a tower of ice collapsing into the lake in a burst of spray, floating icebergs, dark forested slopes and snowy
  peaks under a blustery Patagonian sky; painterly; no people, no text.""")

W('GALAPAGOS', 'Galapagos Islands', 'S America (Ecuador), Pacific', 'COAST_TROPICAL SEA_TROPICAL', True, (2, 0, 2), 2,
  {}, S_COAST,
  """Black lava islands rise from the Pacific on the equator, some 900 kilometres west of Ecuador, and on them live
  animals found nowhere else: giant tortoises, iguanas that dive into the sea to graze on seaweed,
  flightless cormorants, and penguins at the equator. The islands are the tops of volcanoes built over a hot spot in the
  Earth's mantle; the sea floor carries them slowly away while new islands grow in the west, where eruptions still
  happen. No people lived here before ships came. The Bishop of Panama, Tomas de Berlanga, drifted here in 1535 and
  described the islands in a letter to his king; Charles Darwin's visit in 1835 helped lead him to the theory of
  evolution.""",
  'Volcanic islets with giant tortoises',
  """A cluster of three small volcanic islands rising from a water plot (the game draws the water; the model only adds
  land): the largest is a low, broad shield volcano with a small summit crater (about 0.5 plot across, one third of a
  mountain high), the other two are a steep tuff cone with a half-collapsed crater open to the sea, and a flat islet of
  black lava. Rock is black and very dark brown lava (35,30,30) with rust-red cinder slopes (130,60,40); the cone tuff is
  ochre-brown (150,115,75). Sparse grey-green scrub and candelabra cactus (110,130,90) on the lower slopes, a small white
  sand beach (230,225,210) on one side, white surf (230,240,240) around the shores, turquoise shallows (60,180,180).
  Two or three tiny giant tortoises (domed dark shells) on the largest island for character. Exaggerate the blackness of
  the lava against the turquoise water.""",
  """A giant tortoise in front of a black volcanic cone rising from a turquoise sea; no text.""",
  """A black lava shore at morning: marine iguanas basking on the rocks, a giant tortoise in the grey-green scrub,
  a tuff cone and a smoking shield volcano across a turquoise bay, red Sally Lightfoot crabs on the wet lava, a frigate
  bird overhead; painterly, naturalist's eye; no people, no text.""")

W('MATTERHORN', 'Matterhorn', 'Europe (Switzerland / Italy)', 'TUNDRA TAIGA PERMAFROST JAGGED ROCKY', False, (0, 1, 4), 2,
  PEAK, S_PEAK,
  """A single pyramid of rock, 4,478 metres high, stands alone above the Swiss village of Zermatt on the border with
  Italy. Its four steep faces look almost exactly north, south, east and west, and snow clings in bands across its dark
  ridges. The shape is the work of glaciers that gnawed at the mountain from several sides at once until only a sharp horn
  remained. Geologists say its upper rocks once belonged to the African side of the collision that raised the Alps.
  German speakers call it the Matterhorn, the peak above the meadows; Italian speakers call it Il Cervino. It was first
  climbed on 14 July 1865; four of the seven climbers died on the way down.""",
  'Lone pyramidal horn, snow bands',
  """One isolated, steep, four-sided pyramid peak standing on a broad base of glaciers: footprint about 0.8 plot, height
  1.3 times a game mountain, so it towers above ordinary peaks. Four distinct ridges run from the summit to the four
  corners; the four faces are very steep (about 60 degrees). The summit is not perfectly centred: it leans slightly
  back, and seen from one side (the Zermatt, north-east view) the top hooks over like a bent tip. Rock is dark grey-brown
  (80,70,65) with lighter grey bands (130,125,120); snow and ice (240,243,248) lie in horizontal streaks and patches on
  the faces and fill the lower third, where white glaciers with blue-grey crevasses (190,205,220) spread outward to the
  plot edges; one corner shows green alpine meadow (110,140,70). Exaggerate the steepness and the isolation - it must
  look like a single sharp horn, not a range.""",
  """A sharp dark pyramid peak with snow streaks against a deep blue sky; no text.""",
  """The classic view from above Zermatt at sunrise: the lone pyramid glowing pink-orange at its tip while the valley is
  still in blue shadow, a still mountain lake in the foreground reflecting the peak, larches and a wooden hay barn on the
  meadow; painterly; no people, no text.""")

W('MAELSTROM', 'Maelstrom (Moskstraumen)', 'Europe (Norway)', 'COAST_POLAR COAST', True, (2, 0, 2), 2,
  {'iTurnDamage': 10, 'bCoastalOnly': 1}, S_OCEAN,
  """Off the south-western tip of Moskenesoya in the Lofoten Islands of northern Norway, the tide pours between the
  headland and the islet of Mosken, turning the sea into a field of eddies and whirlpools that changes with every
  tide. This is the Moskstraumen,
  one of the strongest tidal currents in the open sea. Its fame grew far beyond its real danger: a Dutch word for a
  grinding stream became the name for every great whirlpool, and the Swedish churchman Olaus Magnus drew it on his map of
  the north in 1539 as a sea that swallows ships. Edgar Allan Poe and Jules Verne later sent their heroes into it.
  Lofoten fishermen know it as rich cod water.""",
  'Tidal whirlpool between rocky islands',
  """A great spiral whirlpool in the water of the plot (the game draws the water; the model adds a surface overlay and
  rocks): a funnel-shaped spiral about 0.6 plot across, its arms of white foam (235,240,240) and streaks of dark
  blue-green water (20,60,70) winding inward to a dark centre that dips visibly below the water surface (make the funnel
  a real shallow cone, one tenth of a mountain deep). Two or three smaller eddies beside it. On one plot edge a low
  jagged black-grey rock islet (60,60,65) with white surf, a tiny red-ochre fishing hut and wooden drying racks for cod;
  on the opposite edge a bigger steep dark rock with a cap of green (70,100,60). Animate the spiral rotation if the format
  allows (slow, about one turn in ten seconds). Exaggerate the foam spiral - it must read as a whirlpool from above.""",
  """A white-foam spiral whirlpool in dark sea with a tiny ship on its rim; no text.""",
  """A wild tidal race under a stormy northern sky: a great whirlpool of foam and dark green water swirling between
  black, steep-sided islands with snow on their peaks, a small Norse-style square-sailed fishing boat struggling on the
  edge, gulls in the wind, a gleam of midnight sun on the horizon; painterly, dramatic but natural; no text.""")

W('CAPPADOCIA', 'Fairy Chimneys of Cappadocia', 'Anatolia (Turkey)', 'ROCKY PLAINS BARREN SCRUB', False, (1, 1, 2), 1, DEF,
  S_PLAINS,
  """Hundreds of pale cones of soft rock stand in the valleys around Goreme in central Turkey, many wearing a cap of
  darker, harder stone like a hat. Volcanoes such as Erciyes and Hasan buried the region under thick layers of ash
  millions of years ago; the ash hardened into soft tuff, and rain and wind carved it away except where a hard boulder
  sheltered the column beneath. People have hollowed the rock for thousands of years: houses, dovecotes, chapels painted
  with Byzantine frescoes, and whole underground cities many levels deep where villagers could hide from raiders. In
  Turkish the cones are called peri bacalari, fairy chimneys.""",
  'Capped cones with cave dwellings',
  """A cluster of eight to twelve free-standing pinnacles in a shallow valley: tall smooth cones and columns of soft
  cream-to-pinkish tuff (230,215,190 / 225,190,170), the tallest about half a game mountain high, each three to four
  times as tall as wide, several with a separate dark grey-brown basalt cap (85,75,70) perched on top like a mushroom
  hat, slightly wider than the column below. Dark small rectangular and round openings (cave windows and doors,
  40,35,35) cut in two or three cones, one with a row of small square pigeon holes. A rounded, ridged tuff cliff with
  wavy pink and white bands closes one side of the plot. Ground: pale dusty tan (200,180,150) with a few green poplars
  and small vineyard rows (90,120,60). Exaggerate the dark caps on the pale cones - the contrast is the signature.""",
  """One pale rock cone wearing a dark mushroom-like cap, a small cave door and window in its side, against a pink dawn
  sky; no text.""",
  """Dawn over the valleys near Goreme: a forest of pale capped fairy chimneys and rounded tuff cliffs glowing pink and
  gold, cave doors and dovecotes in the rock, a rock-cut chapel facade, poplars and vineyards in the valley floor,
  the snowy cone of Mount Erciyes faint on the horizon; painterly; no modern objects, no text.""")

W('TSINGY', 'Tsingy de Bemaraha', 'Africa (Madagascar)', 'SCRUB PLAINS LUSH ROCKY GRASSLAND', False, (0, 1, 2), 2, DEF, S_FOREST,
  """A forest of grey limestone blades, packed so close and so sharp that the Malagasy name tsingy is said to mean the
  place where one cannot walk barefoot. In western Madagascar, rain falling on a raised plateau of ancient sea-floor
  limestone has dissolved it along its cracks, first underground in caves and then from above, leaving rows of
  razor-edged pinnacles separated by narrow canyons. Dry forest grows in the clefts, and lemurs such as the white Decken's
  sifaka leap from blade to blade. Visitors cross it today on rope bridges and ladders. It was made a World Heritage Site
  in 1990.""",
  'Field of razor limestone pinnacles',
  """A dense field of sharp, needle-like limestone pinnacles filling the whole plot, packed tightly like the bristles of
  a brush: forty to sixty spikes and thin knife-edged blades of varied heights, the tallest about half a game mountain,
  arranged in rough parallel rows with narrow, deep dark cracks between them (25,25,25). Rock colour medium grey
  (140,140,140) with darker grey-black weathered streaks (80,80,80) and pale fresh faces (190,190,185); the tips are
  very sharp and fluted. Bright green deciduous trees and shrubs (70,130,50) sprout from the cracks at the bottom and
  between rows, and one tiny rope suspension bridge spans two pinnacles. Plot edges: dry forest (90,120,60) on red-brown
  soil (150,90,60). Exaggerate the sharpness and density of the spikes so it reads like a bed of stone knives.""",
  """Jagged grey stone needles with a tiny rope bridge and green trees in the cracks; no text.""",
  """Above the stone forest: a sea of razor-sharp grey limestone pinnacles stretching to the horizon, green trees in the
  canyons, a white sifaka lemur clinging to a spike in the foreground, a rope bridge over a dark chasm, hot hazy blue
  sky; painterly; no people, no text.""")

W('SOSSUSVLEI', 'Sossusvlei', 'Africa (Namibia)', 'DUNES DESERT BARREN SCRUB', False, (0, 1, 3), 2, {}, S_DESERT,
  """Star-shaped dunes of orange-red sand, some more than 300 metres high, surround a flat white pan of clay in the
  Namib, one of the oldest deserts on Earth. The sand is reddened by a thin coat of iron oxide. The Tsauchab River reaches
  the pan only in rare wet years and then fills it with a short-lived lake. In the neighbouring pan of Deadvlei, dunes
  cut the river off centuries ago; the camel thorn trees there died, and their black skeletons still stand, too dry to
  decay. The name joins a Nama word usually translated as dead end with vlei, the Afrikaans word for a marsh or pan.""",
  'Red star dunes, white pan',
  """Two or three tall dunes with sharp knife-edge crests filling the plot (the tallest about two thirds of a game
  mountain), each a star dune with three curved arms meeting at a peak; one face of every ridge lit bright apricot-orange
  (225,120,55), the other in deep red-brown shadow (140,60,35) - bake that half-light / half-shadow contrast into the
  texture. In the hollow between them a flat, cracked, bone-white clay pan (235,230,215) about 0.3 plot across, with
  five or six dead black, twisted, leafless camel-thorn trees (35,25,20) standing on it, each with a few bare branches.
  Fine wind ripples on the sand. Exaggerate the sharp crest lines and the white pan with black trees.""",
  """A black dead tree on a white clay pan in front of a burning-orange dune and deep blue sky; no text.""",
  """Deadvlei in the early morning: the white cracked clay pan and the black skeletons of camel-thorn trees in the
  foreground, a towering orange dune behind, half in sunlight and half in shadow, an intense cobalt-blue sky; very
  graphic colour fields; painterly; no people, no text.""")

W('RICHAT', 'Richat Structure', 'Africa (Mauritania)', 'DESERT DUNES BARREN ROCKY BADLAND', False, (0, 1, 2), 1, {}, S_DESERT,
  """From orbit it looks like a giant eye or a target painted on the Sahara: rings of rock about 40 kilometres across,
  in the desert of the Adrar in Mauritania. On the ground it is hard to notice at all, for the rings are only low ridges
  and valleys of sand. Long thought to be the scar of a meteorite, it is now explained as a dome of rock layers pushed up
  from below about 100 million years ago and then worn flat, so that harder and softer layers show as circles. It has
  long served astronauts as a landmark. Local people call it Guelb er Richat.""",
  'Concentric rock rings in desert',
  """A very low-relief feature: three to four concentric, slightly oval rings filling most of the plot, made of low dark
  rock ridges (cuestas, about one twentieth of a mountain high, the ring with the steep side facing inward) alternating
  with flat bands of pale sand. Colours from outside inward: dark grey-brown rock ring (90,75,65), cream-yellow sand band
  (225,200,150), dark purple-brown ring (100,70,65), orange sand (210,150,90), dark ring, and a lighter rough centre
  (170,140,110) with a few small dark knobs. A tongue of orange dunes (215,140,70) spills over the rings from one side.
  Because it is nearly flat, EXAGGERATE colour contrast rather than height: the rings must read as a bulls-eye from
  above. Keep the height under that of a game hill.""",
  """A blue-black and sand-coloured bulls-eye of concentric rings seen from space, like an eye; no text.""",
  """The Eye of the Sahara seen from orbit: a vast blue-grey and tan bulls-eye of concentric rings in an ocean of
  orange and cream sand, tongues of dunes sweeping across it from the north-east, a thin curve of the Earth's limb and
  the black of space at the top edge; painterly but accurate; no text.""")

W('DALLOL', 'Dallol', 'Africa (Ethiopia)', 'SALT_FLATS DESERT BARREN BADLAND', False, (0, 2, 2), 1, {'iTurnDamage': 10},
  S_DESERT,
  """Few places on Earth look less like Earth. In the Danakil Depression of north-east Ethiopia, below sea level, hot
  salty water rises over a buried volcano and spreads in terraces and pools of sulphur yellow, acid green and rust red,
  crusted with white salt. Some pools are among the most acidic waters ever found in nature. Between 1960 and 1966 a
  mining camp here recorded the highest average yearly temperature of any inhabited place, nearly 35 degrees Celsius.
  This is the land of the Afar; Afar and other miners still cut blocks of salt from the plain nearby and carry them up to
  the highlands in camel caravans.""",
  'Yellow-green acid terraces, salt crust',
  """A low, broad, flat-topped mound (one tenth of a mountain high, 0.7 plot across) covered with a crazy-paving of
  small terraced pools and knobbly mineral crusts in vivid colours: bright sulphur yellow (230,210,60), acid lime green
  (150,200,80), turquoise-green water in the pools (90,190,150), orange and rust-brown (200,110,40 / 140,70,40), white
  salt rims (245,245,235). Small steaming chimneys and egg-shaped salt pillars rise among the pools. Around the mound:
  a flat white-grey salt plain (220,215,205) cracked into polygons, and on one edge a couple of eroded salt pinnacles in
  brown-red (150,90,60). Optional faint white steam. Exaggerate saturation: the yellow-green colours are the whole point.""",
  """Bright yellow, green and orange mineral terraces with a steaming vent; no text.""",
  """The hot springs of Dallol at dawn: an alien landscape of yellow, green and orange terraces and pools, steam rising,
  a white salt plain beyond with a distant camel caravan carrying salt slabs, hazy hot sky; painterly; no text.""")

W('BAOBABS', 'Avenue of the Baobabs', 'Africa (Madagascar)', 'SCRUB PLAINS GRASSLAND', False, (1, 0, 2), 1, {}, S_PLAINS,
  """Along a red dirt road near Morondava in western Madagascar, some twenty-five giant baobabs stand in a row like the
  columns of a hall, each up to about 30 metres tall, with a smooth grey-brown trunk as straight as a pillar and a small
  crown of branches at the top like roots in the air. They are Grandidier's baobabs, a species found only in Madagascar,
  and they once grew in a dense forest that people cleared for farms, leaving the trees too large and too useful to fell.
  The Malagasy call the baobab renala, mother of the forest. The avenue was first protected in 2007 and became a natural
  monument in 2015.""",
  'Row of giant bottle trees',
  """A straight red-earth dirt road (175,90,55) crossing the plot diagonally, lined on both sides by eight to ten
  enormous baobab trees: each trunk a smooth, perfectly straight, cylindrical column slightly fatter at the bottom,
  grey-brown with a reddish tint (150,120,100), about six times as tall as wide; the tallest about two thirds of a game
  mountain; at the very top a small flat-topped crown of short stubby branches spreading out like roots, with sparse
  green leaves (90,130,60) or bare. Ground: flat dry grass (170,160,90) and a few small rice paddies with water
  (100,140,110) and low green shrubs. Exaggerate the height and straightness of the trunks and keep the crowns small -
  the silhouette is 'tall bare pillars with tufts'.""",
  """A row of tall smooth baobab trunks with tufted tops against an orange sunset; no text.""",
  """Sunset on the avenue: giant baobabs lining a red dirt road, silhouetted against an orange and pink sky, their
  reflections in a still paddy pool, a zebu cart in the distance, warm dust in the air; painterly; no text.""")

W('ZHANGJIAJIE', 'Zhangjiajie Pillars', 'Asia (China)', 'LUSH GRASSLAND MUDDY', False, (0, 1, 3), 2, DEF, S_FOREST,
  """More than three thousand pillars of pale quartz sandstone, many over 200 metres tall, rise from the forested gorges
  of Wulingyuan in Hunan, China. Pines cling to their tops and ledges, and mist often fills the valleys so that the
  pillars seem to float. The sandstone was laid down in an ancient sea and later lifted; water, frost and the roots of
  plants widened its vertical cracks until the rock between them stood alone. Tujia people live in the surrounding hills.
  In 1982 Zhangjiajie became China's first national forest park, and Wulingyuan was made a World Heritage Site in
  1992.""",
  'Sandstone pillar forest with pines',
  """A dense cluster of eight to twelve tall, slender, free-standing stone pillars of different heights filling the
  plot, the tallest slightly taller than a game mountain, each about four to eight times as tall as it is wide, with
  near-vertical sides, horizontal bedding lines and rounded or flat tops. Rock pale grey-beige (190,180,160) streaked
  darker grey (110,105,95) and a little rust (160,120,90). Every pillar top and some ledges carry tufts of dark green,
  flat-topped pine trees (35,70,40). Between the pillars at the base: a white-grey mist layer (semi-transparent,
  230,235,235) covering the lower third, and green forest (60,110,50) below it. Exaggerate the height-to-width ratio and
  the vertical separation of each pillar so they read as individual columns, not a mountain.""",
  """Tall pale stone pillars with pines on top rising from a sea of white mist; no text.""",
  """Morning in Wulingyuan: towering sandstone pillars crowned with twisted pines rising from swirling mist, layer
  behind layer fading into the distance like a Chinese ink painting but in colour, soft green and grey, a single bird in
  flight; painterly; no people, no text.""")

W('ZHANGYE_DANXIA', 'Zhangye Danxia', 'Asia (China)', 'ROCKY BADLAND BARREN DESERT SCRUB', False, (0, 1, 2), 1, {}, S_DESERT,
  """Ridges striped like a rainbow roll across the foothills of the Qilian Mountains near Zhangye in Gansu, China: bands
  of red, orange, yellow, cream, green and purple laid one above another, then tilted and worn into soft rounded hills.
  The layers are sandstones and mudstones laid down over many millions of years, each coloured by its own minerals,
  mostly iron. The same mountain-building that raised the Himalayas tilted them, and wind and rain have carved the
  ridges since. Danxia, rosy clouds, is the Chinese name for landscapes of red sandstone.
  The colours glow brightest after rain and in the low evening sun.""",
  'Rainbow-striped ridges and hills',
  """A set of three or four parallel, rounded, sharp-crested ridges filling the plot (the tallest about half a game
  mountain), separated by narrow gullies, their slopes deeply furrowed by rain rills. All surfaces are painted with
  thin, parallel, tilted stripes (about 20 bands per ridge, tilted 20-30 degrees and following the same direction across
  every ridge): brick red (180,70,50), orange (215,130,60), mustard yellow (215,180,90), cream-white (230,215,185),
  pale grey-green (150,160,130), lavender-purple (150,110,130), pink (215,150,140), repeating irregularly. No
  vegetation except a few tiny tufts in the gullies. Exaggerate saturation and stripe width so the rainbow stripes read at
  plot scale; this is the whole identity of the model.""",
  """Rolling hills with bold tilted stripes of red, orange, yellow and purple; no text.""",
  """Evening at the rainbow mountains: rolling ridges banded in red, orange, yellow, cream, green and purple glowing
  in low golden light, long blue shadows in the gullies, the snowy Qilian range faint on the horizon; painterly; no people,
  no boardwalks, no text.""")

W('KAILASH', 'Mount Kailash', 'Asia (Tibet)', 'JAGGED PERMAFROST TUNDRA ROCKY', False, (0, 1, 4), 2, PEAK, S_PEAK,
  """No climber is known to have stood on the summit of this mountain, for to four religions it is too holy to climb.
  Kailash rises over 6,600 metres in western Tibet, a lone dark pyramid streaked with horizontal bands of rock and
  snow, its south face split by a vertical gully. Hindus revere it as the home of Shiva, Buddhists as the seat of
  Demchok, Jains as the place where their first teacher won liberation, and followers of Bon as the sacred centre of the
  world. Tibetans call it Gang Rinpoche, precious jewel of snow. Pilgrims walk the kora, a circuit of about 52 kilometres
  round its base; the Indus, Sutlej, Brahmaputra and Karnali rise near it.""",
  'Banded snow pyramid, prayer flags',
  """A single massive, almost symmetrical four-sided pyramid with a rounded, snow-capped dome summit (like a cut gem or
  a domed tent), standing on a wide base of brown ridges; footprint 0.85 plot, height 1.2 times a game mountain. The
  south face (the face toward the camera) is the signature: dark brown-grey rock (85,70,60) crossed by clear horizontal
  bands of snow ledges (240,242,248), like the steps of a stairway, and split down its middle by one deep vertical
  snow-filled gully, so that the bands and gully make a cross. The summit dome is fully white. The lower slopes are
  rust-brown and ochre scree (150,100,70) and the ground around is bare brown-grey high plateau (140,125,100); on one
  ridge at the foot a small cluster of lines of coloured prayer flags (blue, white, red, green, yellow) on a pole.
  Exaggerate the horizontal banding and the vertical gully.""",
  """A dark pyramid with horizontal snow bands and a vertical snow gully forming a cross, small prayer flags in front;
  no text.""",
  """The south face of Kailash from the pilgrim path: the great dark pyramid with its horizontal snow ledges and vertical
  gully under a cobalt Tibetan sky, strings of prayer flags snapping in the wind, a stone cairn and a lone yak on the
  brown plateau, the blue lake Manasarovar glinting in the distance; painterly; no text.""")

W('HA_LONG_BAY', 'Ha Long Bay', 'Asia (Vietnam)', 'COAST_TROPICAL COAST', True, (1, 0, 3), 2, DEF, S_COAST,
  """About 1,600 limestone islands and islets rise straight out of the green water of the Gulf of Tonkin in northern
  Vietnam, steep towers and domes wrapped in forest, many hollowed by caves and arches. They are the tops of a drowned
  karst landscape: over millions of years tropical rain dissolved a thick limestone plateau into towers, and when the last
  ice age ended the rising sea flooded the valleys between them. Fishing families long lived here in floating villages.
  The name means where the dragon descends: in legend, dragons sent to defend the land spat out jewels that became the
  islands, a wall against invaders from the sea. It became a World Heritage Site in 1994.""",
  'Karst tower islets in green sea',
  """Seven to ten steep limestone islets rising straight out of a water plot (the game draws the water; the model adds
  the islands): rounded towers and domes with near-vertical sides, each two to three times as tall as wide, the tallest
  about two thirds of a game mountain, of different sizes and spacing. Their sides are grey-white limestone (175,170,160)
  with black water streaks (70,70,70) and an undercut notch at the waterline; their tops and ledges are covered in dense
  dark green jungle (45,90,45). One islet has a sea arch you can see through, another a dark cave mouth. Water at their
  feet a calm emerald jade green (70,140,120). One small wooden junk with ochre-red ribbed batten sails (185,80,50)
  between the islets for scale. Exaggerate the steepness of the towers.""",
  """Steep green-topped limestone towers rising from jade water with a red-sailed junk; no text.""",
  """Ha Long Bay in soft morning haze: rows of steep jungle-covered limestone towers fading into mist, calm jade-green
  water, a wooden junk with red-brown batten sails and a small floating fishing hut in the foreground; painterly, quiet;
  no text.""")

W('CHOCOLATE_HILLS', 'Chocolate Hills', 'Asia (Philippines)', 'GRASSLAND LUSH', False, (1, 0, 2), 1, {}, S_GRASS,
  """At least 1,260 rounded hills, almost all alike, cover more than 50 square kilometres of the island of Bohol in the
  Philippines, rising like haystacks from flat green farmland. Most stand 30 to 50 metres high. Grass covers them, and in
  the dry season it turns brown, which gave them their name. They are made of old marine limestone, raised from the sea
  and dissolved by rain into separate cones, though geologists still debate how they came to be so even. One legend says
  two giants hurled stones at each other for days and left without clearing up; another tells of the tears of a giant
  grieving for a mortal woman.""",
  'Many round brown haystack hills',
  """Fifteen to twenty small, smooth, rounded, nearly identical cone-shaped hills (like upturned bowls or haystacks)
  scattered evenly across the plot, each about one eighth of the plot across and as tall as wide, the tallest about one
  quarter of a game mountain. Their slopes are covered in short grass, chocolate-brown (120,80,45) to tan (160,120,70)
  on the tops and turning olive-green (110,120,60) near the base. Between them flat bright green fields and rice paddies
  (90,150,60) with a few coconut palms and patches of dark green forest (40,90,40). Exaggerate the evenness of spacing
  and the brown-on-green contrast; the hills must look like a field of chocolate drops.""",
  """Rows of round brown hills like chocolate drops on a green plain; no text.""",
  """The Chocolate Hills in the dry season from a viewpoint: hundreds of rounded brown hills stretching to the horizon
  over a green plain with palm trees and rice fields, white clouds in a bright tropical sky; painterly; no people, no
  text.""")

W('HEAVEN_LAKE', 'Heaven Lake (Mount Paektu)', 'Asia (Korea / China)', 'TAIGA ROCKY TUNDRA PERMAFROST JAGGED', False, (1, 0, 2), 1,
  {'_hills': 1}, S_TUNDRA,
  """A deep blue lake fills the crater at the top of Paektu, at 2,744 metres the highest mountain of Korea, on the
  border of North Korea and China. Grey and white cliffs of pumice ring the water, which lies about 2,190 metres up,
  reaches 384 metres deep and stays frozen for much of the year. The crater took its present shape in the
  great eruption of 946, one of the largest of the last two thousand years, which scattered ash as far as Japan. Koreans
  call the lake Cheonji and the Chinese Tianchi, both meaning heaven lake; the mountain is Paektu to Koreans and Changbai
  to the Chinese, and both Koreans and Manchus trace their origins to it.""",
  'Caldera lake ringed by peaks',
  """A broad, flattened volcanic massif filling the plot (height about two thirds of a game mountain, gentle outer
  slopes) with a large round crater at the top, 0.5 plot across, whose rim is a ring of jagged little peaks and cliffs;
  inside the rim, steep crumbling walls drop to a deep, perfectly calm, dark sapphire-blue lake (30,70,140; lighter
  turquoise 70,130,170 at the edges). Rim rock: pale grey to white pumice (200,195,185) and darker grey-brown lava
  (100,90,85), with snow patches (240,242,248) in the gullies. One notch in the rim lets a thin waterfall stream out
  down the outer slope. Outer slopes: grey-ochre scree above, then a belt of dark green conifer forest (40,70,45) at the
  plot edges. Exaggerate the lake's blue against the pale rim so the 'eye in the mountain' reads from above.""",
  """A sapphire-blue crater lake ringed by pale jagged peaks with snow; no text.""",
  """Heaven Lake from the crater rim in clear morning light: a deep blue lake mirroring the jagged grey and white peaks
  of the rim, patches of snow, a few wildflowers on the pumice in the foreground, white clouds drifting below the rim
  outside; painterly; no people, no text.""")

W('BUNGLE_BUNGLE', 'Bungle Bungle Range', 'Oceania (Australia)', 'SCRUB PLAINS BARREN DESERT ROCKY', False, (0, 1, 2), 2, DEF,
  S_DESERT,
  """Hundreds of beehive-shaped domes of sandstone, banded in orange and dark grey like a tiger's back, crowd together in
  Purnululu National Park in the east Kimberley of Western Australia. The orange bands are stained with iron oxide; the
  grey ones are damper layers where cyanobacteria grow on the rock. The sandstone was laid down by rivers about 350
  million years ago and has been carved by rain into domes divided by deep, narrow gorges with palms in their shade. The
  land belongs to the Gija and Jaru peoples; Purnululu is said to mean sandstone in the local language. Few outsiders
  knew of the range until the early 1980s. It became a World Heritage Site in 2003.""",
  'Striped orange-black beehive domes',
  """A tightly packed cluster of ten to fifteen rounded beehive domes of different sizes filling the plot, the tallest
  about half a game mountain, each roughly as tall as wide with steep sides and a rounded top, separated by narrow dark
  crevices and gorges. Every dome is painted with distinct horizontal stripes of alternating bright orange (215,110,45)
  and charcoal grey-black (55,55,55), each band about one tenth of the dome's height, lines slightly wavy and continuous
  around the dome. A few bright green fan palms (Livistona, 80,140,60) in the gorges; ground around: red-orange sand
  (190,100,55) with spinifex grass tussocks (175,165,100) and a few white-trunked gum trees. Exaggerate the stripes -
  they are the whole identity of the model.""",
  """Round beehive domes with bold orange and black horizontal stripes against blue sky; no text.""",
  """The beehive domes of Purnululu in late afternoon: crowded rounded domes banded orange and black, a dry creek bed
  of white sand winding between them, spinifex and a white-barked gum tree in the foreground, intense blue sky;
  painterly; no people, no text.""")

W('TWELVE_APOSTLES', 'Twelve Apostles', 'Oceania (Australia)', 'COAST', True, (1, 0, 2), 2, {'bCoastalOnly': 1},
  S_COAST,
  """Tall pillars of golden limestone stand in the surf off the cliffs of Victoria in south-east Australia, the largest
  about 45 to 50 metres high. The Southern Ocean cut them from the mainland: waves hollowed caves in the soft cliffs, the caves
  broke through into arches, and the arches fell, leaving stacks that the sea now wears away at their feet. There were
  never twelve; they were once called the Sow and Piglets, and the grander name was given to draw visitors. One collapsed
  into the sea in 2005. The limestone formed from the shells and skeletons of sea creatures between about 14 and 9
  million years ago. This is the country of the Eastern Maar peoples.""",
  'Limestone sea stacks below cliffs',
  """On a water plot (the game draws the water; the model adds rock): along one plot edge a straight, sheer mainland
  cliff (about half a game mountain high) with a flat green-grass top (120,140,70), and standing in the sea in front of
  it, in a loose row parallel to the cliff, six to seven free-standing stacks of different sizes - tall rectangular and
  tapered pillars, each three to four times as tall as wide, the tallest nearly as tall as the cliff, one of them a
  short broken stump. Rock is golden yellow-ochre limestone (210,170,100) with horizontal pale and darker bands
  (230,200,140 / 170,130,80) and dark wet bases; each stack has a ring of white surf (240,245,245) at its foot. Water
  deep teal (40,110,120). Exaggerate the separation between stacks and the surf rings so each pillar reads alone.""",
  """Golden limestone pillars standing in white surf below a cliff, at sunset; no text.""",
  """Sunset at the Twelve Apostles: golden limestone stacks standing in the rolling surf of the Southern Ocean, a
  long line of cliffs receding into sea spray, the sun low on the horizon turning the sea gold and violet; painterly; no
  people, no text.""")

W('EREBUS', 'Mount Erebus', 'Antarctica (Ross Island)', 'ICE PERMAFROST JAGGED TUNDRA', False, (0, 2, 3), 2, PEAK, S_TUNDRA,
  """The southernmost active volcano on Earth rises 3,794 metres above Ross Island in Antarctica, a broad white cone
  that trails a plume of steam into the polar sky. In its summit crater lies one of the few long-lived lakes of molten
  lava in the world, and around its rim escaping heat has built hollow towers and caves of ice. When James Clark Ross
  sailed into these waters in 1841 he saw it erupting and named it after his ship, HMS Erebus; its quieter neighbour he
  named Terror, after the other. A party from Ernest Shackleton's expedition first climbed it in 1908. Antarctica has no
  native people; its names are the explorers' own.""",
  'Ice volcano with lava lake',
  """A broad, symmetrical, snow-covered volcanic cone filling the plot (base 0.9 plot, height about 1.1 times a game
  mountain, gentle lower slopes, steeper upper cone), with a wide flat summit crater; inside the crater a smaller inner
  pit holding a small glowing lava lake (bright orange-red 255,100,30 with black crust lines, use self-illumination if
  possible). From the crater rises a thin white-grey plume of steam drifting to one side. Snow and ice everywhere
  (240,245,250, blue shadows 190,210,230), with some dark exposed lava ridges near the summit (55,50,50) and, on the
  upper slopes, a few small white ice towers (fumarole chimneys, knobbly upright columns). The lower slopes break into a
  white ice shelf at the plot edges with blue-grey crevasses. Exaggerate the glow of the lava lake and the plume.""",
  """A white volcanic cone with a red glow in its crater and a steam plume, against a pale polar sky; no text.""",
  """Mount Erebus across the frozen sea: a vast white cone with a trail of steam from the summit, the low polar sun
  casting long blue shadows, an orange glow in the crater, pressure ridges of sea ice and a few emperor penguins in the
  foreground; painterly, immense and quiet; no people, no text.""")

W('GREAT_BLUE_HOLE', 'Great Blue Hole', 'Caribbean (Belize)', 'COAST_TROPICAL', True, (1, 0, 3), 2, {'bCoastalOnly': 1},
  S_COAST,
  """A near-perfect circle of deep, dark blue, about 300 metres across and some 125 metres deep, lies in the pale
  turquoise shallows of Lighthouse Reef, an atoll off the coast of Belize. It was once a cave on dry land: during the ice
  ages, when the sea stood far lower, rainwater dissolved a cavern in the limestone, its roof fell in, and when the ice
  melted the sea poured in. Divers find stalactites hanging from ledges deep below the surface, formed in air long ago.
  The ocean explorer Jacques Cousteau brought his ship Calypso here in 1971 and made it famous. It is part of the Belize
  Barrier Reef Reserve System, a World Heritage Site since 1996.""",
  'Dark blue circle in reef',
  """A water-surface overlay model on a water plot: a large, perfectly round disc of very dark navy blue (10,30,90),
  0.55 plot across, in the centre of the plot, with a sharp edge and a thin ring of medium blue (30,90,170) just inside
  the edge, surrounded by a broad ring of very pale, bright turquoise shallow water (90,210,210 to 170,235,225) over
  sand, and around that a ring of brown-ochre coral reef patches (150,120,80) just breaking the surface with white surf
  lines (240,245,245). On one side a small white sand cay with two or three coconut palms (60,130,60). Model the hole as
  a slight dip (an actual hollow, a little below the water surface) so it does not look painted. The colour contrast of
  the dark circle inside the turquoise ring is the identity - exaggerate it.""",
  """A perfect dark blue circle inside a ring of bright turquoise reef, seen from above; no text.""",
  """The Great Blue Hole seen from a low-flying vantage: a perfect deep-blue circle ringed by turquoise shallows and a
  coral reef, white surf on the outer reef, a small palm-topped cay, open Caribbean beyond under puffy white clouds;
  painterly; no aircraft, no boats, no text.""")

# ---------------------------------------------------------------------------------------------------------------
FLAG_ORDER = ['bRequiresFlatlands', 'bNoCoast', 'bCoastalOnly', 'bNoRiver', 'bAddsFreshWater', 'iDefense',
              'iHealthPercent', 'bCountsAsPeak', 'iTurnDamage']
# Tag order of the written FeatureInfo (follows CvFeatureInfo::read / the core file's order of these tags).


def nwords(s):
    """Word count as hz_validate._words (\"2,744\" counts 2)."""
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))


def esc_check(s, where):
    for ch in s:
        if ord(ch) > 126 or ch in '<>&%\t\r\n':
            raise SystemExit('bad character %r in %s' % (ch, where))


def feature_xml(w):
    t = 'FEATURE_PLATY_HZ_NW_' + w['name']
    k = 'TXT_KEY_FEATURE_HZ_NW_' + w['name']
    L = []
    a = L.append
    a('\t\t<FeatureInfo>')
    a('\t\t\t<Type>%s</Type>' % t)
    a('\t\t\t<Description>%s</Description>' % k)
    a('\t\t\t<Civilopedia>%s_PEDIA</Civilopedia>' % k)
    a('\t\t\t<ArtDefineTag>ART_DEF_FEATURE_HZ_NW_%s</ArtDefineTag>' % w['name'])
    a('\t\t\t<YieldChanges>')
    for y in w['yields']:
        a('\t\t\t\t<iYieldChange>%d</iYieldChange>' % y)   # live child name (66 uses in the core file; read by position)
    a('\t\t\t</YieldChanges>')
    a('\t\t\t<iMovement>%d</iMovement>' % w['move'])
    a('\t\t\t<iSeeThrough>1</iSeeThrough>')
    flags = dict(w['flags'])
    hills = flags.pop('_hills', 0)
    if not w['water'] and not hills:
        flags['bRequiresFlatlands'] = 1
    unknown = set(flags) - set(FLAG_ORDER)
    assert not unknown, (w['name'], unknown)
    # tag order as the core CIV4FeatureInfos.xml uses it (Jungle, Swamp, Mangrove, Baikal, Sopka, Great Barrier)
    for f in ('iHealthPercent', 'iDefense', 'iTurnDamage', 'bNoCoast', 'bCoastalOnly', 'bNoRiver', 'bRequiresFlatlands',
              'bAddsFreshWater'):
        if f in flags:
            a('\t\t\t<%s>%d</%s>' % (f, flags[f], f))
    # iAppearance -1: CvGame::normalizeAddExtras (CvGame.cpp 1912, 2050) seeds start plots with the FIRST feature having
    # iAppearance > -1 and food + production > 0 - the default 0 let the bench's Continents map grow 17 Maelstroms.
    # Every other reader only compares (rand(10000) < value, == 10000, > -1), so -1 is safe everywhere.
    a('\t\t\t<iAppearance>-1</iAppearance>')
    a('\t\t\t<bNoCity>1</bNoCity>')
    a('\t\t\t<bNoImprovement>1</bNoImprovement>')
    a('\t\t\t<bNoBonus>1</bNoBonus>')
    a('\t\t\t<bNukeImmune>1</bNukeImmune>')
    if 'bCountsAsPeak' in flags:
        a('\t\t\t<bCountsAsPeak>1</bCountsAsPeak>')
    a('\t\t\t<bIgnoreTerrainCulture>1</bIgnoreTerrainCulture>')
    a('\t\t\t<TerrainBooleans>')
    for tt in w['terrains']:
        a('\t\t\t\t<TerrainBoolean>')
        a('\t\t\t\t\t<TerrainType>TERRAIN_%s</TerrainType>' % tt)
        a('\t\t\t\t\t<bTerrain>1</bTerrain>')
        a('\t\t\t\t</TerrainBoolean>')
    a('\t\t\t</TerrainBooleans>')
    a('\t\t\t<WorldSoundscapeAudioScript>%s</WorldSoundscapeAudioScript>' % w['sound'])
    a('\t\t</FeatureInfo>')
    return L


def main():
    names = [w['name'] for w in SPEC]
    assert len(names) == 28 and len(set(names)) == 28, names
    for w in SPEC:
        for f in ('display', 'pedia', 'subject', 'model', 'icon', 'splash'):
            esc_check(w[f], w['name'] + '.' + f)

    # FeatureInfos
    x = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons round 6 "Atlas", batch AN: 28 natural wonders of the Earth. GENERATED by _work/gen_an.py - do not edit. -->',
         '<Civ4FeatureInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">', '\t<FeatureInfos>']
    for w in SPEC:
        x += feature_xml(w)
    x += ['\t</FeatureInfos>', '</Civ4FeatureInfos>', '']
    os.makedirs(os.path.dirname(OUT_XML), exist_ok=True)
    open(OUT_XML, 'w', encoding='ascii', newline='\r\n').write('\n'.join(x))

    # GameText (header as the installed Horizons text files)
    g = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for w in SPEC:
        k = 'TXT_KEY_FEATURE_HZ_NW_' + w['name']
        for tag, txt in ((k, w['display']), (k + '_PEDIA', w['pedia'])):
            g += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % txt, '\t</TEXT>']
    g += ['</Civ4GameText>', '']
    os.makedirs(os.path.dirname(OUT_TXT), exist_ok=True)
    open(OUT_TXT, 'w', encoding='ascii', newline='\r\n').write('\n'.join(g))

    # Art requests
    r = ['id\tkind\tsubject\tbrief']
    for w in SPEC:
        i = 'hz_nw_' + w['name'].lower()
        r.append('%s\tmodel\t%s\t%s' % (i, w['subject'], w['model']))
        r.append('%s\ticon\t%s\t%s' % (i, w['subject'], w['icon']))
        r.append('%s\tsplash\t%s\t%s' % (i, w['subject'], w['splash']))
    open(OUT_ART, 'w', encoding='ascii', newline='\n').write('\n'.join(r) + '\n')

    # Table for the notes
    t = ['| # | NAME | display | region | terrains | flags | F/P/C | move | words |', '|---|---|---|---|---|---|---|---|---|']
    for n, w in enumerate(SPEC, 1):
        fl = dict(w['flags'])
        if not w['water'] and not fl.pop('_hills', 0):
            fl['bRequiresFlatlands'] = 1
        fls = ', '.join(('%s %d' % (f, fl[f])) if f.startswith('i') else f for f in FLAG_ORDER if f in fl)
        if w['water']:
            fls = 'water; ' + fls if fls else 'water'
        t.append('| %d | %s | %s | %s | %s | %s | %d/%d/%d | %d | %d |' % (
            n, w['name'], w['display'], w['region'], ' '.join(w['terrains']), fls, w['yields'][0], w['yields'][1],
            w['yields'][2], w['move'], nwords(w['pedia'])))
    open(OUT_TAB, 'w', encoding='ascii', newline='\n').write('\n'.join(t) + '\n')

    print('wrote', OUT_XML)
    print('wrote', OUT_TXT)
    print('wrote', OUT_ART)
    print('wrote', OUT_TAB)
    for w in SPEC:
        print('%-18s %3d words  yields %s  model brief %d words' % (w['name'], nwords(w['pedia']), w['yields'],
                                                                     len(w['model'].split())))


if __name__ == '__main__':
    main()
