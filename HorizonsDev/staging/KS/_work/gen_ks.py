# -*- coding: ascii -*-
"""Generator for Horizons batch KS (round 12 "Worldwright", Act I): the staged terraforming of Mars, the Moon and Venus.

    python gen_ks.py            write every staged file of the batch
    python gen_ks.py --check    write, then check: every Type named exists (live game, round-12 plan or this batch),
                                every text key is new against the live game and the other staged batches, ASCII only,
                                pedia lengths 60-120 words, no forbidden characters in texts

ONE set of tables below (FEATURES, PROJECTS, BUILDS, UNIT_MERGES, PROCESS) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_KS_CIV4FeatureInfos.xml          7 stage features (FEATURE_HZ_<N>)
  Modules\\Horizons\\Horizons_KS_CIV4ArtDefines_Feature.xml    their art defines (stand-in models of the live game)
  Modules\\Horizons\\Horizons_KS_CIV4ProjectInfo.xml           7 world projects (PROJECT_HZ_<N>)
  Modules\\Horizons\\Horizons_KS_CIV4ImprovementInfos.xml      3 placeholder improvements of the hand builds
  Modules\\Horizons\\Horizons_KS_CIV4BuildInfos.xml            3 hand builds (FeatureChange)
  Modules\\Horizons\\zDepend_Horizons_KS_CIV4UnitInfos.xml     the builds merged onto 3 live space workers
  XML\\GameText\\Modules\\Horizons\\Horizons_KS_CIV4GameText.xml all texts
  art_KS.tsv and _work\\art_KS.tsv                              picture requests (round 11 format)
  _work\\table_KS.tsv                                           one row per item (the final table)
  _work\\process_for_KP.tsv                                     the paced process as data, for batch KP
Never hand-edit the generated files; notes_KS.md and factcheck_KS.md are written by hand.

Rules: PRIMER_R11 4.0 / 4.11 / 4.13 / 4.15 / 5, ENGINE_FACTS_R6 A2 (features), AUTHOR_BRIEF_R12, plan sol.tsv,
notes_KS.md "Deviations". Project cost = 8 x the house REG cost at the technology's cost column (as batch JB): a
round-12 technology's cost column from content\\r12\\TECH_PLAN_R12.tsv, a live one from content\\r7\\cost_columns.tsv.
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KS = os.path.dirname(HERE)
STAGING = os.path.dirname(KS)
HZ = os.path.dirname(STAGING)
R12 = os.path.join(HZ, 'content', 'r12')
PLAN_TECHS = os.path.join(R12, 'TECH_PLAN_R12.tsv')
KT_TYPES = os.path.join(R12, 'plan', 'tech_types_KT.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
B = 'KS'


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN = dict((d['type'], d) for d in read_tsv(PLAN_TECHS))
LIVE_COLS = dict((d['type'], int(float(d['cost_col']))) for d in read_tsv(COLS) if d.get('cost_col', '').strip())
REG = {}
for _d in read_tsv(LEVELS):
    if _d.get('cost_col', '').strip() and _d.get('rule_REG', '').strip():
        REG.setdefault(int(_d['cost_col']), int(_d['rule_REG']))


def cost_col(tech):
    if tech in PLAN and PLAN[tech].get('cost_col', '').strip():
        return int(PLAN[tech]['cost_col'])
    return LIVE_COLS[tech]


def grid_col(tech):
    if tech in PLAN:
        return PLAN[tech]['x_new']
    return LIVE_GRID.get(tech, '?')


LIVE_GRID = {'TECH_PARATERRAFORMING': '168'}     # live iGridX (live_ks.py; checked in --check)


# =====================================================================================================================
# terrains of the bodies (live P2K TerrainInfos; placement shares in PrivateMaps\C2C_Sol.py MARS_MIX / MOON_MIX / VENUS_MIX)
# =====================================================================================================================
MARS6 = ['TERRAIN_MARTIAN_PLAINS', 'TERRAIN_MARTIAN_BARREN', 'TERRAIN_MARTIAN_ROCKY', 'TERRAIN_MARTIAN_PERMAFROST',
         'TERRAIN_MARTIAN_DESERT', 'TERRAIN_MARTIAN_DUNES']
MARS_ICE = 'TERRAIN_MARTIAN_ICE'
MOON5 = ['TERRAIN_LUNAR_REGOLITH', 'TERRAIN_LUNAR_MARE', 'TERRAIN_LUNAR_HIGHLAND', 'TERRAIN_LUNAR_RILLE',
         'TERRAIN_LUNAR_DOME']
VENUS3 = ['TERRAIN_VENUS', 'TERRAIN_VENUS_LOWLANDS', 'TERRAIN_VENUS_HIGHLANDS']
GREEN_MARS = 'TERRAIN_GREEN_MARS'
GREEN_MOON = 'TERRAIN_GREEN_MOON'


def F(**k):
    k.setdefault('health', 0)
    return k


# =====================================================================================================================
# THE FEATURES (stage 1 and 2 of Mars and the Moon, all three stages of Venus)
#   yields = what the feature ADDS (food, production, commerce) to the plot's 0/0/2
#   model / scale = the stand-in of today (a live model); the real model is requested in art_KS.tsv
# =====================================================================================================================
FEATURES = [
    F(name='THAW_FIELDS', title='Thaw Fields', body='Mars', stage='M1', terrains=MARS6, yields=(0, 0, 1),
      model='Art/Terrain/Features/Bog/Bog.nif', scale='1.0', standin='live Peat Bog (low wet ground)',
      pedia=("Bare Martian ground where the warming planet first lets water move. Carl Sagan asked in Icarus in 1973 "
             "how Mars might be made habitable; later studies priced the push, from orbital mirrors aimed at the polar "
             "caps (Robert Zubrin and Christopher McKay, 1993) to factory-made fluorine gases thousands of times "
             "stronger than carbon dioxide (Margarita Marinova, McKay and Hirofumi Hashimoto, 2005). On a thaw field "
             "the season's frost melts into brines that settlers pump and trade. A worker can thaw one plot ahead of "
             "the front with a blanket of silica aerogel, the solid-state greenhouse of Robin Wordsworth and "
             "colleagues (2019). Every improvement on the plot stays."),
      model_brief=("Seasonal melt on rust-red ground: five to eight small, irregular dark-wet patches and shallow "
                   "brine puddles (dark brown, a thin pale salt rim), a few low frost crusts in their shade, scattered "
                   "over the plot but leaving bare ground between them; nothing higher than a tenth of a forest tree. "
                   "No plot-sized sheet, no straight edges: each patch is a soft-edged decal floating 2.5 units up "
                   "(memory c2c-3d-model-pipeline)."),
      icon_brief=("Close view of red Martian ground cracked by a dark, wet seep and a small brine pool with a white "
                  "salt rim, thin frost in the shadow of a rock; rust red, dark brown, white. One subject, readable at "
                  "64 px; no text.")),
    F(name='LICHEN_FIELDS', title='Lichen Fields', body='Mars', stage='M2', terrains=MARS6, yields=(1, 0, 0),
      health=10, model='Art/Terrain/Features/seagrass/wheat.nif', scale='0.5',
      standin='live Sea Grass at its live scale (low green tufts)',
      pedia=("The first living soil on Mars. The biophysicist Robert Haynes named this step ecopoiesis in 1990: the "
             "making of a self-sustaining ecosystem on a lifeless world. James Graham's study of 2004 in Astrobiology "
             "described the greening of Mars as a descent down a high mountain, from polar desert through tundra to "
             "forest, each community preparing the ground for the next. Lichen fields are the top of that mountain: "
             "crusts of hardy microbes, algae and lichens that bind dust into the first soil. They give a little food "
             "and, where many lie near a city, a little health."),
      model_brief=("Biological soil crust in scattered rosettes on red ground: twenty to thirty low, roundish clumps "
                   "of black-green crust and grey-green, yellow and orange lichen, each the size of a small bush seen "
                   "from above, a few tiny moss cushions; bare rust soil shows between them. Low (no taller than a "
                   "worker's knee at plot scale), soft-edged, no carpet over the whole plot."),
      icon_brief=("A palm-sized patch of red Martian soil carrying orange and yellow lichen rosettes and a black-green "
                  "crust, frost grains around it; orange, olive, rust. One subject; no text.")),
    F(name='ROOFED_VALES', title='Roofed Vales', body='Moon', stage='L1', terrains=MOON5, yields=(0, 0, 1),
      model='Art/Structures/Buildings/biodome/biodome.nif', scale='6.0',
      standin='live Biodome building model (a single dome; size at fScale 6 UNVERIFIED)',
      pedia=("Lunar valleys and crater floors closed under a roof. In 1992 Richard Taylor set out paraterraforming, the "
             "worldhouse, in the Journal of the British Interplanetary Society: instead of changing a whole world's "
             "air, hold a transparent roof a kilometre or more above the ground on towers and cables and fill the space "
             "beneath with breathable air. The Moon is among the worlds proposed for it, and here the roofs come valley "
             "by valley. The ground under a vale keeps its old nature, so the works that need rille or mare stay "
             "possible, and the sealed space adds commerce."),
      model_brief=("Two or three low transparent roof-spans over a shallow grey valley: thin pale glass panels on a "
                   "lattice, held by a few slender masts with fan-shaped cables, a faint green-lit interior visible "
                   "through the glass; the roofs cover parts of the plot, not all of it, and slope down to the ground at "
                   "their ends (nothing ends in a vertical edge in mid-air). Height at most that of a small city "
                   "building."),
      icon_brief=("A shallow lunar valley seen at a low angle under a black sky, closed by a long glass roof on slender "
                  "masts, warm light and a strip of green inside; grey, black, glass blue. One subject; no text.")),
    F(name='LUNAR_HEATH', title='Lunar Heath', body='Moon', stage='L2', terrains=MOON5, yields=(1, 0, 0),
      health=10, model='Art/Terrain/Features/sword_grass/wheat.nif', scale='0.5',
      standin='live Very Tall Grass model at half its live scale',
      pedia=("Open ground under a thin new sky. In 1974 Richard Vondrak wrote in Nature that the lunar vacuum is a "
             "fragile state that human activity could change: each Apollo landing had for a while roughly doubled the "
             "Moon's faint atmosphere. A far larger release, he reckoned, would be stripped by sunlight and the solar "
             "wind only at its outer fringe and would last for centuries. Lunar heath is what grows once such air is "
             "made on purpose: mosses, sedges and dwarf shrubs on regolith worked into soil. It gives food and, where "
             "much of it lies near a city, a little health."),
      model_brief=("Low heath on grey regolith: fifteen to twenty-five scattered cushions of dark green moss, "
                   "bronze sedge tussocks and a few knee-high dwarf shrubs with tiny pale flowers, bare grey soil "
                   "between them; soft edges, no carpet over the whole plot."),
      icon_brief=("Dwarf heather and moss cushions on grey lunar soil under a pale blue-black sky with the Earth low "
                  "on the horizon; green, grey, pale blue. One subject; no text.")),
    F(name='COOLING_CRUST', title='Cooling Crust', body='Venus', stage='V1', terrains=VENUS3, yields=(0, 1, 0),
      model='Art/Terrain/Features/rockforms_dark/rockform3.nif', scale='0.5',
      standin='live dark rock formation 3 at half scale',
      pedia=("Venus in the shade. In 1991 Paul Birch proposed in the Journal of the British Interplanetary Society to "
             "cool the planet with a vast slatted shade of mirrors near the inner Lagrange point between Venus and the "
             "Sun. Deprived of sunlight, a surface that now averages about 460 degrees Celsius would slowly give its "
             "heat to space, helped by heat pipes carrying warmth up through the atmosphere. Cooling crust is the first "
             "ground cool enough to work: cracked basalt plains where machines can stay and dig. It adds production; "
             "the surface mines and aerial farms of Venus go on beside it."),
      model_brief=("Cooling basalt: a few low, dark grey slabs and plates with glowing dull-red seams fading to black, "
                   "thin steam wisps at two or three cracks, scattered over part of the plot; low relief, soft ends that "
                   "sink into the ground, no plot-sized plate."),
      icon_brief=("Cracked black basalt plain with faint dull-red seams under a dim orange sky darkened by a distant "
                  "shade; black, dull red, amber. One subject; no text.")),
    F(name='CARBON_SNOWFIELDS', title='Carbon Snowfields', body='Venus', stage='V2', terrains=VENUS3,
      yields=(0, 2, 0), model='Art/Terrain/Features/rockforms_polar/rockform2.nif', scale='0.5',
      standin='live polar rock formation 2 at half scale (snow-capped rock)',
      pedia=("Frozen air. Birch's plan for Venus did not stop at cooling: once the planet fell below the triple point "
             "of carbon dioxide, about minus 57 degrees Celsius, its dense atmosphere would fall as snow and lie on the "
             "ground as dry ice. He proposed to bury the frost under insulating rock or ship it off the planet, perhaps "
             "as greenhouse gas for Mars. Carbon snowfields are those drifts, quarried as feedstock for industry: a "
             "planet's former sky turned into a mine. They add production to every plot they cover."),
      model_brief=("Drifts of dry-ice snow: three to five low white-blue mounds and wind-carved ridges with a grey "
                   "rock showing through, a small quarry cut with a stack of white blocks at one side; low, soft-edged, "
                   "the ground between the drifts stays dark."),
      icon_brief=("White-blue drifts of carbon dioxide snow on a dark plain, one block cut out of a drift, a grey sky; "
                  "white, ice blue, charcoal. One subject; no text.")),
    F(name='TEMPERATE_BASINS', title='Temperate Basins', body='Venus', stage='V3', terrains=VENUS3,
      yields=(1, 2, 1), health=10, model='Art/Terrain/Features/Oasis/Oasis.nif', scale='1.0',
      standin='live Oasis (a pond with plants)',
      pedia=("The end of the long plan for Venus. With the carbon dioxide frozen and buried, a nitrogen sky of about "
             "three and a half bar remains. Birch proposed bringing water by breaking an icy moon of Saturn and "
             "bombarding Venus with the pieces, or with hydrogen that reacts with carbon dioxide to give water and "
             "graphite, and giving the slow planet a day with a rotating mirror. Geoffrey Landis reviewed such schemes "
             "in 2011 and found them to demand immense energy or far advanced technology. Here they have been done: "
             "temperate basins hold lakes, fields and air."),
      model_brief=("A shallow basin with a small irregular lake (dark blue-green water sunk slightly into the ground, "
                   "never a second water plane over real water), reed fringes, two or three patches of low crops and "
                   "shrubs on terraced banks; the rest of the plot stays bare ochre ground."),
      icon_brief=("A small blue lake in a terraced ochre basin with green fields on its banks under a pale yellow "
                  "sky; blue, green, ochre. One subject; no text.")),
]

# The features' own models (r12-model-c, 2026-12-01, pass 2 = decision 21): name -> (folder, fScale); each feature has
# THREE layout varieties <name>.nif, <name>_v1.nif, <name>_v2.nif, written as FeatureVariety 0, 1, 2 of one art define
# (CvPlot::setFeatureType(eFeature, iVariety) - KP picks: LOOK_TILE in HzWorldwrightData.py and the plot's road). The files are staged in
# staging/KS/Assets/art/Terrain/Horizons/hz_ft_<body>/ (one shared texture per body); scene scripts
# art3d/scenes/hz_ft_<name>.py; notes _work/models_KS.md. A feature missing here keeps its stand-in (F model / scale,
# one variety); empty the table to go back to every stand-in.
own_models = {
    'THAW_FIELDS': ('hz_ft_mars', '1.0'),
    'LICHEN_FIELDS': ('hz_ft_mars', '1.0'),
    'ROOFED_VALES': ('hz_ft_moon', '1.0'),
    'LUNAR_HEATH': ('hz_ft_moon', '1.0'),
    'COOLING_CRUST': ('hz_ft_venus', '1.0'),
    'CARBON_SNOWFIELDS': ('hz_ft_venus', '1.0'),
    'TEMPERATE_BASINS': ('hz_ft_venus', '1.0'),
}
variety_suffixes = ['', '_v1', '_v2']
# The covers hide the road of their tile (the engine draws terrain, roads, then features), so the road is part of the cover's model:
# varieties 3.. show every shape of road (Venus 2026-12-24, art3d/scenes_v2/hz_ft_venus_roads.py; Mars and Moon 2026-12-25,
# hz_ft_soft_roads.py; HzWorldwright.py picks them). A cover taken out of road_covers has its three plain looks only.
ROAD_TABLE = os.path.join(HERE, 'venus_roads.tsv')
road_covers = ('THAW_FIELDS', 'LICHEN_FIELDS', 'ROOFED_VALES', 'LUNAR_HEATH', 'COOLING_CRUST', 'CARBON_SNOWFIELDS', 'TEMPERATE_BASINS')


def suffixes(f):
    if f['name'] not in road_covers:
        return variety_suffixes
    rows = [l.rstrip('\n').split('\t') for l in io.open(ROAD_TABLE, encoding='ascii')]
    out = [r[2].replace('-', '') for r in rows if r[0] == 'V']
    assert [int(r[1]) for r in rows if r[0] == 'V'] == list(range(len(out))) and out[:3] == variety_suffixes
    more = [r for r in rows if r[0] == 'P' and r[1] == 'hz_ft_' + f['name'].lower()]       # more plain looks of this cover alone
    assert [int(r[2]) for r in more] == list(range(len(out), len(out) + len(more)))
    return out + [r[3] for r in more]


def art_model(f):
    """([ModelFile per variety], fScale) of a feature's art define: its own models if staged, else the stand-in."""
    if f['name'] in own_models:
        folder, scale = own_models[f['name']]
        return (['Art/Terrain/Horizons/%s/hz_ft_%s%s.nif' % (folder, f['name'].lower(), s) for s in suffixes(f)],
                scale)
    return ([f['model']], f['scale'])


