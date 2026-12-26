# -*- coding: ascii -*-
"""Generator for Horizons batch WT (round 8 "Crescendo", family World): living worlds - what grows on terraformed land.

    python gen_wt.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_WT_CIV4ImprovementInfos.xml      9 tile improvements, valid ONLY on green Mars / green Moon
  Modules\\Horizons\\Horizons_WT_CIV4BuildInfos.xml            one worker build per improvement
  Modules\\Horizons\\Horizons_WT_CIV4ArtDefines_Improvement.xml improvement art (live models, new buttons)
  Modules\\Horizons\\Horizons_WT_CIV4BuildingInfos.xml         12 ordinary buildings + 2 World Wonders, all gated on green land
  Modules\\Horizons\\zDepend_Horizons_WT_CIV4UnitInfos.xml     merge entries: the builds for the live Martian / lunar workers
  XML\\GameText\\Modules\\Horizons\\Horizons_WT_CIV4GameText.xml all texts
  art_WT.tsv
Edit here and re-run; never hand-edit the generated files. notes_WT.md is written by hand.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(WT))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# ------------------------------------------------------------------ technologies and their cost columns
PT, LT, CP, AR, ECO = ('TECH_PLANETARY_TERRAFORMING', 'TECH_LUNAR_TERRAFORMING', 'TECH_COSMIC_PERSPECTIVE',
                       'TECH_ADAPTIVE_RADIATION', 'TECH_ECOSYNTHESIS')
GS = 'TECH_HZ_GUIDED_SUCCESSION'          # round 8, thread DG (TECH_DRAFT_R8.tsv: Planetary Terraforming -> Adaptive Radiation)
SE, KA = 'TECH_STELLAR_ENGINE', 'TECH_KARDASHEV_ASCENSION'
# live technologies: content\r7\cost_columns.tsv; Guided Succession: TECH_PLAN_R8.tsv once the architect has placed it,
# until then the provisional column of the scout page (old grid x139 = the column of Lunar Terraforming = cost column 127)
COST_COL = {PT: 125, LT: 127, CP: 128, AR: 130, ECO: 132}
PROVISIONAL = {GS: 127}


def plan_cost_col(tech):
    p = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
    lines = io.open(p, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        d = dict(zip(head, ln.split('\t')))
        if d.get('type') == tech and d.get('cost_col', '').strip():
            return int(float(d['cost_col']))
    return None


for _t, _c in PROVISIONAL.items():
    _p = plan_cost_col(_t)
    COST_COL[_t] = _p if _p is not None else _c
    if _p is None:
        print('NOTE: %s not yet in TECH_PLAN_R8.tsv - provisional cost column %d' % (_t, _c))


def cost(tech, kind):
    return COST_BASE[COST_COL[tech]] * MULT[kind]


GM, GL = 'TERRAIN_GREEN_MARS', 'TERRAIN_GREEN_MOON'
MARTIAN, LUNAR = 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_LUNAR'


# ------------------------------------------------------------------ XML value helpers (TK / QF pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def yields(f=0, p=0, c=0):
    return ('list', 'iYield', trim([f, p, c]) or [0])


def iyields(f=0, p=0, c=0):                    # improvement YieldChanges use iYieldChange, always three
    return ('list', 'iYieldChange', [f, p, c])


def commerce(g=0, r=0, c=0, e=0):
    return ('list', 'iCommerce', trim([g, r, c, e]))


def terrain_yields(pairs):
    return ('raw', [('TerrainYieldChange', [('TerrainType', t), ('YieldChanges', yields(*y))]) for t, y in pairs])


def or_terrain(ts):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in ts])


def or_improvement(imps):
    return ('raw', [('ImprovementType', 'IMPROVEMENT_HZ_' + i) for i in imps])


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def imp_free_spec(pairs):
    return ('raw', [('ImprovementFreeSpecialist', [('ImprovementType', 'IMPROVEMENT_HZ_' + i), ('iFreeSpecialistCount', n)])
                    for i, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- tile improvements
# Every improvement is valid ONLY on the green terrains (TERRAIN_GREEN_MARS = MARTIAN map category, TERRAIN_GREEN_MOON =
# LUNAR), which the live worker builds BUILD_TERRAFORM_MARS / _MOON create (Planetary / Lunar Terraforming).
# Yields are food / production / commerce on top of the terrain (green Mars and green Moon: 1 / 0 / 2).
# The AI and automated workers value a candidate at 10 food + 8 production + 6 commerce with the techs of the moment
# (CvCityAI::AI_findBestImprovementForPlot); verify_wt.py replays that against every live improvement of the two
# terrains. Ladder on a flat green Mars plot: Martian Farm (live) until Guided Succession, then Open-Sky Fields, then
# Steppe Farmstead from Adaptive Radiation to the capstone. The wild line (Pioneer Soil Crust -> Tundra Meadow ->
# Boreal Woodland), the Crater Lake, the Township, the Orchard and the Regolith Gardens are the player's choices
# (health, free specialists, the buildings that need them). On the Moon the live Lunar Arcology (16/15/12) outvalues
# every farm-like improvement; see notes_WT.md.
IMP = []


def I(**k):
    IMP.append(k)


I(key='PIONEER_CRUST', name='Pioneer Soil Crust', verb='Seed', tech=PT, terr=(GM, GL), flat=False,
  base=(2, 0, 3), rungs=[], health=25, up='TUNDRA_MEADOW', uptime=20, pillage=None, pgold=25,
  btime=1500, bcost=100, hotkey='KB_C',
  art=('Art/Terrain/Horizons/hz_impr_pioneer_crust/hz_impr_pioneer_crust.nif', None, 1.0, 1.0, 0),   # own model (art3d, r8-gfx-improvements); stand-in was the live seed camp
  pedia="In the cold deserts of Earth, from the dry valleys of Antarctica to the Colorado Plateau, the first living "
        "skin of bare ground is a biological soil crust: cyanobacteria, algae, lichens and mosses that bind the dust, "
        "fix nitrogen and hold water. In an experiment reported in 2012, Jean-Pierre de Vera and his colleagues at the "
        "German Aerospace Center in Berlin kept the Antarctic lichen Pleopsidium chlorophanum for 34 days in a chamber "
        "that copied the surface of Mars, and it went on photosynthesising. On newly greened land, crews spread such "
        "communities by hand and from the air. A crust yields little. Once Guided Succession is known, a crust that a "
        "city works thickens year by year into a Tundra Meadow.",
  icon='A close view of dark, knobbly living crust on reddish soil: black and olive-green cyanobacteria, a few bright '
       'yellow and orange lichen rosettes and tiny green moss cushions, a gloved hand scattering grey-green pellets. '
       'Rust red, olive green, lichen yellow.',
  model='Biological soil crust on a green plot: low dark-green and black patches, scattered yellow-orange lichen '
        'rosettes and moss cushions over the whole plot, two small seeding tents and a stack of sacks at one corner. '
        'One plot; must read as "seeded ground", not as a farm.')

I(key='TUNDRA_MEADOW', name='Tundra Meadow', verb='Sow', tech=GS, terr=(GM, GL), flat=False,
  base=(10, 1, 5), rungs=[(ECO, (1, 0, 1)), (SE, (2, 0, 1))], health=50, up='BOREAL_WOODLAND', uptime=30,
  pillage='PIONEER_CRUST', pgold=50, btime=3000, bcost=200, hotkey='KB_M',
  art=('Art/Terrain/Horizons/hz_impr_tundra_meadow/hz_impr_tundra_meadow.nif', None, 1.0, 1.0, 0),   # own model (art3d, r8-gfx-improvements); stand-in was the live new forest
  pedia="In 2004 the biologist James Graham described the greening of Mars as ecological succession on a planetary "
        "scale: algae, cyanobacteria, lichens and mosses would first make a polar desert live, tundra would follow, "
        "and then boreal forest. A tundra meadow is that second stage - sedges, grasses, mosses and low flowering "
        "herbs on thin new soil, frozen for much of the year and green for a short summer. Its turf holds the soil "
        "against the wind and gives the first grazing and the first hay. Once Ecosynthesis is known, a meadow that a "
        "city works slowly grows up into Boreal Woodland.",
  icon='A low, wide meadow of pale green sedges and grasses dotted with white and yellow arctic flowers, a thin '
       'reddish ridge on the horizon under a pinkish sky. Pale green, white, butterscotch sky.',
  model='A tundra meadow: knee-high tussocks of sedge and grass, small clumps of white and yellow flowers, a few dwarf '
        'willows, low and soft at the edges so that it blends into the green terrain. One plot; no buildings.')

I(key='BOREAL_WOODLAND', name='Boreal Woodland', verb='Plant', tech=ECO, terr=(GM, GL), flat=False,
  base=(6, 14, 4), rungs=[(SE, (0, 3, 1)), (KA, (0, 5, 2))], health=100, up=None, uptime=0,
  pillage='TUNDRA_MEADOW', pgold=100, btime=6000, bcost=400, hotkey='KB_W',
  art=('Art/Terrain/Horizons/hz_impr_boreal_woodland/hz_impr_boreal_woodland.nif', None, 1.0, 1.0, 0),   # own model (art3d, r8-gfx-improvements); stand-in was the live hybrid forest
  pedia="The hardiest trees on Earth are larches. On the Taymyr Peninsula of Siberia, at about 72 degrees north, the "
        "Dahurian larch forms Ary-Mas, often called the northernmost forest in the world: sparse trees five to seven "
        "metres tall, a growing season of about a hundred days and winters that fall far below minus 35 degrees. "
        "Cold forests of larch, birch and pine are the last stage of the succession that Graham proposed for a young "
        "Mars. They lay down deep soil, shelter the meadows from the wind, keep the air of the cities around them "
        "healthier and give the first timber grown under an open sky away from the Earth.",
  icon='A stand of slender larches and white-barked birches in autumn gold on a green slope, a reddish mountain behind '
       'under a hazy salmon-pink sky. Gold, white bark, dark green.',
  model='A sparse boreal wood: slender larches (some golden), a few birches and dark pines, mossy ground between them, '
        'irregular edges that fade into the terrain. One plot; reads as a young cold forest, not a jungle.')

I(key='CRATER_LAKE', name='Crater Lake', verb='Fill', tech=ECO, terr=(GM, GL), flat=True,
  base=(12, 0, 10), rungs=[(SE, (2, 0, 2)), (KA, (3, 0, 3))], health=50, up=None, uptime=0,
  pillage=None, pgold=100, btime=6000, bcost=500, hotkey='KB_L',
  art=('Art/Terrain/Horizons/hz_impr_crater_lake/hz_impr_crater_lake.nif', None, 1.0, 0.75, 0),   # own model (art3d, r8-gfx-improvements); stand-in was the live watermill
  pedia="Mars once had lakes. The rover Perseverance landed on 18 February 2021 in Jezero crater, beside the delta of "
        "a river that filled the crater billions of years ago, and Curiosity found the mudstones of an old lake in "
        "Gale crater. Once a greened world has air thick and warm enough for open water, its countless craters are "
        "ready-made basins: dammed meltwater and imported ice fill them into cold, clear lakes, stocked with hardy "
        "fish and ringed with reeds. They feed, cool and refresh the cities around them, and the same is done in the "
        "craters of a living Moon.",
  icon='A round crater lake of deep blue water inside a low rim of red rock, green reeds and a small wooden jetty on '
       'the near shore, a pale sky. Deep blue, rust red, reed green.',
  model='A small round lake filling most of the plot inside a low crater rim of reddish rock, reeds and grass along the '
        'shore, a tiny jetty and a pump house on one side. One plot; water must sit below the rim, the rim must blend '
        'softly into the green terrain (no square plate).')

I(key='OPEN_AIR_TOWNSHIP', name='Open-Air Township', verb='Build', tech=AR, terr=(GM, GL), flat=True,
  base=(1, 2, 16), rungs=[(ECO, (0, 0, 2)), (SE, (0, 1, 3)), (KA, (0, 1, 4))], health=0, up=None, uptime=0,
  pillage=None, pgold=150, btime=4000, bcost=300, hotkey='KB_H',
  art=('Art/Terrain/Horizons/hz_impr_open_air_township/hz_impr_open_air_township.nif', None, 1.0, 1.0, 0),   # own model (art3d, r8-gfx-improvements); stand-in was the live Hamlet
  pedia="Above about 6.3 kilopascals of air pressure - the Armstrong limit, named after the American aviation "
        "physician Harry Armstrong - the water in a human body no longer boils at body temperature, and people need "
        "no pressure suit. Once a terraformed world's air is that thick, settlers can live in ordinary houses with "
        "storm porches and go out in a warm coat and a breathing mask. The mask stays: in 1991 Christopher McKay, Owen "
        "Toon and James Kasting reckoned that plants might need perhaps 100,000 years to give Mars an atmosphere rich "
        "in oxygen. Townships of such houses spread over the green land and trade with the domed cities.",
  icon='A cluster of small timber-and-stone houses with steep roofs and glassed storm porches on green grass, a figure '
       'in a parka and breathing mask walking a dog on the path, a pink-blue sky. Warm wood, green, rose sky.',
  model='A small open-air settlement: eight to ten houses with steep roofs and glass porches, a meeting hall, a water '
        'tower and garden plots, no dome. One plot; reads like a hamlet but with breathing-mask era details (an '
        'airlock-style porch on each house).')

I(key='FROST_HARDY_ORCHARD', name='Frost-Hardy Orchard', verb='Plant', tech=AR, terr=(GM, GL), flat=False,
  base=(9, 1, 10), rungs=[(ECO, (1, 0, 1)), (SE, (1, 0, 2))], health=25, up=None, uptime=0,
  pillage=None, pgold=100, btime=4000, bcost=250, hotkey='KB_O',
  art=('Art/Terrain/Horizons/hz_impr_frost_hardy_orchard/hz_impr_frost_hardy_orchard.nif', None, 1.0, 1.0, 0),   # own model (art3d, r8-gfx-improvements); stand-in was the live plantation
  pedia="Fruit trees do not grow wild in the cold, but breeders have pushed them north for more than a century. Ivan "
        "Michurin, working in the Russian town of Kozlov, crossed southern apples, pears and plums with hardy kinds "
        "and bred more than three hundred varieties of fruit and berries; the town was renamed Michurinsk in his "
        "honour in 1932. Adaptive Radiation carries that work to new worlds: dwarf apples, berry bushes and nut trees "
        "bred for short summers, low gravity and long winters, planted in sheltered rows on the green land. Their "
        "fruit is traded far beyond the city.",
  icon='A row of small, gnarled dwarf apple trees heavy with red fruit, a windbreak hedge behind them and a reddish '
       'hill under a pale sky. Apple red, leaf green, rust.',
  model='An orchard of low, rounded dwarf fruit trees in neat rows with a hedge windbreak on one side and a small '
        'packing shed. One plot; trees clearly smaller and rounder than the live plantation palms.')

I(key='OPEN_SKY_FIELDS', name='Open-Sky Fields', verb='Sow', tech=GS, terr=(GM,), flat=True,
  base=(19, 1, 4), rungs=[(ECO, (4, 0, 0)), (SE, (5, 0, 0)), (KA, (8, 0, 0))], health=0, up='STEPPE_FARMSTEAD',
  uptime=30, pillage=None, pgold=150, btime=3000, bcost=250, hotkey='KB_F',
  art=('Art/Terrain/Horizons/hz_impr_open_sky_fields/hz_impr_open_sky_fields.nif', None, 1.0, 1.0, 0),   # own model (art3d, r8-gfx-improvements); stand-in was the live farm (bExtraAnimations 1 belonged to it)
  pedia="In 2013 Wieger Wamelink and his colleagues at Wageningen in the Netherlands sowed crops and wild plants in a "
        "soil made by NASA from Hawaiian volcanic ash to copy that of Mars; tomato, wheat and cress flowered, and "
        "the plants did a little better than in the poor river soil used for comparison (PLoS ONE, 2014). On a "
        "greened Mars the fields can at last leave the domes: rye, barley, oats and potatoes, the crops of the far "
        "north, sown in long strips behind windbreaks under an open sky. They outyield any domed farm, and once "
        "Adaptive Radiation is known, fields that a city works grow into a Steppe Farmstead.",
  icon='Long strips of golden barley and green potato rows under an open salmon-pink sky, a hedge windbreak and a '
       'small harvester in the distance. Gold, green, rose.',
  model='Open fields in long strips (gold grain, green potato rows, brown fallow) with a hedge windbreak along one '
        'side and a small machine shed; no dome. One plot.')

I(key='STEPPE_FARMSTEAD', name='Steppe Farmstead', verb='Build', tech=AR, terr=(GM,), flat=True,
  base=(21, 3, 5), rungs=[(ECO, (4, 0, 0)), (SE, (5, 0, 0)), (KA, (10, 0, 2))], health=0, up=None, uptime=0,
  pillage='OPEN_SKY_FIELDS', pgold=200, btime=5000, bcost=400, hotkey='KB_F',
  art=('Art/Terrain/Horizons/hz_impr_steppe_farmstead/hz_impr_steppe_farmstead.nif', None, 1.0, 1.0, 0),   # own model (art3d, r8-gfx-improvements); stand-in was the live pasture
  pedia="Farms in the coldest inhabited lands of Earth keep animals as well as fields. In Yakutia in eastern Siberia, "
        "where snow covers the ground for 220 to 250 days a year, the Yakutian horse spends the winter in the open "
        "and digs its fodder from under the snow. Adaptive Radiation breeds such hardy animals and crops for the "
        "new worlds: mixed farmsteads with barley and potato fields, hay meadows, cattle and horses, and the barns "
        "and windbreaks to see them through the winter. A steppe farmstead feeds more people than any domed farm.",
  icon='A farmstead with a long barn and a hay barn beside green fields, shaggy short-legged horses and cattle grazing '
       'in front, a red hill under a hazy sky. Barn red, hay gold, green.',
  model='A mixed farmstead: a long barn, a hay barn and a farmhouse, a fenced paddock with a few shaggy horses and '
        'cattle, strips of field around them. One plot; must look clearly bigger and busier than the Open-Sky Fields.')

I(key='REGOLITH_GARDENS', name='Regolith Gardens', verb='Sow', tech=LT, terr=(GL,), flat=True,
  base=(11, 0, 4), rungs=[(AR, (3, 0, 1)), (ECO, (2, 0, 1))], health=25, up=None, uptime=0,
  pillage=None, pgold=100, btime=3000, bcost=250, hotkey='KB_R',
  art=('Art/Terrain/Horizons/hz_impr_regolith_gardens/hz_impr_regolith_gardens.nif', None, 1.0, 1.0, 0),   # own model (art3d, r8-gfx-improvements); stand-in was the live farm at 0.75
  pedia="In May 2022 Anna-Lisa Paul, Stephen Elardo and Robert Ferl of the University of Florida reported that they "
        "had grown thale cress in soil brought back by Apollo 11, 12 and 17, about a gram for each plant. The seeds "
        "sprouted, but the plants grew slowly and showed the stress of salt, metals and reactive oxygen, and those in "
        "the Apollo 11 soil suffered most. Regolith gardens are the answer at scale: lunar soil washed, mixed with "
        "compost and worked for years until it carries vegetables and grain under the thin new air of a terraformed "
        "Moon.",
  icon='Small square garden beds of dark compost-mixed grey soil with bright green vegetables, a grey lunar plain and '
       'a large blue Earth low in a dark-blue sky. Grey, bright green, Earth blue.',
  model='A patchwork of small rectangular garden beds of dark soil inside grey lunar ground, low stone walls, a '
        'compost shed and irrigation pipes. One plot; grey surroundings must blend into the green terrain.')

# ---------------------------------------------------------------- buildings and wonders
SPEC = []


def B(**k):
    SPEC.append(k)


# Planetary Terraforming (cost column 125)
B(key='HZ_BIOCRUST_INOCULUM_WORKS', kind='REG', name='Biocrust Inoculum Works', tech=PT, cats=[MARTIAN],
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', or_terrain([GM]))],
  eff=[('CommerceChanges', commerce(0, 20)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)])),
       ('TerrainYieldChanges', terrain_yields([(GM, (0, 0, 1))]))],
  props=[], flav=[('SCIENCE', 5), ('GOLD', 3)],
  summary='+1 commerce on every green Mars plot the city works, +20 research, 1 scientist; needs green Mars in reach',
  pedia="Microbes and lichens are not sown like grain; they are grown. An inoculum works cultures cyanobacteria, green "
        "algae and lichens in tanks and on trays, dries them into flakes and pellets and sends them out to be "
        "scattered over newly greened ground, where they bind the dust into a living crust. The method is already "
        "used on Earth: ecologists in Arizona and in the sandy deserts of northern China grow crust organisms in "
        "nurseries and broadcast them over damaged ground, which would otherwise take decades to heal. On Mars every "
        "hectare of new land starts this way, and the works' laboratories learn which strains thrive where.",
  strategy="Turns a Martian city's green land into wealth: every green Mars plot the city works yields 1 more commerce, "
           "and its laboratories add research. Needs green Mars terrain in the city's reach.",
  icon='Rows of glass culture tanks glowing green beside drying trays of dark-green flakes, a bag of pellets marked '
       'with a lichen symbol. Glass green, steel, rust red.')

B(key='HZ_TOPSOIL_COMPOSTING_YARDS', kind='REG', name='Topsoil Composting Yards', tech=PT, cats=[MARTIAN],
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', or_terrain([GM]))],
  eff=[('iHealth', 1), ('TerrainYieldChanges', terrain_yields([(GM, (1, 0, 0))]))],
  props=[], flav=[('GROWTH', 6)],
  summary='+1 food on every green Mars plot the city works, +1 health; needs green Mars in reach',
  pedia="Real soil is made by life. On Earth topsoil forms from rock, roots and the remains of countless organisms, "
        "and it can take centuries to build up a layer worth farming. A terraforming city cannot wait that long. Its "
        "composting yards turn every scrap of organic waste, sewage sludge and crop residue into humus and work it "
        "into the young ground together with crushed rock and nitrogen-fixing bacteria, so that the thin new soil of "
        "a green plot can feed real crops within a generation. The city's own waste stops being a burden and "
        "becomes the land.",
  strategy="Feeds the land with the city's waste: every green Mars plot the city works yields 1 more food, and the city "
           "is a little healthier. Needs green Mars terrain in the city's reach.",
  icon='Long steaming windrows of dark compost being turned by a machine, a heap of crushed red rock beside them and '
       'green fields beyond. Dark brown, rust red, green.')

# Guided Succession (round 8, thread DG)
B(key='HZ_POLLINATOR_APIARIES', kind='REG', name='Pollinator Apiaries', tech=GS, cats=[MARTIAN],
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrImprovement', or_improvement(['TUNDRA_MEADOW', 'OPEN_SKY_FIELDS', 'STEPPE_FARMSTEAD',
                                                 'FROST_HARDY_ORCHARD']))],
  eff=[('YieldChanges', yields(15)), ('iHappiness', 1), ('ExtraFreeBonuses', free_bonus([('BONUS_HONEY', 1)]))],
  props=[], flav=[('GROWTH', 6), ('GOLD', 2)],
  summary='+15 food, +1 happiness, a free Honey; needs a Tundra Meadow, Open-Sky Fields, Steppe Farmstead or '
          'Frost-Hardy Orchard in reach',
  pedia="When eight people lived sealed inside Biosphere 2 in Arizona from September 1991 to September 1993, the "
        "pollinating insects died out and the crew had to pollinate their flowering crops by hand. A world that is "
        "to feed itself in the open needs bees. Apiaries and bumblebee nurseries are among the first farm buildings "
        "on green land: hives sheltered from the cold, colonies bred for short summers and carried out to the "
        "meadows, fields and orchards as they flower. Honey is a welcome extra.",
  strategy="Bees for the new fields: more food and a little happiness, and the city gets Honey. Needs a Tundra Meadow, "
           "Open-Sky Fields, a Steppe Farmstead or a Frost-Hardy Orchard in its reach.",
  icon='A row of insulated white beehives on a green meadow edge, bees around yellow arctic flowers, a frame of golden '
       'comb held up in front. Honey gold, white, green.')

B(key='HZ_OPEN_AIR_PROMENADE', kind='REG', name='Open-Air Promenade', tech=GS, cats=[MARTIAN],
  adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', or_terrain([GM]))],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(0, 0, 20))],
  props=[('TOURISM', 5)], flav=[('CULTURE', 5), ('GROWTH', 3)],
  summary='+3 happiness, +20 culture, tourism; needs green Mars in reach',
  pedia="For the first generations on Mars, going outside meant a pressure suit and an airlock. On a greened Mars the "
        "walk itself is the event: a broad avenue that leads from the city's locks out into the open, lined with "
        "cafes, benches and young trees and ending at a lookout over the new green country. People walk it in warm "
        "coats and breathing masks under a sky that is slowly turning from butterscotch to blue, and a city that has "
        "one feels that it belongs to the planet at last.",
  strategy="People can finally walk outside: happiness, culture and visitors for this city. Needs green Mars terrain in "
           "the city's reach.",
  icon='A wide paved avenue with benches and young trees leading out from a domed city gate onto green hills, people '
       'in coats and small breathing masks strolling. Stone grey, green, butterscotch-to-blue sky.')

# Lunar Terraforming (cost column 127)
B(key='HZ_REGOLITH_SOIL_LABORATORY', kind='REG', name='Regolith Soil Laboratory', tech=LT, cats=[LUNAR],
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', or_terrain([GL]))],
  eff=[('CommerceChanges', commerce(0, 25)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)])),
       ('TerrainYieldChanges', terrain_yields([(GL, (1, 0, 0))]))],
  props=[], flav=[('SCIENCE', 5), ('GROWTH', 4)],
  summary='+1 food on every green Moon plot the city works, +25 research, 1 scientist; needs green Moon in reach',
  pedia="The soil of the Moon is unlike any on Earth: sharp glassy grains without clay or humus, sprinkled with tiny "
        "particles of metallic iron and never touched by water or life. A regolith soil laboratory studies how plants "
        "and microbes change it - which grains release harmful metals, which bacteria and fungi make it crumble into "
        "a living soil, which crops tolerate it best. Its findings decide where the city can plant next and how much "
        "compost each plot needs.",
  strategy="Learns to farm lunar soil: every green Moon plot the city works yields 1 more food, and the laboratory adds "
           "research. Needs green Moon terrain in the city's reach.",
  icon='A laboratory bench with trays of grey lunar soil and small green seedlings under lamps, a microscope and a '
       'sample tube labelled with a crescent. Grey, bright green, white.')

B(key='HZ_FORTNIGHT_MIRROR_ARRAY', kind='REG', name='Fortnight Mirror Array', tech=LT, cats=[LUNAR],
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', or_terrain([GL]))],
  eff=[('TerrainYieldChanges', terrain_yields([(GL, (1, 0, 1))]))],
  props=[], flav=[('GROWTH', 6), ('GOLD', 2)],
  summary='+1 food and +1 commerce on every green Moon plot the city works; needs green Moon in reach',
  pedia="A day on the Moon lasts about 29.5 Earth days: two weeks of unbroken sunshine, then two weeks of night. "
        "Plants on open lunar ground would starve in the dark. In the 1970s the engineer Krafft Ehricke studied "
        "orbiting mirrors that would light cities at night, which he called Lunetta, and others that would send "
        "sunlight down for power, the Soletta. A fortnight mirror array turns his idea on the Moon: thin mirrors in "
        "lunar orbit that throw a soft daylight over the green fields of the night side, so that crops keep growing "
        "through the long lunar night.",
  strategy="Lights the fields through the two-week lunar night: every green Moon plot the city works yields 1 more food "
           "and 1 more commerce. Needs green Moon terrain in the city's reach.",
  icon='A thin, circular silver mirror in black space above a dark crescent of the Moon, a cone of soft light falling '
       'on a green patch on the night side. Silver, black, soft gold light.')

# Cosmic Perspective (cost column 128)
B(key='HZ_EARTHRISE_GARDENS', kind='REG', name='Earthrise Gardens', tech=CP, cats=[LUNAR],
  adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', or_terrain([GL]))],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(0, 0, 30))],
  props=[('TOURISM', 10)], flav=[('CULTURE', 6), ('GROWTH', 2)],
  summary='+3 happiness, +30 culture, tourism; needs green Moon in reach',
  pedia="On 24 December 1968, from lunar orbit, Bill Anders of Apollo 8 photographed the Earth rising over the grey "
        "horizon of the Moon. The picture, Earthrise, became one of the most famous photographs ever taken, and many "
        "astronauts have described how the sight of the whole Earth changed them - what the writer Frank White called "
        "the overview effect (1987). From the near side of the Moon the Earth neither rises nor sets: it hangs almost "
        "still in the sky and turns. Earthrise Gardens are planted where it is seen best, a public park of the living "
        "Moon that looks back at the world it came from.",
  strategy="A park that looks at the Earth: happiness, culture and visitors for this city. Needs green Moon terrain in "
           "the city's reach.",
  icon='Terraced green gardens and a path with a bench on a lunar hillside, a large half-lit blue-and-white Earth '
       'hanging in a deep blue sky. Green, Earth blue, white.')

# Adaptive Radiation (cost column 130)
B(key='HZ_OPEN_SKY_GRANARY', kind='REG', name='Open-Sky Granary', tech=AR, cats=[MARTIAN],
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrImprovement', or_improvement(['OPEN_SKY_FIELDS', 'STEPPE_FARMSTEAD']))],
  eff=[('YieldChanges', yields(12)), ('iFoodKept', 10), ('ExtraFreeBonuses', free_bonus([('BONUS_BARLEY', 1)]))],
  props=[], flav=[('GROWTH', 7)],
  summary='+12 food, 10 percent of the food kept when the city grows, a free Barley; needs Open-Sky Fields or a '
          'Steppe Farmstead in reach',
  pedia="Grain that grows outdoors comes in all at once at the end of a short summer, and it must be dried, cleaned and "
        "stored before the frost. The granaries of a green Mars are tall elevators of concrete and sintered regolith "
        "beside the farm tracks, with dryers, seed-cleaning lines and cold stores dug into the ground, where the chill "
        "of the Martian winter keeps grain and seed for years. They take in the harvest of the open fields and keep "
        "the cities fed through the winters of a year almost twice as long as Earth's.",
  strategy="Stores the open-air harvest: more food, food kept when the city grows, and Barley. Needs Open-Sky Fields or "
           "a Steppe Farmstead in the city's reach.",
  icon='Tall pale grain elevators beside a field track, a truck unloading golden grain, red hills behind. Concrete '
       'white, grain gold, rust red.')

B(key='HZ_LOW_GRAVITY_ARBORETUM', kind='REG', name='Low-Gravity Arboretum', tech=AR, cats=[LUNAR],
  adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrImprovement', or_improvement(['TUNDRA_MEADOW', 'FROST_HARDY_ORCHARD', 'REGOLITH_GARDENS',
                                                 'BOREAL_WOODLAND']))],
  eff=[('iHealth', 2), ('iHappiness', 2), ('CommerceChanges', commerce(0, 5, 20))],
  props=[], flav=[('CULTURE', 4), ('GROWTH', 4)],
  summary='+2 health, +2 happiness, +20 culture, +5 research; needs a Tundra Meadow, Frost-Hardy Orchard, Regolith '
          'Gardens or Boreal Woodland in reach',
  pedia="In 1806 the English horticulturist Thomas Andrew Knight fixed germinating seeds to a wheel turned by a stream in "
        "his garden and found that their roots grew away from the centre and their shoots towards it: plants steer by "
        "gravity, or by any force that takes its place. On the Moon everything weighs a sixth of what it weighs on "
        "Earth, and trees would grow there in ways no forester has seen. A low-gravity arboretum collects, breeds and "
        "shows the trees and shrubs that thrive there, and its avenues are among the most beautiful walks on the Moon.",
  strategy="A living collection of lunar trees: health, happiness, culture and a little research. Needs a Tundra "
           "Meadow, Frost-Hardy Orchard, Regolith Gardens or Boreal Woodland in the city's reach.",
  icon='An avenue of tall, slender, slightly odd-shaped trees on grey-green ground, a large blue Earth above. '
       'Silver-green, grey, blue.')

# Ecosynthesis (cost column 132)
B(key='HZ_MARTIAN_TIMBER_MILL', kind='REG', name='Martian Timber Mill', tech=ECO, cats=[MARTIAN],
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrImprovement', or_improvement(['BOREAL_WOODLAND']))],
  eff=[('YieldModifiers', yields(0, 5)), ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 2)])),
       ('ExtraFreeBonuses', free_bonus([('BONUS_PRIME_TIMBER', 1)])),
       ('TerrainYieldChanges', terrain_yields([(GM, (0, 1, 0))]))],
  props=[], flav=[('PRODUCTION', 7)],
  summary='+1 production on every green Mars plot the city works, +5 percent production, 2 engineers, a free Prime '
          'Timber; needs a Boreal Woodland in reach',
  pedia="The first tree felled on Mars is an event; the hundred-thousandth is a trade. A timber mill takes the larch, "
        "birch and pine of the boreal woodlands, saws and dries them and turns the offcuts into fibreboard, paper and "
        "wood chemicals. Timber is light, easy to work and keeps its carbon locked in every beam, and on a world "
        "where steel and glass are won with great effort a house of wood is cheap. Its foresters plant two trees for "
        "every one they take.",
  strategy="Wood from the new forests: every green Mars plot the city works yields 1 more production, the city's "
           "production rises, and it gets Prime Timber. Needs a Boreal Woodland in the city's reach.",
  icon='A sawmill shed with a stack of fresh golden larch planks and logs, a green forest slope and a reddish sky '
       'behind. Timber gold, green, rust.')

B(key='HZ_MARTIAN_FOREST_SERVICE', kind='REG', name='Martian Forest Service', tech=ECO, cats=[MARTIAN],
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrImprovement', or_improvement(['BOREAL_WOODLAND']))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 0, 10)),
       ('ImprovementFreeSpecialists', imp_free_spec([('BOREAL_WOODLAND', 1)]))],
  props=[], flav=[('GROWTH', 5), ('CULTURE', 3)],
  summary='1 free specialist for every Boreal Woodland in the city\'s reach, +2 health, +10 culture; needs a Boreal '
          'Woodland in reach',
  pedia="In 1905 the United States put its forest reserves in the care of a Forest Service led by Gifford Pinchot, who "
        "had studied forestry in France and whose rule was the greatest good of the greatest number in the long run. "
        "A Martian Forest Service carries that idea to a new world: rangers, seed orchards, fire watchers and survey "
        "crews who look after every woodland within a city's reach, decide what may be cut and what must stand, and "
        "train the young people who will spend their lives among trees their great-grandparents planted.",
  strategy="Every Boreal Woodland in this city's reach gives the city a free specialist; the city is also healthier and "
           "gains culture. Needs a Boreal Woodland in its reach.",
  icon='A ranger station of logs with a lookout tower above green treetops, a ranger in a green jacket and mask with a '
       'tree seedling. Log brown, forest green, sky blue.')

B(key='HZ_CRATER_LAKE_HATCHERY', kind='REG', name='Crater Lake Hatchery', tech=ECO, cats=[MARTIAN, LUNAR],
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrImprovement', or_improvement(['CRATER_LAKE']))],
  eff=[('YieldChanges', yields(10)), ('iHealth', 2), ('ExtraFreeBonuses', free_bonus([('BONUS_HZ_STURGEON', 1)])),
       ('ImprovementFreeSpecialists', imp_free_spec([('CRATER_LAKE', 1)]))],
  props=[], flav=[('GROWTH', 6)],
  summary='+10 food, +2 health, a free Sturgeon, 1 free specialist for every Crater Lake in reach; needs a Crater Lake '
          'in reach',
  pedia="Fish are the quickest way to bring a new lake to life. Hatcheries of the kind that have restocked the Great "
        "Lakes and the rivers of Europe and Siberia raise hardy cold-water fish - char, whitefish, sturgeon - from "
        "eggs, release them as fingerlings and look after the plankton, insects and water plants they live on. The "
        "hatchery of a crater lake is also its laboratory: it measures the water, keeps the stocks healthy and fills "
        "the city's tables.",
  strategy="Brings the crater lakes to life: food, health and Sturgeon, and every Crater Lake in the city's reach "
           "gives a free specialist. Needs a Crater Lake in the city's reach.",
  icon='Round hatchery tanks beside a blue crater lake, a worker releasing small silver fish from a bucket into the '
       'water. Steel, lake blue, silver.')

# World Wonders
B(key='HZ_SHACKLETON_RIM_GARDENS', kind='WW', name='Shackleton Rim Gardens', tech=AR, cats=[LUNAR],
  adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2),
  gates=[('PrereqOrTerrain', or_terrain([GL])), ('PrereqInCityBuildings', blist(['BUILDING_HZ_LOW_GRAVITY_ARBORETUM']))],
  eff=[('iHappinessPercentPerPopulation', 5), ('CommerceChanges', commerce(0, 0, 50)),
       ('TerrainYieldChanges', terrain_yields([(GL, (2, 0, 0))])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LOW_GRAVITY_ARBORETUM', (0, 0, 10)),
                                              ('BUILDING_HZ_EARTHRISE_GARDENS', (10,))]))],
  props=[('TOURISM', 15)], flav=[('CULTURE', 7), ('GROWTH', 5)],
  summary='+2 food on every green Moon plot of the city, happiness for 5 percent of its people, +50 culture, every '
          'Low-Gravity Arboretum +10 culture and every Earthrise Gardens +10 gold; needs green Moon in reach and a '
          'Low-Gravity Arboretum',
  pedia="In 1837 Wilhelm Beer and Johann Heinrich Maedler wrote that some peaks near the Moon's poles must stand in "
        "almost eternal sunshine, and Camille Flammarion later called such places peaks of eternal light. Modern "
        "surveys found points on the rim of Shackleton crater, at the lunar south pole, that are lit for most of the "
        "year, while the sunless floors of the craters nearby hold water ice. Gardens laid along that rim need no "
        "mirrors: they follow the low Sun around the horizon and drink from the polar ice below, the one place on "
        "the Moon where green things grow without a night. Pilgrims from every world come to walk the rim.",
  strategy="The sunlit rim of the south pole made a garden: more food from this city's green Moon plots, happiness, "
           "great culture, and culture or gold from your other lunar gardens. Needs green Moon terrain in reach and a "
           "Low-Gravity Arboretum in the city.",
  icon='A ring of terraced green gardens following the bright rim of a huge dark crater, a low Sun on the horizon '
       'casting long shadows. Gold light, green, black shadow.',
  splash='The rim of Shackleton crater at the lunar south pole: a narrow ridge of terraced gardens, glasshouses and '
         'paths running along the bright crest in long golden light from a Sun that sits just on the horizon, the '
         'vast crater beside it in total black shadow, a faint glint of ice far below. Walkers in light coats and '
         'masks on the paths; a thin blue haze of new air over the grey highlands, the Earth small and low in the '
         'black sky. Gold, green, deep black, a touch of blue.')

B(key='HZ_HELLAS_LAKE_DISTRICT', kind='WW', name='Hellas Lake District', tech=ECO, cats=[MARTIAN],
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2),
  gates=[('PrereqOrImprovement', or_improvement(['CRATER_LAKE'])),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_CRATER_LAKE_HATCHERY']))],
  eff=[('YieldPerPopChanges', yields(50)), ('CommerceChanges', commerce(0, 0, 60)),
       ('TerrainYieldChanges', terrain_yields([(GM, (1, 0, 1))])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CRATER_LAKE_HATCHERY', (10,)),
                                              ('BUILDING_HZ_OPEN_AIR_PROMENADE', (0, 0, 10))]))],
  props=[('TOURISM', 20)], flav=[('GROWTH', 7), ('CULTURE', 6)],
  summary='+1 food per 2 citizens, +1 food and +1 commerce on every green Mars plot of the city, +60 culture, every '
          'Crater Lake Hatchery +10 gold and every Open-Air Promenade +10 culture; needs a Crater Lake in reach and a '
          'Crater Lake Hatchery',
  pedia="Hellas Planitia is the largest clearly visible impact basin on Mars, about 2,300 kilometres across, and its "
        "floor lies more than 7,000 metres below the planet's mean surface level. The air at the bottom is nearly "
        "twice as dense as at that mean level, about 1,155 pascals, so that liquid water could exist there for a "
        "while even today. On a greened Mars the basin is where open water lasts first and longest: a district of "
        "lakes and wetlands fed by meltwater and imported ice, woods on the slopes and the oldest open-air towns on "
        "the shores. Its lakes draw travellers from every world.",
  strategy="The lake country of Mars: a great deal of food for this city, more from its green land, great culture, "
           "and gold or culture from your hatcheries and promenades across Mars. Needs a Crater Lake in reach and a "
           "Crater Lake Hatchery in the city.",
  icon='A chain of blue lakes among green, wooded slopes inside a vast basin, a small town on one shore, reddish '
       'cliffs far away. Lake blue, green, rust.',
  splash='The floor of the Hellas basin on a greened Mars: a chain of deep blue lakes among reed beds and larch woods, '
         'a small town of steep-roofed houses on the nearest shore with sailboats at a jetty, people in coats and '
         'breathing masks on a lakeside path. Far away the basin walls rise as a faint line of red cliffs under a '
         'sky turning from butterscotch to pale blue, a small Sun low in the west. Blue, green, gold, distant red.')

UNITS = {
    'UNIT_MARTIAN_WORKER': [GM],
    'UNIT_LUNAR_WORKER': [GL],
    'UNIT_CONSTRUCTION_SHIP': [GM, GL],
}


# ====================================================================================== EMIT
def esc(s):
    return s.replace('&', 'and')


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child, x, child))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def imp_type(k):
    return 'IMPROVEMENT_HZ_' + k


def improvement_xml(e):
    t = imp_type(e['key'])
    L = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('ArtDefineTag', 'ART_DEF_' + t), ('bExtraterresial', 1), ('YieldChanges', iyields(*e['base'])),
         ('PrereqTech', e['tech'])]
    if e['flat']:
        L.append(('bRequiresFlatlands', 1))
    L.append(('iAdvancedStartCost', -1))
    if e['up']:
        L.append(('iUpgradeTime', e['uptime']))
    L.append(('iPillageGold', e['pgold']))
    if e['health']:
        L.append(('iHealthPercent', e['health']))
    L.append(('TerrainMakesValids', [('TerrainMakesValid', [('TerrainType', tr), ('bMakesValid', 1)]) for tr in e['terr']]))
    if e['pillage']:
        L.append(('ImprovementPillage', imp_type(e['pillage'])))
    if e['up']:
        L.append(('ImprovementUpgrade', imp_type(e['up'])))
    if e['rungs']:
        L.append(('TechYieldChanges', [('TechYieldChange', [('PrereqTech', tech), ('TechYields', yields(*y))])
                                       for tech, y in e['rungs']]))
    out = ['\t\t<ImprovementInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</ImprovementInfo>')
    return out


def build_xml(e):
    t = 'BUILD_HZ_' + e['key']
    L = [('Type', t), ('Description', 'TXT_KEY_' + t), ('PrereqTech', e['tech']), ('iTime', e['btime']),
         ('iCost', e['bcost']), ('bKill', 0), ('ImprovementType', imp_type(e['key'])),
         ('EntityEvent', 'ENTITY_EVENT_BUILD'), ('HotKey', e['hotkey']), ('iHotKeyPriority', 0),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_impr_%s.dds' % e['key'].lower())]
    out = ['\t\t<BuildInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildInfo>')
    return out


def art_xml(e):
    nif, kfm, scale, iscale, extra = e['art']
    out = ['\t\t<ImprovementArtInfo>',
           '\t\t\t<Type>ART_DEF_%s</Type>' % imp_type(e['key']),
           '\t\t\t<bExtraAnimations>%d</bExtraAnimations>' % extra,
           '\t\t\t<fScale>%s</fScale>' % scale,
           '\t\t\t<fInterfaceScale>%s</fInterfaceScale>' % iscale,
           '\t\t\t<NIF>%s</NIF>' % nif,
           ('\t\t\t<KFM>%s</KFM>' % kfm) if kfm else '\t\t\t<KFM/>',
           '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_impr_%s.dds</Button>' % e['key'].lower(),
           '\t\t</ImprovementArtInfo>']
    return out


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += e['gates']
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 10000)]
    L += e['eff']
    L.append(('iAsset', {'WW': 20, 'NW': 12, 'REG': 6}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L += [('iConquestProb', 100), ('bNukeImmune', 1)]
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def build_text(e):
    return '%s [LINK=%s]%s[\\LINK]' % (e['verb'], imp_type(e['key']), e['name'])


def text_entries():
    out = []
    for e in IMP:
        t = 'TXT_KEY_' + imp_type(e['key'])
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), ('TXT_KEY_BUILD_HZ_' + e['key'], build_text(e))]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def all_names():
    return [e['name'] for e in IMP] + [e['name'] for e in SPEC]


def all_types():
    return ([imp_type(e['key']) for e in IMP] + ['BUILD_HZ_' + e['key'] for e in IMP] +
            ['BUILDING_' + e['key'] for e in SPEC])


def header(kind_root, comment_lines):
    return ['<?xml version=\'1.0\' encoding=\'UTF-8\'?>'] + ['<!-- %s -->' % c for c in comment_lines]


def main():
    M = os.path.join(WT, 'Modules', 'Horizons')
    # improvements
    x = header('', ['Horizons module, batch WT (round 8 "Crescendo"): living worlds - tile improvements that exist only on',
                    'TERRAIN_GREEN_MARS / TERRAIN_GREEN_MOON (made by the live builds BUILD_TERRAFORM_MARS / _MOON).',
                    'Growth (ImprovementUpgrade) advances only while a city works the plot and only once the next stage\'s',
                    'PrereqTech is known (CvPlot::doImprovementUpgrade -> canHaveImprovement). Every stage has its own build.',
                    'Values are shaped against the AI\'s plot value (10 food + 8 production + 6 commerce); see notes_WT.md and',
                    '_work\\verify_wt.py before changing a number.'])
    x += ['<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">', '\t<ImprovementInfos>']
    for e in IMP:
        x += improvement_xml(e)
    x += ['\t</ImprovementInfos>', '</Civ4ImprovementInfos>', '']
    write(os.path.join(M, 'Horizons_WT_CIV4ImprovementInfos.xml'), '\n'.join(x))
    # builds
    x = header('', ['Horizons module, batch WT: one worker build per improvement (the AI weighs only improvements that have',
                    'a build). iTime stays below 10000 (CvWorkerService::GetFastestBuildForImprovementType starts at 10000).',
                    'The units that carry them: zDepend_Horizons_WT_CIV4UnitInfos.xml.'])
    x += ['<Civ4BuildInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<BuildInfos>']
    for e in IMP:
        x += build_xml(e)
    x += ['\t</BuildInfos>', '</Civ4BuildInfos>', '']
    write(os.path.join(M, 'Horizons_WT_CIV4BuildInfos.xml'), '\n'.join(x))
    # art defines
    x = ['<?xml version="1.0" encoding="iso-8859-1"?>',
         '<!-- Horizons module, batch WT: improvement art defines. Header and element order as in P2K_CIV4ArtDefines_Improvement.xml. -->',
         '<!-- Every model is one a live improvement art define already uses (new models are requested in art_WT.tsv); only -->',
         '<!-- the buttons are new. -->',
         '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<ImprovementArtInfos>']
    for e in IMP:
        x += art_xml(e)
    x += ['\t</ImprovementArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(M, 'Horizons_WT_CIV4ArtDefines_Improvement.xml'), '\n'.join(x))
    # buildings
    x = header('', ['Horizons module, batch WT (round 8 "Crescendo"): living worlds - %d ordinary buildings and %d World Wonders,'
                    % (sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW')),
                    'every one gated on green Mars / green Moon land or on a WT improvement in the city\'s work radius',
                    '(CvCity::isValidTerrainForBuildings: an owned plot of the city\'s team in plots(); construction only).',
                    'TerrainYieldChanges add to every plot of that terrain whose working city is this city (CvCity::getYieldChangeAt).'])
    x += ['<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        x += building_xml(e)
    x += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(M, 'Horizons_WT_CIV4BuildingInfos.xml'), '\n'.join(x))
    # unit merge entries
    x = header('', ['Horizons module, batch WT: gives the WT builds to the live workers of Mars and the Moon (and the',
                    'Construction Ship, which carries colony builds on both). Merge entries: Type, Builds (the lists are',
                    'united by CvUnitInfo::copyNonDefaults) and FormationType restated as FORMATION_TYPE_DEFAULT (the live',
                    'value of all three; read() leaves it empty otherwise). None of the three units has CivilizationNames,',
                    'ExtraHoverText or attack / defense combat modifiers. Do not add other tags: a restated tag replaces the live value.'])
    x += ['<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u, terrs in UNITS.items():
        bl = ['BUILD_HZ_' + e['key'] for e in IMP if any(t in terrs for t in e['terr'])]
        x += ['\t\t<UnitInfo>', '\t\t\t<Type>%s</Type>' % u, '\t\t\t<Builds>']
        x += ['\t\t\t\t<BuildType>%s</BuildType>' % b for b in bl]
        x += ['\t\t\t</Builds>', '\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
    x += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(M, 'zDepend_Horizons_WT_CIV4UnitInfos.xml'), '\n'.join(x))
    # text
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(WT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_WT_CIV4GameText.xml'), '\n'.join(txt))
    # art requests
    art = ['id\tkind\tsubject\tbrief']
    for e in IMP:
        i = 'hz_impr_' + e['key'].lower()
        art.append('\t'.join((i, 'icon', e['name'] + ' (tile improvement; also the worker build button)',
                              e['icon'] + ' Button icon: one bold subject, readable at 64 px; no text.')))
        art.append('\t'.join((i, 'model', e['name'] + ' (tile improvement, 1 plot; stands in for the live model in '
                              'Horizons_WT_CIV4ArtDefines_Improvement.xml)', e['model'] + ' Soft blended ground, no '
                              'plot-sized plate (memory c2c-3d-model-pipeline).')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' World Wonder splash; no readable text.')))
    write(os.path.join(WT, 'art_WT.tsv'), '\n'.join(art) + '\n')

    print('written: %d improvements + builds, %d buildings, %d text entries, %d art rows, %d unit merges'
          % (len(IMP), len(SPEC), len(text_entries()), len(art) - 1, len(UNITS)))
    for e in IMP:
        print('  IMP %-20s %-30s base %-12s rungs %s' % (e['key'], e['tech'], e['base'],
                                                        ' '.join('%s%s' % (t.replace('TECH_', '')[:6], y) for t, y in e['rungs'])))
    for e in SPEC:
        print('  %-3s %-30s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