def own_model_file(path):
    return os.path.join(HERE, '..', 'Assets', *path.split('/'))

# =====================================================================================================================
# THE PROJECTS (iMaxGlobalInstances 1; cost by the rule; effects only from PRIMER 4.13's short list, and only effects
# that CvCityAI::AI_projectValue counts - c2cbuild14 CvCityAI.cpp 6312-6396: global happiness / health, commerce
# modifiers, world happiness / health, tech share; NOT the maintenance modifiers)
# =====================================================================================================================
EARTH = 'MAPCATEGORY_EARTH'
CIS = 'MAPCATEGORY_CISLUNAR'
SOL = 'MAPCATEGORY_SOLAR_SYSTEM'
MARTIAN = 'MAPCATEGORY_MARTIAN'
LUNAR = 'MAPCATEGORY_LUNAR'
VENUSIAN = 'MAPCATEGORY_VENUSIAN'


def P(**k):
    for x in ('happy', 'health', 'world_happy', 'world_health', 'maint'):
        k.setdefault(x, 0)
    k.setdefault('commerce', (0, 0, 0, 0))
    k.setdefault('anyone', None)
    return k


PROJECTS = [
    P(name='LIFE_DETECTION_SURVEY', title='Life Detection Survey', plan='G0', tech='TECH_HZ_PLANETARY_QUARANTINE',
      cats=[EARTH, CIS, SOL, LUNAR, MARTIAN], happy=1,
      pedia=("Before a world is changed, it is searched. In 1964 the Committee on Space Research, COSPAR, resolved in "
             "its Resolution 26 that Mars must not be biologically contaminated until the search for life there had "
             "been satisfactorily carried out. In 1976 the two Viking landers ran four kinds of biology experiment on "
             "Martian soil; most scientists put their signals down to soil chemistry, and the question stayed open. "
             "The Life Detection Survey settles it for every world of the inner system before the first mirror is "
             "turned: one agreed search by every means of the age, its findings open to all. Only then may the "
             "planet-wide works on Mars, the Moon and Venus begin."),
      strategy=("Opens the terraforming of Mars, the Moon and Venus for every civilization: no stage of the planet-wide "
                "greening starts before someone has completed it."),
      icon_brief=("A small lander's robot arm lifting a scoop of red soil into an open sample port, a sealed test "
                  "chamber beside it; rust red, white, steel. No text."),
      splash_brief=("A clean-room laboratory on a Martian base: scientists in white suits behind glass watch a row of "
                    "sealed sample chambers fed by a robot arm, screens show grains of red soil magnified; through a "
                    "window the dusty pink plain and a parked rover. Sober, clinical light, white and rust.")),
    P(name='GRAND_SURVEY_INNER_PLANETS', title='Grand Survey of the Inner Planets', plan='S0',
      tech='TECH_HZ_COMPARATIVE_PLANETOLOGY', cats=[EARTH], commerce=(0, 3, 0, 0),
      pedia=("Comparative planetology, a name George Gamow gave to the idea that a planet is understood only beside "
             "others, became a working science with the first probes. Mariner 2 passed Venus on 14 December 1962 and "
             "found an extremely hot surface under cool clouds; Mariner 9 became the first spacecraft to orbit another "
             "planet when it reached Mars on 14 November 1971 and mapped most of its surface; the Viking landers of 1976 "
             "tested Martian soil, and Pioneer Venus entered orbit round Venus on 4 December 1978. The Grand Survey "
             "joins such missions into one programme that compares the inner worlds and shows how far each would have "
             "to change."),
      strategy=("A research bonus in every city of its owner; it starts nothing on the map by itself."),
      icon_brief=("Three small planet discs side by side, rust Mars, grey Moon and yellow-white Venus, with a thin probe "
                  "trajectory looping past them; dark blue ground. No text."),
      splash_brief=("A mission control hall of the late twentieth century: wall screens show Venus in ultraviolet, a "
                    "global mosaic of Mars and the cratered Moon side by side, engineers at consoles comparing charts; "
                    "warm lamp light, period computers, no logos.")),
    P(name='DARK_POLAR_CAPS', title='Darkening the Polar Caps', plan='A0 (decision 15)',
      tech='TECH_HZ_ALBEDO_MODIFICATION', cats=[EARTH], commerce=(0, 2, 0, 0),
      pedia=("In 1973 Carl Sagan's short note Planetary Engineering on Mars in the journal Icarus put a number on a "
             "startling idea: some one to ten billion tonnes of dark, low-albedo material, carried to the permanent "
             "polar caps over the course of a century, might turn Mars towards much more Earth-like conditions, and a "
             "dark plant growing on the polar snows might do the same. In the same year Joseph Burns and Martin Harwit "
             "published their own paper on a more habitable Mars. This study takes the numbers seriously: models of "
             "the caps, the dust and the sunlight, the groundwork that any later engineering on Mars would need."),
      strategy=("A research bonus for its owner. Once the thaw of Mars begins, the study makes it a little faster."),
      icon_brief=("A white polar ice cap seen from above with a dark smudge of dust spreading over part of it, a "
                  "slide-rule style chart line beside it; white, charcoal, rust. No text."),
      splash_brief=("A planetary science office of the 1970s: a large globe of Mars with its white polar cap, a scientist "
                    "at a blackboard of energy-balance sums, punched-card printouts and a slide projector showing a "
                    "Mariner 9 photograph of the south polar cap; warm lamp light, period furniture, no logos.")),
    P(name='COMING_MARTIAN_SPRING', title='The Coming Martian Spring', plan='P1', tech='TECH_HZ_SOLAR_GEOENGINEERING',
      cats=[EARTH, MARTIAN, SOL], anyone='PROJECT_HZ_LIFE_DETECTION_SURVEY', health=1,
      pedia=("The name comes from a 1973 paper by Joseph Burns and Martin Harwit in Icarus, Towards a More Habitable "
             "Mars - or - The Coming Martian Spring, written in the year of Carl Sagan's Planetary Engineering on "
             "Mars. Later work priced the push: in 1993 Robert Zubrin and Christopher McKay estimated the energy needed "
             "to turn the carbon dioxide of the south polar cap into air with orbital mirrors or with factory gases, and "
             "in 2005 Margarita Marinova, McKay and Hirofumi Hashimoto measured which fluorine gases warm Mars best. "
             "The project joins mirrors, gases and darkened ice into one programme. Once it stands, thaw fields spread "
             "over Mars plot by plot."),
      strategy=("Starts the thaw of Mars once the Life Detection Survey exists: bare Martian ground turns into Thaw "
                "Fields, first around cities with warming works."),
      icon_brief=("A huge thin orbital mirror catching sunlight and turning a beam onto the white polar cap of a red "
                  "planet; gold, rust, white on black. No text."),
      splash_brief=("Mars seen from orbit at dawn: a fleet of vast, gossamer mirrors in a ring beyond the planet focus "
                    "light on the south polar cap, which steams into a thin haze; in the foreground a factory on Phobos "
                    "sends canisters down. Deep space black, rust, gold light.")),
    P(name='ECOPOIESIS_TRIALS', title='The Ecopoiesis Trials', plan='P2', tech='TECH_HZ_SOIL_GENESIS',
      cats=[EARTH, MARTIAN, SOL], anyone='PROJECT_HZ_COMING_MARTIAN_SPRING', health=1, world_health=1,
      pedia=("Ecopoiesis, the fabrication of a sustainable ecosystem on a lifeless planet, was named by the "
             "biophysicist Robert Haynes in 1990. Christopher McKay had published On Terraforming Mars as early as 1982, "
             "and James Graham's study of 2004 in Astrobiology set out an order of succession: polar desert first, then "
             "tundra, then forest. In 2014 NASA's Innovative Advanced Concepts programme funded a Mars Ecopoiesis Test "
             "Bed, a small sealed capsule meant to carry Earth organisms into Martian soil. The trials release chosen "
             "microbes, algae and lichens on the thawed ground and follow them for years. From then on lichen fields "
             "spread over the thaw."),
      strategy=("Starts the second stage on Mars: Thaw Fields turn into Lichen Fields, which give food and health."),
      icon_brief=("A small transparent capsule half buried in red soil with a green film of algae growing inside; "
                  "rust, green, glass. No text."),
      splash_brief=("A wide thawed Martian valley under a pink sky: rows of small transparent test domes reach into "
                    "the distance, the nearest ones green inside, technicians in light suits read sensors on a rover; "
                    "frost in the shadows. Rust red, pale green, pink.")),
    P(name='LUNAR_WORLDHOUSE', title='The Lunar Worldhouse', plan='P3', tech='TECH_PARATERRAFORMING',
      cats=[EARTH, LUNAR, CIS], anyone='PROJECT_HZ_LIFE_DETECTION_SURVEY', happy=1,
      pedia=("Richard Taylor's worldhouse, set out in the Journal of the British Interplanetary Society in 1992, is "
             "terraforming under a roof: a transparent roof held a kilometre or more above the ground by towers and "
             "cables, filled beneath with breathable air, until the enclosure covers most of a world's usable ground. "
             "The Moon is among the worlds proposed for such paraterraforming. The project "
             "builds the first roofs over lunar valleys and crater floors and the industry that keeps adding them. "
             "Roofed vales then spread across the Moon, first near the cities that make soil and grow food under "
             "glass."),
      strategy=("Starts the first stage on the Moon once the Life Detection Survey exists: bare lunar ground turns into "
                "Roofed Vales."),
      icon_brief=("A long glass roof on slender towers spanning a grey crater, green inside, the Earth above; grey, "
                  "glass blue, green. No text."),
      splash_brief=("A lunar valley seen from a ridge: a glass roof kilometres long, carried on tall masts with "
                    "fan cables, closes over the valley floor, where lights, fields and lakes shine under it; outside the "
                    "roof the grey regolith and black sky with the Earth. Grey, black, warm interior light.")),
    P(name='SKY_FOR_THE_MOON', title='A Sky for the Moon', plan='P4', tech='TECH_HZ_ARTIFICIAL_LUNAR_ATMOSPHERE',
      cats=[EARTH, LUNAR, CIS], anyone='PROJECT_HZ_LUNAR_WORLDHOUSE', happy=1, world_happy=1,
      pedia=("In 1974 Richard Vondrak argued in Nature that the lunar vacuum is a fragile state that human activity "
             "could change: every Apollo landing had briefly doubled the Moon's thin atmosphere. A release of about a "
             "billion tonnes of gas, he reckoned, would be ionized only at its outer fringe and would persist for "
             "centuries; an atmosphere as dense as the Earth's he thought impractical. The project goes for the "
             "thinner sky his figures allow, fed with volatiles brought in from the outer system and with oxygen "
             "freed from lunar rock. Under it, lunar heath spreads across the roofed vales."),
      strategy=("Starts the second stage on the Moon: Roofed Vales turn into Lunar Heath, which gives food and "
                "health."),
      icon_brief=("The Moon's grey limb seen from orbit with a thin pale blue band of air hugging the horizon; grey, "
                  "pale blue, black. No text."),
      splash_brief=("A lunar plain at sunrise under a faint blue sky for the first time: gas plants on the horizon "
                    "vent white plumes, settlers without helmets inside a roofed vale look up through its open panels; "
                    "the Earth hangs in a sky that is no longer black.")),
    P(name='GREAT_FREEZE_OUT', title='The Great Freeze-Out', plan='P5', tech='TECH_HZ_ATMOSPHERIC_FREEZE_OUT',
      cats=[EARTH, VENUSIAN, SOL], anyone='PROJECT_HZ_LIFE_DETECTION_SURVEY', health=1, maint=-5,
      pedia=("Paul Birch's Terraforming Venus Quickly, published in 1991, is the boldest of the plans for Venus. A shade "
             "at the inner Lagrange point darkens the planet; its atmosphere cools past the critical point of carbon "
             "dioxide and then below the triple point, near minus 57 degrees Celsius, and falls as snow. The dry ice "
             "is buried under insulating rock or shipped away, and a nitrogen sky of about three and a half bar "
             "remains. The Great Freeze-Out is that phase of the work: heat pipes, insulation and the trains that "
             "carry the frost away. Carbon snowfields spread over the cooled crust of Venus."),
      strategy=("Starts the second stage on Venus once the shade has cooled it: Cooling Crust turns into Carbon "
                "Snowfields, rich in production."),
      icon_brief=("A dark planet under a slatted shade with white frost spreading across its surface; black, white, "
                  "amber. No text."),
      splash_brief=("The surface of Venus under a dim shaded sky: white drifts of carbon dioxide snow cover the basalt "
                    "plain, giant machines cut blocks of dry ice and load them onto a long freight train running to a "
                    "burial pit; heat-pipe towers on the horizon. White, charcoal, dim amber.")),
]

# =====================================================================================================================
# THE HAND BUILDS (live FeatureChange tag; the placeholder improvement is never placed, CvPlot.cpp 11335-11341)
# =====================================================================================================================
BUILDS = [
    dict(name='THAW_GROUND', title='Thaw Ground', impr_title='Thaw Works', plan='H1', tech='TECH_HZ_SOLID_STATE_GREENHOUSE', time=1500, cost=30,
         feature='FEATURE_HZ_THAW_FIELDS', impr='IMPROVEMENT_HZ_THAW_WORKS', terrains=MARS6, needs_feature=None,
         hotkey=None, units=['UNIT_MARTIAN_WORKER'],  # review r12-rev-m: no hot key (Alt+Ctrl+H = the History screen, Alt+Ctrl+O = BUG options)
         help=('Lays a blanket of silica aerogel over one Martian plot and turns it into Thaw Fields. It replaces '
               'whatever already grows there: on Lichen Fields it sets the plot back a stage.')),
    dict(name='SOW_LICHEN', title='Sow Lichen', impr_title='Lichen Sowing', plan='H2', tech='TECH_HZ_SOIL_GENESIS', time=2000, cost=30,
         feature='FEATURE_HZ_LICHEN_FIELDS', impr='IMPROVEMENT_HZ_LICHEN_SOWING', terrains=[],
         needs_feature='FEATURE_HZ_THAW_FIELDS', hotkey=None, units=['UNIT_MARTIAN_WORKER'],
         help=('Seeds hardy microbes, algae and lichens on a plot of Thaw Fields and turns it into Lichen Fields.')),
    dict(name='ROOF_A_VALE', title='Roof a Vale', impr_title='Vale Roofing', plan='H3', tech='TECH_PARATERRAFORMING', time=2000, cost=30,
         feature='FEATURE_HZ_ROOFED_VALES', impr='IMPROVEMENT_HZ_VALE_ROOFING', terrains=MOON5, needs_feature=None,
         hotkey=None, units=['UNIT_LUNAR_WORKER', 'UNIT_HZ_TELEROBOTIC_ROVER'],
         help=('Closes one lunar plot under a glass roof and turns it into Roofed Vales. It replaces whatever already '
               'grows there: on Lunar Heath it sets the plot back a stage.')),
]
PLACEHOLDER_ART = 'ART_DEF_IMPROVEMENT_TERRAFORM_GRASS'     # the live placeholder art of IMPROVEMENT_TERRAFORM_MARS
UNIT_MERGES = ['UNIT_MARTIAN_WORKER', 'UNIT_LUNAR_WORKER', 'UNIT_HZ_TELEROBOTIC_ROVER']

# =====================================================================================================================
# THE PROCESS FOR KP (HzWorldwright.py): every row of process_for_KP.tsv comes from here
# =====================================================================================================================
G0 = 'PROJECT_HZ_LIFE_DETECTION_SURVEY'
CHANGES = [
    ('V2_2026-12-01', 'second pass: columns unchanged; NEW rows global RATE_FROM_PLOTS and N_COUNT, stage TARGET_TURNS '
                      'and MIN_MILLI; stage BASE_MILLI is now a Giant reference only; NEW accelerator M1 +25 '
                      'PROJECT_HZ_DARK_POLAR_CAPS; global ACCUMULATE stores N under a second key KS_TERRAFORM_N',
     'rows of kind "change" carry no rule; skip them'),
]
PROCESS_GLOBAL = [
    ('RUN', 'once per game turn from onBeginGameTurn, after every player\'s turn of the previous round; never from a '
            'unit or build event', ''),
    ('SPEED', 'rate per turn = base_milli x min(CAP, 100 + sum of active bonus percents) / 100 x 600 / '
              'GC.getGameSpeedInfo(GAME.getGameSpeedType()).getSpeedPercent(), integer arithmetic (floor) in '
              'thousandths of a plot', 'Snail 600 = the base (live CIV4GameSpeedInfo.xml); Normal 100 = 6 x; '
                                      'Eternity 1000 = 0.6 x'),
    ('CAP', '250', 'the multiplier cap in percent (x 2.5)'),
    ('RATE_FROM_PLOTS', 'base_milli of a stage (used in row SPEED) = max(MIN_MILLI of the stage, 1000 x N // TARGET_TURNS '
                        'of the stage); N = the count of row N_COUNT. BASE_MILLI rows are the Giant '
                        'reference values only (what this rule gives for about 75 / 80 / 65 plots) and are NOT used',
     'second pass (decision of 2026-12-01 evening): the pace no longer depends on the map size'),
    ('N_COUNT', 'N = the number of body plots whose terrain is in the stage\'s FROM_TERRAINS, that are not city plots, '
                'and whose feature is NONE or one of the body\'s own stage features - counted once, on the turn the '
                'stage first becomes active, in the running game; then fixed', 'state: SdToolKit.sdSetGlobal('
                '"Horizons", "KS_TERRAFORM_N", {stage id: N}) - a key of its own beside KS_TERRAFORM; a stage active '
                'without a stored N (an older state) counts N at once'),
    ('ACCUMULATE', 'per (body, stage) an integer accumulator acc (thousandths): acc += rate each turn while the stage '
                   'is active; then while acc >= 1000 and a candidate exists and the turn budget allows: convert one '
                   'plot, acc -= 1000', 'state in SdToolKit.sdSetGlobal("Horizons", "KS_TERRAFORM", {stage id: acc}) '
                                        'and the N of row N_COUNT under "KS_TERRAFORM_N"; activity is re-derived every '
                                        'turn'),
    ('ACC_LIMIT', 'acc = min(acc, 3000 + 2 x rate) after the conversions; with NO candidate left: acc = min(acc, 1000)',
     'no banking: a stage that waits for plots does not burst later'),
    ('BUDGET', 'at most 40 feature changes and 15 terrain changes per game turn over all bodies (round-12 budget 50 / '
               '20, ENGINE_MAP_EARTHAI 1.6); what is left over stays in the accumulators', ''),
    ('ORDER_OF_WORK', 'bodies Mars, Moon, Venus; inside a body the LATER stage first (3, 2, 1) and the housekeeping '
                      '(row HOUSEKEEP) before stage 1; a plot changed this turn is not touched again this turn',
     'so a plot advances at most one stage per turn'),
    ('ACTIVE_STAGE', 'a stage is active when its trigger row holds; triggers read lasting game counts only '
                     '(CyGame.getProjectCreatedCount, CyGame.getBuildingCreatedCount for world wonders), so a stage '
                     'once started never stops, even if a wonder is lost later', ''),
    ('EXISTS', '"any <building>" = at least one alive team has it: sum over alive teams of '
               'CyTeam.getBuildingCount(iBuilding) > 0 (c2cbuild14 CvTeam::changeBuildingCount, kept by '
               'CvCity::handleBuildingCounts); "WW <building> built" = CyGame.getBuildingCreatedCount(iBuilding) > 0; '
               '"project built" = CyGame.getProjectCreatedCount(iProject) > 0; "tech known" = any alive team '
               'isHasTech', 'every bonus counts once, however many copies exist'),
    ('BODY_PLOTS', 'a plot belongs to a body when its terrain is in the body\'s ALL_TERRAINS row; the list is built '
                   'once per session by one pass over the map (the HzCrescendo._marsPlots pattern) and rebuilt when the '
                   'map size changes', 'Giant (164 x 164) = 26,896 plots; one pass is cheap (round 8: 21,600 plots '
                                       'in about 0.05 s)'),
    ('BODY_CITIES', 'a city is on a body when its plot\'s terrain is in the body\'s ALL_TERRAINS row (any owner)', ''),
    ('DISTANCE', 'step distance d = max(|dx|, |dy|) (the Sol map does not wrap)', ''),
    ('RING_ORDER', 'candidates sorted by the key (tier, d, plot index): tier 0 = d <= 3 from a SEED city of this '
                   'stage (d to the nearest seed city); tier 1 = d <= 3 from any city on the body (d to the nearest such '
                   'city); tier 2 = every other candidate (d = 0); plot index = y x width + x. No random numbers.',
     'the cities that invested see their land change first; deterministic for the bench'),
    ('CANDIDATE_BASE', 'every candidate: on the body, terrain in the stage\'s FROM_TERRAINS, not a city plot, and its '
                       'feature exactly the stage\'s FROM_FEATURE (NONE = no feature at all; this alone keeps natural '
                       'wonders, craters, asteroids and any other feature out)', 'never call CyPlot.canHaveFeature: it '
                                                                                  'refuses every plot with an '
                                                                                  'improvement or a round-10 layer '
                                                                                  'that does not list the feature '
                                                                                  '(CvPlot.cpp 5480-5495) - i.e. all '
                                                                                  'worked land'),
    ('PLACE', 'a feature stage: plot.setFeatureType(iNew, 0)', 'setFeatureType checks nothing (CvPlot.cpp 7085 ff.); '
                                                              'replacing feature A by B keeps every improvement and '
                                                              'layer (7208-7220 run only when the plot ends with NO '
                                                              'feature)'),
    ('SWITCH', 'a terrain stage (M3, L3): plot.setFeatureType(-1, 0) FIRST, then plot.setTerrainType(iGreen, True, '
               'True)', 'removing the stage feature first keeps the plot from carrying a stage feature on green '
                        'ground; the improvement and layers stay (setTerrainType re-tests nothing, CvPlot.cpp 7021-7067); '
                        'the plot yields 1/0/2 before and after (Lichen Fields / Lunar Heath = Green Mars / Green Moon)'),
    ('HOUSEKEEP', 'each turn, before stage 1 of Mars / the Moon: a body plot whose terrain is the GREEN terrain and '
                  'whose feature is one of the body\'s stage features (a hand Terraform build turned it green under '
                  'the feature) loses the feature: plot.setFeatureType(-1, 0); counts against the feature budget',
     'the stage features are not valid on green terrain (their TerrainBooleans); a green plot is never a candidate'),
    ('MESSAGE', 'when a stage becomes active for the first time: one interface message to every human player (text '
                'key of the KX / KP batch); nothing per plot', 'optional, KP decides'),
    ('AI', 'nothing: AI players receive the yields like the player; no AI worker job is added', 'plan R4'),
]

BODIES = [
    # body, stage-able terrains of stage 1, all terrains of the body, green terrain, Giant counts
    ('Mars', MARS6, MARS6 + [MARS_ICE, GREEN_MARS], GREEN_MARS,
     'Giant = 164x164 since 2026-11-17 (emulated, count_bodies.py): 97 plots = 16 ice cap + 81 others (Plains 26, Barren 23, Rocky 11, '
     'Permafrost 11, Desert 6, Dunes 4); minus city plots and the round-6 wonders Olympus Mons / Valles Marineris if '
     'placed there: about 75 stage plots'),
    ('Moon', MOON5, MOON5 + [GREEN_MOON], GREEN_MOON,
     'Giant: 89 plots (Regolith 31, Mare 22, Highland 18, Rille 11, Dome 7); up to 5 crater features and the '
     'wonders Tycho / Shackleton are not featureless: about 80 stage plots'),
    ('Venus', VENUS3, VENUS3, '', 'Giant: 69 plots (Venus 28, Lowlands 21, Highlands 20 by the 40/30/30 quota); minus '
                                  'Maxwell Montes and city plots: about 65 stage plots'),
]

STAGES = [
    # id, body, from_feature, to (feature or terrain), base_milli, trigger, seeds, extra rule
    ('M1', 'Mars', 'NONE', 'FEATURE_HZ_THAW_FIELDS', 1000,
     'project %s built AND project PROJECT_HZ_COMING_MARTIAN_SPRING built' % G0,
     ['BUILDING_MARTIAN_ALBEDO_REDUCTION', 'BUILDING_MARTIAN_CFC_GENERATOR', 'BUILDING_MARTIAN_CO2_SUBLIMATION',
      'BUILDING_MARTIAN_ORBITAL_MIRROR_ARRAY', 'BUILDING_MARTIAN_AMMONIA_BOMBARDMENT'], ''),
    ('M2', 'Mars', 'FEATURE_HZ_THAW_FIELDS', 'FEATURE_HZ_LICHEN_FIELDS', 500,
     'project PROJECT_HZ_ECOPOIESIS_TRIALS built (it needs the Coming Martian Spring, which needs the survey)',
     ['BUILDING_MARTIAN_ECOPOIESIS_REACTOR', 'BUILDING_MARTIAN_ALGAE_DESIGNER', 'BUILDING_FB4_MARTIAN_MICROBIOME_VATS'],
     ''),
    ('M3', 'Mars', 'FEATURE_HZ_LICHEN_FIELDS', GREEN_MARS, 333,
     'WW BUILDING_TERRAFORMED_MARS built OR project PROJECT_HZ_DG_FIRST_SOWING built (by any team)',
     ['BUILDING_MARTIAN_BIOTIC_SEA', 'BUILDING_MARTIAN_ECOSYSTEM', 'BUILDING_HZ_HELLAS_LAKE_DISTRICT',
      'BUILDING_EFFECT_TERRAFORMED_MARS'], 'SKIP_BONUS, SKIP_IMPROVEMENT (terrain switch)'),
    ('L1', 'Moon', 'NONE', 'FEATURE_HZ_ROOFED_VALES', 1000,
     'project %s built AND project PROJECT_HZ_LUNAR_WORLDHOUSE built' % G0,
     ['BUILDING_LUNAR_SOIL_GENERATOR', 'BUILDING_LUNAR_GREENHOUSE_COMPLEX'], ''),
    ('L2', 'Moon', 'FEATURE_HZ_ROOFED_VALES', 'FEATURE_HZ_LUNAR_HEATH', 500,
     'project PROJECT_HZ_SKY_FOR_THE_MOON built',
     ['BUILDING_LUNAR_COMETARY_BOMBARDMENT', 'BUILDING_HZ_MINI_MAGNETOSPHERE_CANOPY'], ''),
    ('L3', 'Moon', 'FEATURE_HZ_LUNAR_HEATH', GREEN_MOON, 333,
     'WW BUILDING_TERRAFORMED_LUNA built OR project PROJECT_HZ_DG_FIRST_SOWING built (by any team)',
     ['BUILDING_EFFECT_TERRAFORMED_LUNA', 'BUILDING_LUNAR_SOIL_GENERATOR'],
     'SKIP_BONUS, SKIP_IMPROVEMENT, SKIP_RILLE_MARE (terrain switch)'),
    ('V1', 'Venus', 'NONE', 'FEATURE_HZ_COOLING_CRUST', 1000,
     'project %s built AND WW BUILDING_HZ_VENUS_SUNSHADE built (no project of its own)' % G0,
     ['BUILDING_HZ_VENUS_SUNSHADE', 'BUILDING_VENUS_BIOTIC_ATMOSPHERE'], ''),
    ('V2', 'Venus', 'FEATURE_HZ_COOLING_CRUST', 'FEATURE_HZ_CARBON_SNOWFIELDS', 500,
     'project PROJECT_HZ_GREAT_FREEZE_OUT built AND stage V1 active',
     ['BUILDING_VENUS_CO2_REMOVAL', 'BUILDING_VENUS_CALCIUM_CARBONATE_STRUCTURES'], ''),
    ('V3', 'Venus', 'FEATURE_HZ_CARBON_SNOWFIELDS', 'FEATURE_HZ_TEMPERATE_BASINS', 333,
     'WW BUILDING_TERRAFORMED_VENUS built AND stage V2 active',
     ['BUILDING_VENUS_HYDROGEN_BOMBARDMENT', 'BUILDING_VENUS_OXYGEN_GENERATOR', 'BUILDING_EFFECT_TERRAFORMED_VENUS'],
     'the end of the Venus line: Venus keeps its terrains for ever (the live Venus Spin Works needs them)'),
]

# stage -> (TARGET_TURNS: Snail turns for the whole body at base rate, MIN_MILLI: the least base rate = 1 plot per N turns)
TARGETS = {'M1': (75, 100), 'M2': (150, 50), 'M3': (225, 33),
           'L1': (80, 100), 'L2': (160, 50), 'L3': (240, 33),
           'V1': (65, 100), 'V2': (130, 50), 'V3': (195, 33)}

# (stage, kind, [Types] (any one of them is enough), bonus percent)
ACCELERATORS = [
    ('M1', 'WW built', ['BUILDING_HZ_MARTIAN_POLAR_MIRROR'], 50),
    ('M1', 'WW built', ['BUILDING_HZ_SUPER_GREENHOUSE_WORKS'], 50),
    ('M1', 'tech known', ['TECH_HZ_SUPER_GREENHOUSE_GASES'], 50),
    ('M1', 'project built', ['PROJECT_HZ_DARK_POLAR_CAPS'], 25),
    ('M1', 'WW built / project built', ['BUILDING_HZ_MARTIAN_MAGNETIC_SHIELD', 'PROJECT_HZ_DG_L1_SHIELD'], 25),
    ('M2', 'project built / WW built', ['PROJECT_HZ_DG_ICE_CONVOYS', 'BUILDING_HZ_SNOW_LINE_AQUEDUCT'], 50),
    ('M2', 'any building', ['BUILDING_MARTIAN_ECOPOIESIS_REACTOR'], 50),
    ('M2', 'any building', ['BUILDING_FB4_PERCHLORATE_REMEDIATION_WORKS',
                            'BUILDING_HZ_PERCHLORATE_BIOREMEDIATION_PLANT'], 50),
    ('M3', 'WW built', ['BUILDING_HZ_HELLAS_LAKE_DISTRICT'], 50),
    ('M3', 'any building', ['BUILDING_MARTIAN_BIOTIC_SEA'], 50),
    ('M3', 'any building', ['BUILDING_MARTIAN_ECOSYSTEM'], 50),
    ('L1', 'any building', ['BUILDING_LUNAR_SOIL_GENERATOR'], 50),
    ('L1', 'any building', ['BUILDING_LUNAR_GREENHOUSE_COMPLEX'], 50),
    ('L1', 'any building', ['BUILDING_HZ_MINI_MAGNETOSPHERE_CANOPY'], 25),
    ('L2', 'project built', ['PROJECT_HZ_DG_ICE_CONVOYS'], 50),
    ('L2', 'any building', ['BUILDING_LUNAR_COMETARY_BOMBARDMENT'], 50),
    ('L3', 'any building', ['BUILDING_SELENE_TERRAFORMING_DIRECTORATE'], 50),
    ('V1', 'any building', ['BUILDING_HZ_VENUS_SHADE_DIRECTORATE'], 50),
    ('V1', 'any building', ['BUILDING_VENUS_BIOTIC_ATMOSPHERE'], 25),
    ('V2', 'any building', ['BUILDING_VENUS_CO2_REMOVAL'], 50),
    ('V2', 'any building', ['BUILDING_VENUS_CALCIUM_CARBONATE_STRUCTURES'], 50),
    ('V3', 'WW built', ['BUILDING_ARTIFICIAL_VENUS_ROTATION'], 50),
    ('V3', 'any building', ['BUILDING_VENUS_HYDROGEN_BOMBARDMENT'], 50),
    ('V3', 'any building', ['BUILDING_VENUS_OXYGEN_GENERATOR'], 50),
]

SKIPS = [
    ('SKIP_CITY', 'all', 'a city plot is never a candidate (a city founded on a stage plot clears the feature itself: '
                         'iPopDestroys 1, CvCity.cpp 325-329)'),
    ('SKIP_FEATURE', 'all', 'stage 1 needs a plot with NO feature; stages 2-3 need exactly the previous stage\'s '
                            'feature: natural wonders (FEATURE_PLATY_*), lunar craters, asteroids and any other '
                            'feature are never touched'),
    ('SKIP_ICE', 'Mars', 'TERRAIN_MARTIAN_ICE (the polar caps) is not in any FROM_TERRAINS row; the caps stay ice'),
    ('SKIP_GREEN', 'Mars, Moon', 'a plot already GREEN (hand Terraform build) is never a candidate; see HOUSEKEEP'),
    ('SKIP_BONUS', 'M3, L3', 'a plot with a bonus whose TerrainBooleans do not list the green terrain keeps its terrain '
                             '(and its stage-2 feature): gc.getBonusInfo(b).isTerrain(iGreen) == False. Today that is '
                             'EVERY bonus that can stand on Mars or the Moon (7 live bonuses list Martian or lunar '
                             'terrains, none a green one: Bauxite / Iron / Titanium Ore, Carbon Dioxide Ice, Helium 3, '
                             'Extraterrestrial Microbes, Martian Blueberries)'),
    ('SKIP_IMPROVEMENT', 'M3, L3', 'a plot whose primary improvement or any complementary layer '
                                   '(plot.getImprovementInLayer(1..)) is not valid on the green terrain keeps its terrain: '
                                   'gc.getImprovementInfo(i).getTerrainMakesValid(iGreen) == False AND the improvement '
                                   'is not valid through hills / fresh water / river side / a feature. Today: '
                                   'IMPROVEMENT_HZ_RODWELL (Martian Ice, Permafrost) and IMPROVEMENT_HZ_REGOLITH_BRICKWORKS '
                                   '(Martian Desert, Dunes); every other live Martian / lunar improvement and layer lists '
                                   'the green terrain (chk_impr.py)'),
    ('SKIP_RILLE_MARE', 'L3', 'a TERRAIN_LUNAR_RILLE (or _MARE) plot keeps its terrain if it is the LAST plot of that '
                              'terrain owned by a lunar city\'s team inside that city\'s work radius '
                              '(city.getCityIndexPlot(i), i < city.getNumCityPlots()) for any lunar city; the live '
                              'BUILDING_HZ_LUNAR_ARK needs Rille and BUILDING_HZ_TRANQUILLITY_HELIUM_WORKS needs Mare in '
                              'the radius to be built (CvCity::isValidTerrainForBuildings, construction-only)'),
    ('SKIP_VENUS_TERRAIN', 'Venus', 'no terrain of Venus is ever changed (BUILDING_HZ_VENUS_SPIN_WORKS needs one); V3 is '
                                    'a feature'),
]


# =====================================================================================================================
# writers
# =====================================================================================================================
def ftype(f):
    return 'FEATURE_HZ_' + f['name']


def fart(f):
    return 'ART_DEF_FEATURE_HZ_' + f['name']


def fbutton(f):
    return 'Art/Interface/Buttons/Horizons/hz_feat_%s.dds' % f['name'].lower()


def ptype(p):
    return 'PROJECT_HZ_' + p['name']


def pcost(p):
    return 8 * REG[cost_col(p['tech'])]


def trim(v):
    v = list(v)
    while v and v[-1] == 0:
        v.pop()
    return v


def features_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch KS (round 12 "Worldwright"): the stage features of the terraforming of Mars, '
         'the Moon and Venus. Placed only by HzWorldwright.py (batch KP) and by three hand builds: iAppearance -1 (never '
         'at map generation or start sweetening), iGrowth 0, no bNoImprovement (every improvement stays valid), no '
         'bNoCity (a city may be founded on them; iPopDestroys 1 clears the feature then), no _PLATY_ (not a natural '
         'wonder), movement and defence neutral; iGrowth and iDisappearance keep their default 0 (not written: '
         'the round-6 validator refuses the tags on any feature). Generated by _work/gen_ks.py - do not edit by hand. -->',
         '<Civ4FeatureInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">', '\t<FeatureInfos>']
    for f in FEATURES:
        a = o.append
        a('\t\t<FeatureInfo>')
        a('\t\t\t<Type>%s</Type>' % ftype(f))
        a('\t\t\t<Description>TXT_KEY_%s</Description>' % ftype(f))
        a('\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % ftype(f))
        a('\t\t\t<ArtDefineTag>%s</ArtDefineTag>' % fart(f))
        a('\t\t\t<YieldChanges>')
        for y in f['yields']:
            a('\t\t\t\t<iYieldChange>%d</iYieldChange>' % y)
        a('\t\t\t</YieldChanges>')
        a('\t\t\t<iPopDestroys>1</iPopDestroys>')
        a('\t\t\t<iMovement>0</iMovement>')
        a('\t\t\t<iSeeThrough>0</iSeeThrough>')
        if f['health']:
            a('\t\t\t<iHealthPercent>%d</iHealthPercent>' % f['health'])
        a('\t\t\t<iDefense>0</iDefense>')
        a('\t\t\t<iAppearance>-1</iAppearance>')
        a('\t\t\t<TerrainBooleans>')
        for t in f['terrains']:
            a('\t\t\t\t<TerrainBoolean>')
            a('\t\t\t\t\t<TerrainType>%s</TerrainType>' % t)
            a('\t\t\t\t\t<bTerrain>1</bTerrain>')
            a('\t\t\t\t</TerrainBoolean>')
        a('\t\t\t</TerrainBooleans>')
        a('\t\t</FeatureInfo>')
    o += ['\t</FeatureInfos>', '</Civ4FeatureInfos>']
    return '\n'.join(o) + '\n'


def artdefines_file():
    o = ['<?xml version="1.0" encoding="iso-8859-1"?>',
         '<!-- Horizons round 12 (Worldwright), batch KS: art defines of the stage features. GENERATED by '
         'HorizonsDev/staging/KS/_work/gen_ks.py - do not edit. Header and element order as in '
         'Assets/XML/Art/CIV4ArtDefines_Feature.xml (XSD-validated). ModelFile: the feature\'s own static models '
         '(Art/Terrain/Horizons/hz_ft_<body>/, staged in KS/Assets/art, fScale 1; three FeatureVariety entries = three '
         'layouts, chosen by the variety index Python passes to setFeatureType, and then one for every '
         'shape of road, staging/KS/_work/venus_roads.tsv) where own_models names them, else a '
         'STAND-IN live model of the game (art_KS.tsv requests the real one; the picture session judges). An art define is '
         'required: CvPlot::setFeatureType reads getArtInfo()->getNumVarieties() (CvPlot.cpp 7094-7097). -->',
         '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<FeatureArtInfos>']
    for f in FEATURES:
        a = o.append
        a('\t\t<FeatureArtInfo>')
        a('\t\t\t<Type>%s</Type>' % fart(f))
        a('\t\t\t<bAnimated>0</bAnimated>')
        a('\t\t\t<bRiverArt>0</bRiverArt>')
        a('\t\t\t<TileArtType>TILE_ART_TYPE_NONE</TileArtType>')
        a('\t\t\t<LightType>LIGHT_TYPE_SUN</LightType>')
        a('\t\t\t<fScale>%s</fScale>' % art_model(f)[1])
        a('\t\t\t<fInterfaceScale>1.0</fInterfaceScale>')
        a('\t\t\t<Button>%s</Button>' % fbutton(f))
        for model in art_model(f)[0]:          # one FeatureVariety per layout (index = the variety Python passes)
            a('\t\t\t<FeatureVariety>')
            a('\t\t\t\t<FeatureArtPieces>')
            a('\t\t\t\t\t<FeatureArtPiece>')
            a('\t\t\t\t\t\t<ModelFile>%s</ModelFile>' % model)
            a('\t\t\t\t\t\t<Connections />')
            a('\t\t\t\t\t</FeatureArtPiece>')
            a('\t\t\t\t</FeatureArtPieces>')
            a('\t\t\t\t<FeatureDummyNodes />')
            a('\t\t\t\t<bGenerateRotations>0</bGenerateRotations>')
            a('\t\t\t\t<VarietyButton>%s</VarietyButton>' % fbutton(f))
            a('\t\t\t</FeatureVariety>')
        a('\t\t</FeatureArtInfo>')
    o += ['\t</FeatureArtInfos>', '</Civ4ArtDefines>']
    return '\n'.join(o) + '\n'


def project_xml(p):
    t = ptype(p)
    o = []
    a = o.append
    a('\t\t<ProjectInfo>')
    a('\t\t\t<Type>%s</Type>' % t)
    a('\t\t\t<Description>TXT_KEY_%s</Description>' % t)
    a('\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t)
    a('\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t)
    a('\t\t\t<MapCategoryTypes>')
    for c in p['cats']:
        a('\t\t\t\t<MapCategoryType>%s</MapCategoryType>' % c)
    a('\t\t\t</MapCategoryTypes>')
    a('\t\t\t<TechPrereq>%s</TechPrereq>' % p['tech'])
    if p['anyone']:
        a('\t\t\t<AnyonePrereqProject>%s</AnyonePrereqProject>' % p['anyone'])
    a('\t\t\t<iMaxGlobalInstances>1</iMaxGlobalInstances>')
    a('\t\t\t<iCost>%d</iCost>' % pcost(p))
    if p['maint']:
        a('\t\t\t<iGlobalMaintenanceModifier>%d</iGlobalMaintenanceModifier>' % p['maint'])
    if p['health']:
        a('\t\t\t<iGlobalHealth>%d</iGlobalHealth>' % p['health'])
    if p['happy']:
        a('\t\t\t<iGlobalHappiness>%d</iGlobalHappiness>' % p['happy'])
    if p['world_happy']:
        a('\t\t\t<iWorldHappiness>%d</iWorldHappiness>' % p['world_happy'])
    if p['world_health']:
        a('\t\t\t<iWorldHealth>%d</iWorldHealth>' % p['world_health'])
    cm = trim(p['commerce'])
    if cm:
        a('\t\t\t<CommerceModifiers>')
        for v in cm:
            a('\t\t\t\t<iCommerce>%d</iCommerce>' % v)
        a('\t\t\t</CommerceModifiers>')
    a('\t\t\t<MovieDefineTag>ART_DEF_MOVIE_%s</MovieDefineTag>' % t[len('PROJECT_'):])
    a('\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_proj_%s.dds</Button>' % p['name'].lower())
    a('\t\t</ProjectInfo>')
    return '\n'.join(o)


def projects_file():
    head = ("<?xml version='1.0' encoding='UTF-8'?>\n"
            '<!-- Horizons module, batch KS (round 12 "Worldwright"): the world projects of the Sol terraforming '
            '(one per game each). They start the paced stages of HzWorldwright.py (batch KP); their own effects are '
            'what the AI values (CvCityAI::AI_projectValue). Generated by _work/gen_ks.py - do not edit by hand. -->\n'
            '<Civ4ProjectInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">\n\t<ProjectInfos>\n')
    return head + '\n'.join(project_xml(p) for p in PROJECTS) + '\n\t</ProjectInfos>\n</Civ4ProjectInfo>\n'


def improvements_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch KS: the placeholder improvements of the three hand builds. A FeatureChange build '
         'never places its improvement (CvPlot::changeBuildProgress, CvPlot.cpp 11335-11341); the placeholder only '
         'decides where the build is legal (canHaveImprovement). Shape of the live IMPROVEMENT_TERRAFORM_MARS (P2K). '
         'Generated by _work/gen_ks.py - do not edit by hand. -->',
         '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">', '\t<ImprovementInfos>']
    for b in BUILDS:
        a = o.append
        a('\t\t<ImprovementInfo>')
        a('\t\t\t<Type>%s</Type>' % b['impr'])
        a('\t\t\t<Description>TXT_KEY_%s</Description>' % b['impr'])
        a('\t\t\t<Civilopedia>TXT_KEY_IMPROVEMENT_LAND_WORKED_PEDIA</Civilopedia>')
        a('\t\t\t<ArtDefineTag>%s</ArtDefineTag>' % PLACEHOLDER_ART)
        a('\t\t\t<PrereqTech>%s</PrereqTech>' % b['tech'])
        a('\t\t\t<bExtraterresial>1</bExtraterresial>')
        a('\t\t\t<bPlacesFeature>1</bPlacesFeature>')
        if b['needs_feature']:
            a('\t\t\t<bRequiresFeature>1</bRequiresFeature>')
        a('\t\t\t<iAdvancedStartCost>-1</iAdvancedStartCost>')
        a('\t\t\t<iAirBombDefense>-1</iAirBombDefense>')
        a('\t\t\t<bOutsideBorders>1</bOutsideBorders>')
        if b['terrains']:
            a('\t\t\t<TerrainMakesValids>')
            for t in b['terrains']:
                a('\t\t\t\t<TerrainMakesValid>')
                a('\t\t\t\t\t<TerrainType>%s</TerrainType>' % t)
                a('\t\t\t\t\t<bMakesValid>1</bMakesValid>')
                a('\t\t\t\t</TerrainMakesValid>')
            a('\t\t\t</TerrainMakesValids>')
        if b['needs_feature']:
            a('\t\t\t<FeatureMakesValids>')
            a('\t\t\t\t<FeatureMakesValid>')
            a('\t\t\t\t\t<FeatureType>%s</FeatureType>' % b['needs_feature'])
            a('\t\t\t\t\t<bMakesValid>1</bMakesValid>')
            a('\t\t\t\t</FeatureMakesValid>')
            a('\t\t\t</FeatureMakesValids>')
        a('\t\t\t<bGraphicalOnly>1</bGraphicalOnly>')
        a('\t\t</ImprovementInfo>')
    o += ['\t</ImprovementInfos>', '</Civ4ImprovementInfos>']
    return '\n'.join(o) + '\n'


def builds_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch KS: the three hand builds of the Sol terraforming (the live FeatureChange tag, as '
         'BUILD_PLACE_ASTEROID and BUILD_PLANT_JUNGLE). A worker runs ahead of the planet-wide front on one plot. The '
         'units that carry them: zDepend_Horizons_KS_CIV4UnitInfos.xml. Generated by _work/gen_ks.py - do not edit. -->',
         '<Civ4BuildInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<BuildInfos>']
    for b in BUILDS:
        f = [x for x in FEATURES if ftype(x) == b['feature']][0]
        a = o.append
        a('\t\t<BuildInfo>')
        a('\t\t\t<Type>BUILD_HZ_%s</Type>' % b['name'])
        a('\t\t\t<Description>TXT_KEY_BUILD_HZ_%s</Description>' % b['name'])
        a('\t\t\t<Help>TXT_KEY_BUILD_HZ_%s_HELP</Help>' % b['name'])
        a('\t\t\t<PrereqTech>%s</PrereqTech>' % b['tech'])
        a('\t\t\t<iTime>%d</iTime>' % b['time'])
        a('\t\t\t<iCost>%d</iCost>' % b['cost'])
        a('\t\t\t<bKill>0</bKill>')
        a('\t\t\t<ImprovementType>%s</ImprovementType>' % b['impr'])
        a('\t\t\t<FeatureChange>%s</FeatureChange>' % b['feature'])
        a('\t\t\t<EntityEvent>ENTITY_EVENT_BUILD</EntityEvent>')
        if b['hotkey']:
            a('\t\t\t<HotKey>%s</HotKey>' % b['hotkey'])
            a('\t\t\t<bAltDown>1</bAltDown>')
            a('\t\t\t<bCtrlDown>1</bCtrlDown>')
        a('\t\t\t<iHotKeyPriority>0</iHotKeyPriority>')
        a('\t\t\t<Button>%s</Button>' % fbutton(f))
        a('\t\t</BuildInfo>')
    o += ['\t</BuildInfos>', '</Civ4BuildInfos>']
    return '\n'.join(o) + '\n'


def units_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch KS: gives the KS hand builds to the live space workers. Sparse merge entries: Type, '
         'Builds (the lists are united by CvUnitInfo::copyNonDefaults) and FormationType restated as '
         'FORMATION_TYPE_DEFAULT (the live value of all three; a sparse merge loses it otherwise - PRIMER 4.0). None of '
         'the three has CivilizationNames, ExtraHoverText or attack / defense combat modifiers (live_ks.py show). Do not '
         'add other tags: a restated tag replaces the live value. Generated by _work/gen_ks.py - do not edit. -->',
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u in UNIT_MERGES:
        a = o.append
        a('\t\t<UnitInfo>')
        a('\t\t\t<Type>%s</Type>' % u)
        a('\t\t\t<Builds>')
        for b in BUILDS:
            if u in b['units']:
                a('\t\t\t\t<BuildType>BUILD_HZ_%s</BuildType>' % b['name'])
        a('\t\t\t</Builds>')
        a('\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>')
        a('\t\t</UnitInfo>')
    o += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    return '\n'.join(o) + '\n'


def text_entries():
    out = []
    for f in FEATURES:
        out.append(('TXT_KEY_%s' % ftype(f), f['title']))
        out.append(('TXT_KEY_%s_PEDIA' % ftype(f), f['pedia']))
    for p in PROJECTS:
        out.append(('TXT_KEY_%s' % ptype(p), p['title']))
        out.append(('TXT_KEY_%s_PEDIA' % ptype(p), p['pedia']))
        out.append(('TXT_KEY_%s_STRATEGY' % ptype(p), p['strategy']))
    for b in BUILDS:
        out.append(('TXT_KEY_BUILD_HZ_%s' % b['name'], b['title']))
        out.append(('TXT_KEY_BUILD_HZ_%s_HELP' % b['name'], b['help']))
        out.append(('TXT_KEY_%s' % b['impr'], b['impr_title']))
    return out


def text_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch KS (round 12 "Worldwright"): texts of the Sol terraforming. Generated by '
         '_work/gen_ks.py - do not edit by hand. -->',
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        for ch in '&<>%':
            if ch in v:
                raise SystemExit('%s: character %r is not allowed in a text' % (k, ch))
        o += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    o.append('</Civ4GameText>')
    return '\n'.join(o) + '\n'


def art_file():
    o = ['id\tkind\tsubject\tbrief']
    for f in FEATURES:
        i = 'hz_feat_' + f['name'].lower()
        o.append('%s\ticon\t%s (map feature, %s; also the button of its hand build where one exists)\t%s'
                 % (i, f['title'], f['body'], f['icon_brief']))
        o.append('%s\tmodel\t%s (map feature, 1 plot, %s; stands in today: %s, %s)\t%s'
                 % (i, f['title'], f['body'], f['model'], f['standin'], f['model_brief']))
    for p in PROJECTS:
        i = 'hz_proj_' + p['name'].lower()
        o.append('%s\ticon\t%s (project)\t%s' % (i, p['title'], p['icon_brief']))
        o.append('%s\tsplash\t%s (project)\t%s' % (i, p['title'], p['splash_brief']))
    return '\n'.join(o) + '\n'


def table_file():
    o = ['kind\tplan_id\ttype\tname\ttechnology\tgrid_col\tcost_col\tcost_or_time\tyields_or_effect\twhere\ttrigger_or_needs']
    for f in FEATURES:
        o.append('feature\t%s\t%s\t%s\t-\t-\t-\t-\t+%d/%d/%d%s\t%s: %s\tsee process_for_KP.tsv'
                 % (f['stage'], ftype(f), f['title'], f['yields'][0], f['yields'][1], f['yields'][2],
                    (' health %d/100' % f['health']) if f['health'] else '', f['body'], ' '.join(f['terrains'])))
    for p in PROJECTS:
        eff = []
        if p['happy']:
            eff.append('+%d happiness' % p['happy'])
        if p['health']:
            eff.append('+%d health' % p['health'])
        if p['world_happy']:
            eff.append('+%d world happiness' % p['world_happy'])
        if p['world_health']:
            eff.append('+%d world health' % p['world_health'])
        if p['maint']:
            eff.append('%d percent maintenance' % p['maint'])
        for v, n in zip(p['commerce'], ('gold', 'research', 'culture', 'espionage')):
            if v:
                eff.append('+%d percent %s' % (v, n))
        o.append('project\t%s\t%s\t%s\t%s\t%s\t%d\t%d\t%s\t%s\t%s'
                 % (p['plan'], ptype(p), p['title'], p['tech'], grid_col(p['tech']), cost_col(p['tech']), pcost(p),
                    ', '.join(eff), ' '.join(c.replace('MAPCATEGORY_', '') for c in p['cats']), p['anyone'] or '-'))
    for b in BUILDS:
        o.append('build\t%s\tBUILD_HZ_%s\t%s\t%s\t%s\t-\t%d / %d gold\tFeatureChange %s (placeholder %s)\t%s\t%s'
                 % (b['plan'], b['name'], b['title'], b['tech'], grid_col(b['tech']), b['time'], b['cost'], b['feature'],
                    b['impr'], ' '.join(b['units']), b['needs_feature'] or ' '.join(b['terrains'])))
    return '\n'.join(o) + '\n'


def process_file():
    o = ['kind\tbody\tstage\tkey\tvalue\tnote']
    for k, v, n in CHANGES:
        o.append('change\tall\t-\t%s\t%s\t%s' % (k, v, n))
    for k, v, n in PROCESS_GLOBAL:
        o.append('global\tall\t-\t%s\t%s\t%s' % (k, v, n))
    for body, s1, allt, green, counts in BODIES:
        o.append('body\t%s\t-\tSTAGE1_TERRAINS\t%s\tthe FROM_TERRAINS of every stage of the body' % (body, ' '.join(s1)))
        o.append('body\t%s\t-\tALL_TERRAINS\t%s\tbody plots and cities on the body' % (body, ' '.join(allt)))
        o.append('body\t%s\t-\tGREEN_TERRAIN\t%s\t%s' % (body, green or 'NONE', 'the live P2K terrain of the last stage'
                                                         if green else 'Venus gets no terrain change'))
        o.append('body\t%s\t-\tPLOTS\t%s\t' % (body, counts))
    for sid, body, frm, to, base, trig, seeds, extra in STAGES:
        s1 = [b for b in BODIES if b[0] == body][0][1]
        kind = 'terrain switch (rows SWITCH, HOUSEKEEP)' if to.startswith('TERRAIN_') else 'feature (row PLACE)'
        o.append('stage\t%s\t%s\tFROM_FEATURE\t%s\t' % (body, sid, frm))
        o.append('stage\t%s\t%s\tFROM_TERRAINS\t%s\t' % (body, sid, ' '.join(s1)))
        o.append('stage\t%s\t%s\tTO\t%s\t%s' % (body, sid, to, kind))
        o.append('stage\t%s\t%s\tTRIGGER\t%s\t' % (body, sid, trig))
        o.append('stage\t%s\t%s\tBASE_MILLI\t%d\tGiant REFERENCE only (1 plot per %s Snail turns for about %d '
                 'plots): KP uses TARGET_TURNS (row RATE_FROM_PLOTS)'
                 % (body, sid, base, {1000: '1', 500: '2', 333: '3'}[base], {'Mars': 75, 'Moon': 80, 'Venus': 65}[body]))
        o.append('stage\t%s\t%s\tTARGET_TURNS\t%d\tSnail turns for the whole body at base rate (no accelerator); '
                 'scaled by game speed and the accelerators as in row SPEED' % (body, sid, TARGETS[sid][0]))
        o.append('stage\t%s\t%s\tMIN_MILLI\t%d\tthe least base rate: 1 plot per %d Snail turns, however small the body'
                 % (body, sid, TARGETS[sid][1], 1000 // TARGETS[sid][1]))
        o.append('stage\t%s\t%s\tSEEDS\t%s\tcities on the body holding (active) any of these are the seed cities of '
                 'the ring order' % (body, sid, ' '.join(seeds)))
        if extra:
            o.append('stage\t%s\t%s\tEXTRA\t%s\t' % (body, sid, extra))
    for sid, kind, types, pct in ACCELERATORS:
        body = [s[1] for s in STAGES if s[0] == sid][0]
        o.append('accel\t%s\t%s\t+%d\t%s: %s\tany one of the Types is enough; counted once' % (body, sid, pct, kind,
                                                                                               ' OR '.join(types)))
    for rid, where, text in SKIPS:
        o.append('skip\t%s\t-\t%s\t%s\t' % (where, rid, text))
    for sid, body, frm, to, base, trig, seeds, extra in STAGES:
        n = {'Mars': 75, 'Moon': 80, 'Venus': 65}[body]
        mx = sum(pct for s, k, t, pct in ACCELERATORS if s == sid)
        mult = min(250, 100 + mx)
        o.append('estimate\t%s\t%s\tTURNS_SNAIL\tbase %d, all accelerators %d\tabout %d stage plots on a Giant map; the '
                 'stage can never run ahead of the stage before it (it converts only plots that one made)'
                 % (body, sid, n * 1000 // base, n * 1000 * 100 // (base * mult), n))
    return '\n'.join(o) + '\n'


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    text.encode('ascii')
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


OUT = {
    os.path.join(KS, 'Modules', 'Horizons', 'Horizons_KS_CIV4FeatureInfos.xml'): features_file,
    os.path.join(KS, 'Modules', 'Horizons', 'Horizons_KS_CIV4ArtDefines_Feature.xml'): artdefines_file,
    os.path.join(KS, 'Modules', 'Horizons', 'Horizons_KS_CIV4ProjectInfo.xml'): projects_file,
    os.path.join(KS, 'Modules', 'Horizons', 'Horizons_KS_CIV4ImprovementInfos.xml'): improvements_file,
    os.path.join(KS, 'Modules', 'Horizons', 'Horizons_KS_CIV4BuildInfos.xml'): builds_file,
    os.path.join(KS, 'Modules', 'Horizons', 'zDepend_Horizons_KS_CIV4UnitInfos.xml'): units_file,
    os.path.join(KS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_KS_CIV4GameText.xml'): text_file,
    os.path.join(KS, 'art_KS.tsv'): art_file,
    os.path.join(HERE, 'art_KS.tsv'): art_file,
    os.path.join(HERE, 'table_KS.tsv'): table_file,
    os.path.join(HERE, 'process_for_KP.tsv'): process_file,
}


# =====================================================================================================================
# --check
# =====================================================================================================================
def check():
    sys.path.insert(0, HERE)
    import live_ks as L
    problems = []
    own = set([ftype(f) for f in FEATURES] + [ptype(p) for p in PROJECTS] + ['BUILD_HZ_' + b['name'] for b in BUILDS]
              + [b['impr'] for b in BUILDS] + [fart(f) for f in FEATURES])
    plan = set(d['type'] for d in read_tsv(KT_TYPES))
    live = set()
    for k in ('tech', 'building', 'project', 'unit', 'build', 'improvement', 'terrain', 'feature', 'bonus'):
        live |= set(t for t in L.load(k) if t != '__builds__')
    named = set()
    rx = re.compile(r'\b((?:TECH|BUILDING|PROJECT|UNIT|BUILD|IMPROVEMENT|TERRAIN|FEATURE|BONUS)_[A-Z0-9_]*[A-Z0-9])(?![A-Z0-9_*])')
    for path, fn in OUT.items():
        named |= set(rx.findall(fn()))
    for t in sorted(named):
        if t not in live and t not in plan and t not in own:
            problems.append('Type neither live, nor in the plan, nor in KS: %s' % t)
    for t in sorted(own):
        if t in live:
            problems.append('KS Type exists already in the live game: %s' % t)
    # live dead content: a building / project named must not sit on a disabled technology
    techs = L.load('tech')
    for k in ('building', 'project'):
        m = L.load(k)
        for t in named:
            if t in m:
                pt = m[t].get('PrereqTech') or m[t].get('TechPrereq')
                if pt == 'TECH_DUMMY' or (pt in techs and techs[pt].get('bDisable') == '1'):
                    problems.append('%s is dead content (technology %s)' % (t, pt))
    for t, x in LIVE_GRID.items():
        if techs[t].get('iGridX') != x:
            problems.append('LIVE_GRID out of date: %s is at %s' % (t, techs[t].get('iGridX')))
    # text keys
    live_text = L.text()
    others = set()
    for d in os.listdir(STAGING):
        gt = os.path.join(STAGING, d, 'XML', 'GameText')
        if d == B or not os.path.isdir(gt):
            continue
        for root, _, files in os.walk(gt):
            for fn in files:
                if fn.lower().endswith('.xml'):
                    others |= set(re.findall(r'<Tag>([^<]+)</Tag>', io.open(os.path.join(root, fn),
                                                                           encoding='utf-8', errors='replace').read()))
    seen = set()
    for k, v in text_entries():
        if k in seen:
            problems.append('text key twice: %s' % k)
        seen.add(k)
        if k in live_text:
            problems.append('text key exists in the live game: %s' % k)
        if k in others:
            problems.append('text key staged by another batch: %s' % k)
        if k.endswith('_PEDIA'):
            n = len(v.split())
            if n < 60 or n > 120:
                problems.append('%s: %d words (60-120)' % (k, n))
        for ch in '&<>%':
            if ch in v:
                problems.append('%s: forbidden character %r' % (k, ch))
    # the placeholders' live art define, the stand-in models' live use
    if PLACEHOLDER_ART not in io.open(os.path.join(L.M.XML, 'Art', 'CIV4ArtDefines_Improvement.xml'),
                                      encoding='latin-1').read():
        problems.append('placeholder art define missing: %s' % PLACEHOLDER_ART)
    art_text = ''
    for root in (os.path.join(L.M.XML, 'Art'), L.M.MODULES):
        for r, _, files in os.walk(root):
            for fn in files:
                if 'artdefines' in fn.lower() and fn.lower().endswith('.xml') and '_ks_' not in fn.lower():
                    art_text += io.open(os.path.join(r, fn), encoding='latin-1').read()
    for f in FEATURES:
        if f['name'] in own_models:
            for m in art_model(f)[0]:
                if not os.path.isfile(own_model_file(m)):
                    problems.append('own model not staged in KS/Assets: %s' % m)
        elif f['model'] not in art_text:
            problems.append('stand-in model not used by any live art define: %s' % f['model'])
    # ASCII of every generated file
    for path, fn in OUT.items():
        try:
            fn().encode('ascii')
        except UnicodeEncodeError as e:
            problems.append('non-ASCII in %s: %s' % (path, e))
    for p in problems:
        print('PROBLEM', p)
    print('gen_ks --check: %d Types named, %d text keys, %d problems' % (len(named), len(text_entries()), len(problems)))
    return not problems


def main():
    for path, fn in OUT.items():
        write(path, fn())
    print('gen_ks: %d features, %d projects, %d builds, %d unit merges, %d text keys'
          % (len(FEATURES), len(PROJECTS), len(BUILDS), len(UNIT_MERGES), len(text_entries())))
    for p in PROJECTS:
        print('  %-42s %-38s col %-5s cost col %-4d iCost %d' % (ptype(p), p['tech'], grid_col(p['tech']),
                                                                 cost_col(p['tech']), pcost(p)))
    if '--check' in sys.argv:
        if not check():
            sys.exit(1)


if __name__ == '__main__':
    main()
