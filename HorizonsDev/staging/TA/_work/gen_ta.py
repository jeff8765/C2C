# -*- coding: ascii -*-
"""Generator for Horizons batch TA (round 7 "Tapestry", thread "the Arch": building and water engineering).

    python gen_ta.py

ONE table set (TECHS, SPEC, REHOME, GP, HINTS) holds every name, number and text of the batch. It writes:
  techs_TA.tsv, art_TA.tsv, rehome_TA.tsv, gp_names_TA.tsv, hints_TA.json            (batch root)
  Modules\\Horizons\\Horizons_TA_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_TA_CIV4GameText.xml   (technology AND building texts)
Edit here, then re-run; never hand-edit the generated files. verify_ta.py checks the result.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TA))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# The plan's cost columns (content\r7\TECH_PLAN_R7.tsv, column cost_col) - the validator prices buildings by these.
PLAN = {}
for line in open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = line.split('\t')
    if c and c[0] == 'TA':
        PLAN[c[1]] = {'name': c[2], 'era': c[3], 'cost_col': int(c[7])}


def cost(tech, kind):
    return COST_BASE[PLAN[tech]['cost_col']] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):                 # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                        # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonus_or(items):                              # PrereqBonuses: OR list, continuous requirement
    return ('raw', [('Bonus', b) for b in items])


def bprod(pairs, tag='BuildingProductionModifier'):
    return ('raw', [(tag, [('BuildingType', b), ('iProductionModifier', n)]) for b, n in pairs])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def terrains(ts):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in ts])


def terrain_yields(pairs):
    return ('raw', [('TerrainYieldChange', [('TerrainType', t), ('YieldChanges', yields(*y))]) for t, y in pairs])


def specialists(pairs, free=False):
    if free:
        return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def flammability(v):
    return ('Properties', ('raw', [('Property', [('PropertyType', 'PROPERTY_FLAMMABILITY'), ('iPropertyValue', v)])]))


def culture(n):                                   # culture that doubles after 1000 years, as core Earth wonders do
    return [('CommerceChanges', commerce(0, 0, n)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


ARID = ['TERRAIN_DESERT', 'TERRAIN_DUNES', 'TERRAIN_SCRUB', 'TERRAIN_SALT_FLATS', 'TERRAIN_BADLAND']
GRAINS = ['BONUS_WHEAT', 'BONUS_CORN', 'BONUS_RICE', 'BONUS_BARLEY']

# ====================================================================================== TECHNOLOGIES
# type, advisor, flavours, effect ('' = none), quote_source, name (= plan), pedia, quote, strategy, icon brief
TECHS = []


def T(**k):
    TECHS.append(k)


T(type='TECH_HZ_BRICKMAKING', adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:6;FLAVOR_GROWTH:4;FLAVOR_CULTURE:2',
  eff='bGoodyTech:1', qsrc='Genesis 11:3, King James Version of the Bible (Project Gutenberg text, standard 1769 spelling)',
  pedia=(
      "A brick is a block of clay or mud shaped in a mould and hardened, first by the sun and later in a kiln. Hand-shaped "
      "mud bricks were made in the Near East more than ten thousand years ago; the houses of early Jericho were built of "
      "them, mixed with straw so that they would not crack as they dried. The wooden mould turned the craft into a trade: "
      "every brick the same size, so that walls could be laid course upon course and planned in advance. Fired brick, "
      "baked hard in kilns, faced the temples of Mesopotamia and was used on a grand scale in the cities of the Indus "
      "valley after about 2600 BC, where bricks from Harappa to Lothal kept to one proportion of thickness, width and "
      "length, one to two to four. Brick needs only earth, water, straw and fuel, so it let towns grow on river plains "
      "that had no building stone at all. Brickmaking grows out of the settled fields of Agriculture and leads to "
      "Masonry: the bonded wall, the mason's line and the builder's measure."),
  quote='"Go to, let us make brick, and burn them thoroughly. And they had brick for stone, and slime had they for morter." - Genesis 11:3',
  strat="Brickmaking moves the Brick Mason ahead of Masonry and lets your first towns drain their streets.",
  icon="A single rectangular mud brick on its wooden mould, with a few straws sticking out of the clay. Colours: warm "
       "ochre brick, pale yellow straw, dark brown wood.")

T(type='TECH_HZ_LIME_MORTAR', adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:5;FLAVOR_GROWTH:3;FLAVOR_CULTURE:3',
  eff='', qsrc='Vitruvius, De Architectura, Book II, chapter 5 (about 25 BC), translated by Morris Hicky Morgan (1914)',
  pedia=(
      "Burn limestone or chalk hot enough and it gives off carbon dioxide and becomes quicklime; slake the quicklime with "
      "water and it becomes a soft putty that slowly takes carbon dioxide back from the air and turns to stone again. "
      "Mixed with sand it is mortar, which binds bricks and stones into one wall; spread thin it is plaster. Lime burning "
      "is older than pottery: villages of the Levant and Anatolia laid floors of burnt-lime plaster in the eighth "
      "millennium BC, and at Ain Ghazal in Jordan people modelled large human figures of lime plaster over cores of reed. "
      "Lime plaster made cisterns watertight, took the painter's colours in true fresco and, as whitewash, kept houses "
      "clean. The Romans learned to add volcanic ash, which made a mortar that set even under water and led on to "
      "concrete. Lime Mortar needs the cut stone of Masonry and the fuel of the charcoal burners, and it leads to "
      "Sculpture: some of the oldest large statues in the world are made of lime plaster."),
  quote='"Next with regard to lime we must be careful that it is burned from a stone which, whether soft or hard, is in any case white." - Vitruvius',
  strat="Lime Mortar brings the lime kiln and the plasterers, steady production and health for a young city.",
  icon="A squat round stone lime kiln with a white plume of steam and smoke, a heap of white lime at its mouth. Colours: "
       "grey stone, chalk white, orange fire glow.")

T(type='TECH_HZ_THE_ARCH', adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:6;FLAVOR_CULTURE:4;FLAVOR_GROWTH:2',
  eff='', qsrc='Leonardo da Vinci, Notebooks, section 779 (What is an arch?), translated by Jean Paul Richter (1883)',
  pedia=(
      "A true arch is a curve of wedge-shaped stones or bricks, the voussoirs, each pressing against its neighbours so "
      "that the weight of the wall above is turned sideways and down into the supports. It stands on a timber frame, the "
      "centering, until the last stone at the crown, the keystone, locks it. Builders in Mesopotamia and Egypt made "
      "arches and vaults of mud brick long before the Greeks; the storerooms of the Ramesseum at Thebes, built in the "
      "thirteenth century BC, are long brick vaults that still stand, and a city gate at Ashkelon stood on an arch of mud "
      "brick some six centuries earlier. The Etruscans and the Romans made the arch the backbone of public works: "
      "drains, gates, bridges and aqueducts, then the vault and the dome. An arch pushed along a line becomes a barrel "
      "vault; turned about its crown it becomes a dome. The Arch grows out of the cut stone of Sculpture and leads to "
      "Road Building, for the roads crossed rivers and valleys on arches."),
  quote='"The arch is nothing else than a force originated by two weaknesses." - Leonardo da Vinci',
  strat="The Arch brings the vault builders, who speed up aqueducts, bridges and drains, and the first great sewer.",
  icon="A single round stone arch seen from the front, its keystone picked out in a lighter colour. Colours: sandstone "
       "gold, a pale keystone, a deep blue shadow under the arch.")

T(type='TECH_HZ_QANATS', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:8;FLAVOR_PRODUCTION:3;FLAVOR_SCIENCE:2',
  eff='', qsrc='Polybius, Histories, Book X, chapter 28 (2nd century BC), translated by W. R. Paton (Loeb, 1925)',
  pedia=(
      "A qanat is a gently sloping tunnel that taps the groundwater under a hillside and lets it run out by gravity onto "
      "the plain, often many kilometres away, without pumps and with little loss to the desert sun. It is dug from a line "
      "of vertical shafts that give the diggers air and a way to lift the spoil, so that from above a qanat looks like a "
      "row of craters across the desert. The technique appears in Iran in the first millennium BC and spread with the "
      "Persian empire and later with the Arab conquests: karez in Afghanistan and at Turpan, falaj in Oman, foggara in "
      "the Sahara, and on to Spain and the Americas. The Greek historian Polybius recorded that the Persian kings let "
      "those who brought water to dry land farm it for five generations. Where no river ran, towns also stored water in "
      "lined cisterns or reached down to it in stepwells. Qanats need the surveying of City Planning and the tunnelling "
      "of Hydraulic Mining, and they lead to Canal Systems."),
  quote='"At the time when the Persians were the rulers of Asia they gave to those who conveyed a supply of water to places previously unirrigated the right of cultivating the land for five generations." - Polybius',
  strat="Qanats bring water to dry cities: the qanat channel makes desert tiles bear food, and the stepwell and cistern keep a city healthy.",
  icon="A cut-away of desert ground: a row of round shaft mouths on the surface above a sloping tunnel with a thin "
       "line of blue water. Colours: sand ochre, dark brown earth, bright blue water.")

T(type='TECH_HZ_CANAL_LOCKS', adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:7;FLAVOR_PRODUCTION:5;FLAVOR_GROWTH:2',
  eff='iGlobalTradeModifier:5', qsrc='Adam Smith, An Inquiry into the Nature and Causes of the Wealth of Nations (1776), Book I, chapter XI',
  pedia=(
      "A canal must climb the hills that rivers go round. The pound lock does it: a chamber with a gate at each end, "
      "filled or emptied through sluices, that lifts a boat from one level to the next as gently as the water rises. "
      "Earlier canals hauled boats over slipways or let them run down a rush of water through a flash lock, at a cost "
      "to hulls and cargoes. In 984 the Song official Qiao Weiyue built two gates a boat-length apart on the Grand "
      "Canal, the first known pound lock. Locks spread in Europe from the fourteenth century in the Low Countries and "
      "the fifteenth around Milan, where the hinged mitre gate came into use. The Canal du Midi, opened in 1681, "
      "carried boats over a summit between the Atlantic and the Mediterranean. Canal Locks grow out of the trade of "
      "Mercantilism and lead to Geology: canal surveyors read the rock in every cutting, and William Smith drew his "
      "geological map of England from them; the navvies who dug the canals went on to build the railways."),
  quote='"Good roads, canals, and navigable rivers, by diminishing the expense of carriage, put the remote parts of the country more nearly upon a level with those in the neighbourhood of the town." - Adam Smith',
  strat="Canal Locks raise the income of every trade route a little and bring the canal basin, an inland harbour for river cities.",
  icon="A canal lock chamber seen from above: two pairs of wooden mitre gates meeting in a V, blue water between brick "
       "walls. Colours: brick red, dark timber, blue water.")

T(type='TECH_HZ_ELEVATORS', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:6;FLAVOR_PRODUCTION:4;FLAVOR_GOLD:3',
  eff='', qsrc='Louis H. Sullivan, "The Tall Office Building Artistically Considered", Lippincott\'s Magazine, March 1896',
  pedia=(
      "Hoists are ancient, but what kept buildings low was the fear of a snapped rope. In the early 1850s Elisha Otis, a "
      "mechanic at a bedstead factory in Yonkers, New York, fitted a hoist with a spring and ratchet that jammed the "
      "platform against toothed guide rails the moment the rope went slack. In 1854, at the Crystal Palace exhibition in "
      "New York, he rode the platform up and had the rope cut. The first passenger safety elevator went into the E. V. "
      "Haughwout store on Broadway in 1857, and steam, hydraulic and then electric drives followed. The elevator made the "
      "upper floors worth as much as the ground floor; with the iron and steel frame it made the tall office building "
      "possible, and Chicago, rebuilding after the fire of 1871, became its home. Bulk hoists rose beside it: from the "
      "1840s steam-driven bucket elevators lifted grain out of lake ships into towering storehouses at Buffalo. Elevators "
      "belong with the powered hoists and conveyors of the factory age, which the Assembly Line also drew on, and lead to Civil Engineering."),
  quote='"It must be every inch a proud and soaring thing, rising in sheer exultation that from bottom to top it is a unit without a single dissenting line." - Louis Sullivan',
  strat="Elevators bring the Skyscraper a little earlier, the grain elevator for bread-basket cities and the first skyscraper wonder.",
  icon="An open iron elevator cage on two toothed guide rails, its hoisting rope above and a safety ratchet at the "
       "side. Colours: black iron, brass gold, a warm cream background.")

T(type='TECH_HZ_EARTHQUAKE_ENGINEERING', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_GROWTH:4;FLAVOR_PRODUCTION:3',
  eff='', qsrc='Charles Darwin, The Voyage of the Beagle, chapter XIV (Concepcion after the earthquake of 20 February 1835), 1839 / 1845 edition',
  pedia=(
      "Earthquake engineering is the art of making structures that bend without breaking. Traditional builders knew some "
      "of it: after the Lisbon earthquake of 1755 the city was rebuilt with walls braced by a flexible timber cage. The "
      "modern discipline began with measurement. John Milne and his Japanese colleagues founded the Seismological Society "
      "of Japan in 1880 and studied how buildings failed; in 1916 Riki Sano proposed designing buildings for a sideways "
      "force in proportion to their weight; and Tachu Naito's stiff, well-braced Industrial Bank of Japan came through the "
      "Great Kanto earthquake of 1923 almost unharmed. After the Long Beach earthquake of 1933 California's Field Act "
      "put school buildings under seismic rules. Strong-motion recorders, computers and shake tables then turned rules "
      "of thumb into codes: ductile steel and reinforced concrete frames, base isolators that let a building ride on "
      "rubber bearings, and dampers that soak up the sway. Earthquake Engineering builds on Modern Seismology and leads "
      "to New Urbanism: the dense, tall city, even on a fault line."),
  quote='"It is a bitter and humiliating thing to see works, which have cost man so much time and labour, overthrown in one minute." - Charles Darwin',
  strat="Earthquake Engineering brings the shake table laboratory, a research building, and a tower that stands through the worst earthquakes.",
  icon="A tall slim tower standing on small round bearing pads, wavy ground lines beneath it. Colours: steel blue "
       "tower, black bearings, red seismograph zig-zag.")

# ====================================================================================== BUILDINGS
# key (Type without BUILDING_), kind REG/WW/NW, name, tech, adv, sizes = iCost Size/Count/Materials/Complexity,
# gates / eff = ordered (tag, value) lists, obsolete, gp = (unit, points), props, flav, nuke, pedia, strat, icon, splash
SPEC = []


def B(**k):
    SPEC.append(k)


# ---------------------------------------------------------------- Brickmaking
B(key='HZ_COVERED_DRAINS', kind='REG', name='Covered Drains', tech='TECH_HZ_BRICKMAKING', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), obsolete='TECH_MODERN_SANITATION',
  gates=[('PrereqBonuses', bonus_or(['BONUS_CLAY', 'BONUS_FINE_CLAY']))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-1))],
  props=[('DISEASE', -3), ('WATER_POLLUTION', -2)], flav=[('GROWTH', 4)],
  pedia=(
      "The cities of the Indus valley, Mohenjo-daro and Harappa above all, were drained better than most towns of the "
      "world for the next four thousand years. From about 2600 BC almost every house had a bathing floor of fitted brick, "
      "and many had a latrine. Their waste water ran through clay pipes and chutes into brick channels along the streets, "
      "covered with loose bricks or stone slabs that could be lifted for cleaning, with sumps where the silt settled out "
      "before the water ran on. Main drains were large enough for a worker to climb into. Such a system needs bricks of "
      "one size by the hundred thousand, careful levels and a town that keeps it clean, and the Indus cities had all "
      "three."),
  strat="An early, cheap step against disease: drains keep a growing town healthier until modern sanitation replaces them.",
  icon="A street-side brick drain channel with a few covering bricks lifted away to show water below. Colours: "
       "warm brick red, slate blue water, sandy ground.")

# ---------------------------------------------------------------- Lime Mortar
B(key='HZ_LIME_KILN', kind='REG', name='Lime Kiln', tech='TECH_HZ_LIME_MORTAR', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), obsolete='TECH_MODERN_SEISMOLOGY',
  gates=[('Bonus', 'BONUS_STONE'), ('PrereqBonuses', bonus_or(['BONUS_WOOD', 'BONUS_PRIME_TIMBER', 'BONUS_CHARCOAL']))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1)), ('iHealth', -1), flammability(5)],
  props=[('AIR_POLLUTION', 2)], flav=[('PRODUCTION', 5), ('GOLD', 2)],
  pedia=(
      "A lime kiln is a stone or brick shaft into which limestone and fuel are stacked in layers and burned for days at "
      "a red heat, until the stone has given off its carbon dioxide and become quicklime. Cato the Elder, writing on "
      "farming in the second century BC, set down how big to build one and how to keep the fire from going out. Lime was "
      "a builder's staple for mortar, plaster and whitewash, and later a farmer's too, spread on sour fields to sweeten "
      "the soil. The work was hot, smoky and dangerous: quicklime burns skin and eyes, and it heats up fiercely when it "
      "meets water. Ruined kilns stand by old quarries and harbours all over Europe, where limestone and coal came "
      "together."),
  strat="Burns stone into lime: steady production and a little gold for any city with stone and fuel, at the price of smoke.",
  icon="A squat stone lime kiln built into a hillside, flames glowing in its draw arch and white smoke above. Colours: "
       "grey stone, orange fire, white smoke.")

B(key='HZ_PLASTERERS_WORKSHOP', kind='REG', name="Plasterers' Workshop", tech='TECH_HZ_LIME_MORTAR', adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_LIME_KILN']))],
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHealth', 1), flammability(-5)],
  props=[('DISEASE', -2)], flav=[('CULTURE', 4), ('GROWTH', 2)],
  pedia=(
      "Plasterers turned lime into finished walls. A wall of rough stone or mud brick, given coats of lime and sand and a "
      "last coat of fine lime, becomes smooth, bright, harder to burn and easier to keep clean, and a coat of whitewash "
      "every spring kept vermin and damp at bay. On wet lime plaster a painter can lay colours that the lime binds as it "
      "hardens: true fresco, used in Bronze Age Crete and at Thera, in Roman houses and in the churches of Italy. Plasterers "
      "also modelled stucco: cornices, ceilings and the moulded reliefs of Rome, Persia and the Islamic world. In London "
      "the Plaisterers' Company received its royal charter in 1501."),
  strat="Lime-plastered walls make the city a little healthier and safer from fire, and give painters a surface for culture. Needs a Lime Kiln.",
  icon="A plasterer's trowel and hawk with a dollop of white lime plaster, against a half-plastered wall. Colours: "
       "chalk white, steel grey, warm brick.")

# ---------------------------------------------------------------- The Arch
ARCH_WORKS = ['BUILDING_AQUEDUCT', 'BUILDING_BRICK_BRIDGE', 'BUILDING_STONE_BRIDGE', 'BUILDING_SEWER_SYSTEM', 'BUILDING_CISTERN',
              'BUILDING_BATH_HOUSE', 'BUILDING_CITY_GATEHOUSE', 'BUILDING_COLOSSEUM']
B(key='HZ_VAULT_BUILDERS_YARD', kind='REG', name="Vault Builders' Yard", tech='TECH_HZ_THE_ARCH', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), obsolete='TECH_STEEL',
  gates=[('PrereqBonuses', bonus_or(['BONUS_STONE', 'BONUS_BRICKS']))],
  eff=[('YieldChanges', yields(0, 1)), ('BuildingProductionModifiers', bprod([(b, 25) for b in ARCH_WORKS]))],
  props=[], flav=[('PRODUCTION', 5), ('GROWTH', 2)],
  pedia=(
      "Every arch is built twice: first in timber, then in stone. Carpenters raise the centering, a curved wooden frame "
      "that carries the voussoirs while the mortar sets, and masons cut each wedge-shaped stone to its place in the "
      "curve. When the keystone is in, the centering is struck and carried off to the next span. A builders' yard that "
      "kept its templates and centerings could turn out bridges, drain vaults and arcades one after another, and Roman "
      "engineers reused the same frames along a whole aqueduct. In Mesopotamia and Egypt, where timber was scarce, "
      "builders learned to lay mud-brick vaults without centering at all, leaning each ring of bricks against the one "
      "before."),
  strat="Arch builders speed up aqueducts, bridges, sewers, cisterns, baths, gatehouses and arenas in this city, until steel takes over.",
  icon="A curved timber centering frame holding a half-finished stone arch, a mason's mallet resting on it. Colours: "
       "honey timber, pale stone, dark iron.")

# ---------------------------------------------------------------- Qanats
B(key='HZ_QANAT_CHANNEL', kind='REG', name='Qanat Channel', tech='TECH_HZ_QANATS', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrTerrain', terrains(ARID))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-1)), ('bProvidesFreshWater', 1),
       ('TerrainYieldChanges', terrain_yields([('TERRAIN_DESERT', (1,)), ('TERRAIN_SCRUB', (1,)), ('TERRAIN_BADLAND', (1,))]))],
  props=[], flav=[('GROWTH', 7)],
  pedia=(
      "A qanat is dug by specialists, the muqannis, whose craft passed from father to son. They sink a trial well into the "
      "foot of a hill to find the water table, then dig the gently falling tunnel from its outlet upwards, shaft by "
      "shaft, keeping the slope so slight that the water flows without scouring the walls. Where the channel reaches the "
      "surface it fills a pool and runs off into the fields, gardens and town. Water from a qanat was shared by turns, "
      "and in Iran the turns were often timed with a water clock, a small bowl with a hole in it floating on water. The "
      "muqannis also kept the tunnels clear, for a qanat that is not cleaned soon chokes."),
  strat="Brings fresh water to a city in dry country and makes its desert, scrub and badland tiles yield food. The city must have arid land within reach.",
  icon="A line of round shaft mounds crossing desert towards green fields, water emerging from a small arched outlet. "
       "Colours: sand ochre, green fields, blue water.")

B(key='HZ_STEPWELL', kind='REG', name='Stepwell', tech='TECH_HZ_QANATS', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonus_or(['BONUS_STONE', 'BONUS_BRICKS']))],
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1)), ('bProvidesFreshWater', 1)],
  props=[('TOURISM', 1)], flav=[('GROWTH', 4), ('CULTURE', 3)],
  pedia=(
      "In western India the water table rises and falls by many metres between the monsoon and the dry season. The answer "
      "was the stepwell, called vav in Gujarat and baori or baoli in Rajasthan and the north: a deep shaft reached by "
      "long flights of steps, so that people could walk down to the water at whatever level it stood. The steps and "
      "galleries stayed cool in the hottest months, and stepwells became meeting places with shrines and carvings. The "
      "Chand Baori at Abhaneri, from about the ninth century, descends in some thirteen storeys of criss-crossing steps; "
      "the Rani ki Vav at Patan, from the eleventh, is lined with hundreds of carved figures and is a World Heritage "
      "Site."),
  strat="A cool, shady well that gives fresh water, health and a little happiness and culture.",
  icon="Looking down into a deep square stepwell: criss-crossing flights of stone steps descending to dark water. "
       "Colours: sandstone pink, deep shadow, green water.")

# ---------------------------------------------------------------- Canal Locks
B(key='HZ_CANAL_BASIN', kind='REG', name='Canal Basin', tech='TECH_HZ_CANAL_LOCKS', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('bRiver', 1)],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)), ('iTradeRoutes', 1), ('iTradeRouteModifier', 10)],
  props=[('WATER_POLLUTION', 2)], flav=[('GOLD', 5), ('PRODUCTION', 3)],
  pedia=(
      "Where a canal met a town it widened into a basin: a quiet harbour lined with wharves, cranes and warehouses, where "
      "narrow boats and barges tied up to load coal, grain, stone and pottery. A single horse on a towpath could pull a "
      "boat carrying many times the load it could drag on a road, so the canals cut the price of heavy goods wherever "
      "they reached. When the Bridgewater Canal brought coal into Manchester in 1761, the price of coal in the town is "
      "said to have fallen by about half. Basins gathered toll houses, inns, boatyards and stables around them, and in "
      "many cities they are now marinas and waterside quarters."),
  strat="An inland harbour for a river city: an extra trade route, better trade income and a little production and gold.",
  icon="A canal basin seen from a towpath: a laden narrow boat beside a brick warehouse with a hoist door. Colours: "
       "brick red, deep green water, painted boat in red and blue.")

# ---------------------------------------------------------------- Elevators
B(key='HZ_GRAIN_ELEVATOR', kind='REG', name='Grain Elevator', tech='TECH_HZ_ELEVATORS', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonus_or(GRAINS)), ('PrereqOrBuildings', blist(['BUILDING_GRANARY', 'BUILDING_MODERN_GRANARY']))],
  eff=[('iFoodKept', 10), ('CommerceChanges', commerce(3)), ('iTradeRouteModifier', 5)],
  props=[], flav=[('GROWTH', 5), ('GOLD', 3)],
  pedia=(
      "Until the 1840s grain at the great lake port of Buffalo was carried out of the ships on men's backs, a sack at a "
      "time. In 1842 the merchant Joseph Dart and the engineer Robert Dunbar built a steam-powered elevator there: an "
      "endless belt of buckets, an idea of the American millwright Oliver Evans, that scooped grain out of the hold and "
      "lifted it into tall bins, from which it ran down by gravity into canal boats or railway wagons. It could unload a "
      "ship in hours rather than days. Grain elevators spread along the railways of the prairies and became the tallest "
      "buildings in many towns, and when the architect Le Corbusier saw the great concrete elevators of Buffalo he "
      "hailed them as the first fruits of a new age."),
  strat="A bread-basket city stores and ships its grain: it keeps food when it grows and earns gold from trade. Needs a grain resource and a granary.",
  icon="A tall wooden grain elevator beside a railway track, its tower with a sloping spout to a wagon. Colours: "
       "barn red, golden wheat, blue sky.")

# ---------------------------------------------------------------- Earthquake Engineering
B(key='HZ_SHAKE_TABLE_LABORATORY', kind='REG', name='Shake Table Laboratory', tech='TECH_HZ_EARTHQUAKE_ENGINEERING',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY'])), ('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(-5, 6)), ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1), ('SPECIALIST_SCIENTIST', 1)])),
       flammability(-10)],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('PRODUCTION', 2)],
  pedia=(
      "A shake table is a platform driven by hydraulic rams that reproduces the motion of a recorded earthquake, so that "
      "engineers can watch a model, or a whole building, go through it and see exactly where it cracks. John Milne and "
      "Fusakichi Omori experimented with shaking tables in Japan in the 1890s. The modern era began with large "
      "computer-controlled tables, such as the one built by the University of California at Berkeley in 1972; in 2005 "
      "Japan opened E-Defense at Miki, a table of about twenty by fifteen metres that can shake a full-size building of "
      "several storeys. What these laboratories learn goes into the building codes that decide how every new school, "
      "bridge and tower is built."),
  strat="A research laboratory for a powered university city: research, an engineer and a scientist, and safer buildings.",
  icon="A small model building on a square platform with hydraulic rams at its sides and motion lines. Colours: "
       "steel grey, safety yellow, blue.")

# ---------------------------------------------------------------- World Wonders
B(key='HZ_CLOACA_MAXIMA', kind='WW', name='Cloaca Maxima', tech='TECH_HZ_THE_ARCH', adv='ADVISOR_GROWTH',
  sizes=(2, 1, 1, 2),
  gates=[('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 4)])])), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COVERED_DRAINS']))],
  eff=[('iHealth', 3), ('iAreaHealth', 1)] + culture(2),
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('DISEASE', -10), ('WATER_POLLUTION', -5), ('TOURISM', 3)],
  flav=[('GROWTH', 8), ('CULTURE', 2)], nuke=True,
  pedia=(
      "The Great Drain of Rome began, by tradition, under the Tarquin kings in the sixth century BC, as an open channel "
      "draining the marshy valley where the Forum would be built into the Tiber. Over the following centuries it was "
      "walled, vaulted over in stone and buried, until it became an arched tunnel running under the city. Pliny the "
      "Elder ranked the sewers of Rome above all its other works: boats had gone through them under the city when "
      "Agrippa was aedile, in 33 BC, and they had stood for seven hundred years through fires, falling houses and "
      "earthquakes. Its outfall, an arch of three rings of stone, can still be seen in the river "
      "bank near the Ponte Rotto, and parts of it still carry water away from the Forum, some two and a half thousand "
      "years after it was begun."),
  strat="Rome's great vaulted drain keeps this river city, and the cities around it, healthy. Needs Covered Drains and a river.",
  icon_brief="A great stone arch of three rings opening onto a river, dark water flowing out. Colours: "
             "weathered grey tufa, dark green water, moss.",
  splash="Ancient Rome at dusk seen from the Tiber: in the stone embankment a great round arch of three rings of "
         "voussoirs lets a dark stream into the river, while above it temples and the Forum glow in warm light. Workers "
         "with torches stand in a small boat at the mouth of the tunnel. Colours: warm stone, dusk violet, green river.")

B(key='HZ_QANAT_OF_GONABAD', kind='WW', name='Qanat of Gonabad', tech='TECH_HZ_QANATS', adv='ADVISOR_GROWTH',
  sizes=(2, 1, 1, 2),
  gates=[('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 3)])])), ('PrereqInCityBuildings', blist(['BUILDING_HZ_QANAT_CHANNEL']))],
  eff=[('iHealth', 2), ('iFoodKept', 10),
       ('TerrainYieldChanges', terrain_yields([('TERRAIN_DESERT', (0, 0, 1)), ('TERRAIN_SCRUB', (0, 0, 1)),
                                               ('TERRAIN_DUNES', (1,)), ('TERRAIN_SALT_FLATS', (1,))]))] + culture(3),
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('GROWTH', 8), ('CULTURE', 2)], nuke=True,
  pedia=('Under the town of Gonabad in Khorasan, in the east of Iran, runs the Qasabeh qanat, one of the oldest and largest in the world. Tradition dates it to between about 700 and 500 BC, and it still waters the fields of the town. From its mother well, deep under the foot of the hills, the tunnel runs for some thirty-three kilometres and is reached from more than four hundred shafts. For centuries the water was shared out in turns measured by a fenjan, a bowl with a small hole that sank in a basin of water at a steady rate. In 2016 UNESCO inscribed eleven qanats of Iran, the Qasabeh among them, on the World Heritage List as The Persian Qanat.'),
  strat="The great qanat makes dry land richer still: dunes and salt flats yield food and desert and scrub yield commerce in this city. Needs a Qanat Channel.",
  icon_brief="A deep round mother-well shaft seen from its rim, a rope and windlass over it, desert beyond. Colours: "
             "ochre earth, dark shaft, a glint of blue water far below.",
  splash="The plain below the mountains of Khorasan at morning: a long line of round shaft mounds runs across the "
         "desert to a green oasis town with gardens and a mud-brick fortress. In the foreground a muqanni at a "
         "wooden windlass hauls up a leather bucket of earth, and clear water runs out of a stone outlet into a pool. "
         "Colours: ochre and rose desert, vivid green gardens, blue water.")

B(key='HZ_CANAL_DU_MIDI', kind='WW', name='Canal du Midi', tech='TECH_HZ_CANAL_LOCKS', adv='ADVISOR_ECONOMY',
  sizes=(3, 1, 1, 2),
  gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CANAL_BASIN']))],
  eff=[('iTradeRoutes', 2), ('YieldChanges', yields(0, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CANAL_BASIN', (2,))]))] + culture(4),
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 4)], flav=[('GOLD', 7), ('PRODUCTION', 3)], nuke=True,
  pedia=('Pierre-Paul Riquet, a collector of the salt tax in Languedoc with no training as an engineer, solved the problem that had defeated planners since the Romans: how to bring enough water to the summit of a canal across the watershed between the Atlantic and the Mediterranean. He gathered streams from the Montagne Noire into a feeder channel and a great reservoir, the Bassin de Saint-Ferreol, and led them to the summit at the Seuil de Naurouze. Louis XIV authorised the work in 1666, and about twelve thousand labourers, women among them, dug the canal from Toulouse to the Etang de Thau in fifteen years: some 240 kilometres, with oval lock chambers whose curved walls resist the push of the earth, aqueducts and the Malpas tunnel. Riquet spent his own fortune on it and died in 1680, months before it opened. It has been a World Heritage Site since 1996.'),
  strat="Two seas joined: this city gains trade routes and production, and every Canal Basin in your empire earns more gold. Needs a Canal Basin.",
  icon_brief="An oval stone lock chamber with gates at each end, plane trees along the banks. Colours: pale stone, "
             "green water, dark green trees.",
  splash="Southern France in summer: a calm canal lined with tall plane trees, a staircase of oval stone lock chambers "
         "stepping down a hillside with a horse-drawn barge entering the top lock; a lock keeper leans on a balance "
         "beam. In the distance a walled town and a blue ridge of hills. Colours: dappled green, honey stone, sky blue.")

B(key='HZ_HOME_INSURANCE_BUILDING', kind='WW', name='Home Insurance Building', tech='TECH_HZ_ELEVATORS', adv='ADVISOR_ECONOMY',
  sizes=(3, 1, 1, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqBonuses', bonus_or(['BONUS_IRON_WARES', 'BONUS_STEEL_WARES']))],
  eff=[('CommerceChanges', commerce(6)),
       ('GlobalBuildingProductionModifiers', bprod([('BUILDING_SKYSCRAPER', 50)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_SKYSCRAPER', (2,))])),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 5)], flav=[('GOLD', 6), ('PRODUCTION', 3)], nuke=True,
  pedia=('Built in 1884 and 1885 at the corner of LaSalle and Adams streets in Chicago for the Home Insurance Company of New York, the Home Insurance Building is often named as the first skyscraper. Its architect, William Le Baron Jenney, carried much of the weight of its ten storeys on a frame of iron and, in the upper floors, of steel, instead of on thick walls of masonry. The walls no longer had to grow thicker towards the bottom as a building rose, so it could be taller, lighter and fuller of windows, and elevators carried its tenants up. Two more storeys were added in 1891. Within a few years the architects of the Chicago school had carried the steel frame to twenty storeys and more. The building was demolished in 1931 to make way for the Field Building.'),
  strat="The first skyscraper teaches your builders: Skyscrapers are built much faster in every city and each earns extra gold.",
  icon_brief="A ten-storey Victorian office block with rows of tall windows and a heavy cornice. Colours: red-brown "
             "granite and brick, cream window frames, grey sky.",
  splash="Chicago in 1885: on a busy street corner with horse-drawn carts and cable cars rises a new ten-storey office "
         "building of red-brown stone, taller than everything around it; through a cut-away corner we glimpse its "
         "iron and steel skeleton and an elevator car. Bowler-hatted clerks crane their necks. Colours: brick brown, "
         "iron grey, smoky golden light.")

B(key='HZ_TORRE_LATINOAMERICANA', kind='WW', name='Torre Latinoamericana', tech='TECH_HZ_EARTHQUAKE_ENGINEERING',
  adv='ADVISOR_GROWTH', sizes=(3, 1, 2, 3),
  gates=[('iPrereqPopulation', 15), ('PrereqInCityBuildings', blist(['BUILDING_SKYSCRAPER'])), ('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(8, 0, 6)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)), flammability(-25),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SHAKE_TABLE_LABORATORY', (0, 4))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 8)], flav=[('GOLD', 5), ('SCIENCE', 4)], nuke=True,
  pedia=('The Torre Latinoamericana, built for an insurance company, opened in the centre of Mexico City in 1956. It stands on the soft clay of a drained lake bed in a city that distant earthquakes shake often, so it was designed against both: a steel frame braced for sideways forces, on a foundation of deep piles. Its structure was the work of the engineer brothers Leonardo and Adolfo Zeevaert, with Nathan Newmark as consultant, and Augusto H. Alvarez was its architect. At 44 storeys and 182 metres with its antenna it was the tallest building in Latin America. In July 1957 an earthquake of magnitude 7.9 threw down buildings across the city, and the tower stood unharmed. In 1985 an earthquake of magnitude 8.1 destroyed hundreds of buildings and killed thousands of people in Mexico City; the tower stood again.'),
  strat="A tower that rode out the great earthquakes: gold, culture and visitors for this city, and every Shake Table Laboratory does more research. Needs a Skyscraper.",
  icon_brief="A slim glass and steel tower with a tall antenna mast on top. Colours: blue-green glass, silver steel, "
             "a warm evening sky.",
  splash="Mexico City at sunset: a slender blue-glass skyscraper with an antenna mast towers over the old colonial "
         "centre, the domes of churches and the green Alameda park at its feet, volcanoes on the horizon. Faint "
         "seismograph lines run across the sky like a heartbeat. Colours: blue glass, golden light, terracotta roofs.")

# ---------------------------------------------------------------- National Wonder (capstone)
B(key='HZ_ECOLE_DES_PONTS', kind='NW', name='Ecole des Ponts et Chaussees', tech='TECH_HZ_CANAL_LOCKS', adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6),
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_LIME_KILN', 2), ('BUILDING_HZ_VAULT_BUILDERS_YARD', 2),
                                           ('BUILDING_HZ_PLASTERERS_WORKSHOP', 1)]))],
  eff=[('CommerceChanges', commerce(0, 4, 2)), ('iWorkerSpeedModifier', 10),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LIME_KILN', (1,)), ('BUILDING_HZ_VAULT_BUILDERS_YARD', (0, 2)),
                                              ('BUILDING_HZ_PLASTERERS_WORKSHOP', (0, 0, 1)), ('BUILDING_HZ_CANAL_BASIN', (2,))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('EDUCATION', 5)], flav=[('SCIENCE', 5), ('PRODUCTION', 4)], nuke=False,
  pedia=('In 1747 Daniel-Charles Trudaine, who ran the royal roads and bridges of France, set up a drawing office in Paris to train the engineers of the Corps des Ponts et Chaussees, and put the engineer Jean-Rodolphe Perronet in charge. Students learned geometry, mechanics, surveying and drawing, taught one another, and worked on real roads, bridges and canals. Perronet ran the school until his death in 1794 and built bridges with flat arches and slender piers, such as the bridge at Neuilly and the Pont de la Concorde in Paris. The Ecole des Ponts et Chaussees is one of the oldest engineering schools in the world, and its graduates, Navier and Coriolis among them, laid much of the science of structures in the nineteenth century.'),
  strat="The school of the builders: your workers build faster and every lime kiln, vault builders' yard, plasterers' workshop and canal basin pays more. Needs two Lime Kilns, two Vault Builders' Yards and a Plasterers' Workshop.",
  icon_brief="A drawing compass and a stone arch bridge drawn on a sheet of paper. Colours: navy ink, cream paper, "
             "brass.",
  splash="Paris in the 1750s: in a high-ceilinged drawing hall, young engineers in wigs and long coats bend over large "
         "tables covered with plans of bridges and canals, while their director points at a model of a stone arch "
         "bridge with flat, elegant spans. Through the tall window, the Seine. Colours: cream, navy blue, warm gold "
         "light.")

# ====================================================================================== RE-HOMES (proposals)
# type, kind, old_tech, new_tech, why (with the verdict of tools\rehome_check.py)
REHOME = [
    ('BUILDING_BRICK_MASON', 'building', 'TECH_MASONRY', 'TECH_HZ_BRICKMAKING',
     'it IS the brickworks of Brickmaking (moulds and kiln, gives Bricks); rehome_check: column 24 -> 21, EARLIER by 3, '
     'nothing stranded; its Bricks start to work at Masonry (TechCityTrade), the tech right after. VERDICT: SAFE-EARLIER'),
    ('BUILDING_CISTERN', 'building', 'TECH_SANITATION', 'TECH_HZ_QANATS',
     'lined water storage is named in the Qanats plan note (qanats, cisterns, stepwells); rehome_check: column 39 -> 36, '
     'EARLIER by 3, nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BUILDING_SKYSCRAPER', 'building', 'TECH_CIVIL_ENGINEERING', 'TECH_HZ_ELEVATORS',
     'the tall building is the subject of Elevators (plan note: the safety elevator and the steel frame); rehome_check: '
     'column 68 -> 66, EARLIER by 2, nothing stranded (it still needs power and steel or iron wares). VERDICT: SAFE-EARLIER'),
]

# ====================================================================================== GREAT PEOPLE NAMES
GP = [
    ('UNIT_GREAT_ENGINEER', 'Qiao Weiyue', 'Song official who built the first known pound lock on the Grand Canal in 984'),
    ('UNIT_GREAT_ENGINEER', 'Pierre-Paul Riquet', '1609-1680, salt-tax collector of Languedoc who planned and built the Canal du Midi'),
    ('UNIT_GREAT_ENGINEER', 'Jean-Rodolphe Perronet', '1708-1794, first director of the Ecole des Ponts et Chaussees, builder of the Pont de la Concorde'),
    ('UNIT_GREAT_ENGINEER', 'John Smeaton', '1724-1792, rediscovered hydraulic lime for the Eddystone Lighthouse; called himself a civil engineer'),
    ('UNIT_GREAT_ENGINEER', 'Thomas Telford', '1757-1834, canal, road and bridge builder; first president of the Institution of Civil Engineers'),
    ('UNIT_GREAT_ENGINEER', 'James Brindley', '1716-1772, engineer of the Bridgewater Canal'),
    ('UNIT_GREAT_ENGINEER', 'Elisha Otis', '1811-1861, inventor of the safety elevator'),
    ('UNIT_GREAT_ENGINEER', 'William Le Baron Jenney', '1832-1907, architect of the Home Insurance Building, Chicago'),
    ('UNIT_GREAT_ENGINEER', 'Tachu Naito', '1886-1970, Japanese pioneer of earthquake-resistant design'),
    ('UNIT_SCIENTIST', 'John Milne', '1850-1913, English seismologist in Japan, co-founder of the Seismological Society of Japan'),
    ('UNIT_SCIENTIST', 'Fusakichi Omori', '1868-1923, Japanese seismologist (Omori law of aftershocks)'),
    ('UNIT_GREAT_STATESMAN', 'Sextus Julius Frontinus', 'about 40-103, water commissioner of Rome and author of a book on its aqueducts'),
]

HINTS = [
    "A Qanat Channel only helps a city with desert, scrub or badland within reach, but there it makes the dry tiles bear food.",
    "The Ecole des Ponts et Chaussees needs Lime Kilns, Vault Builders' Yards and a Plasterers' Workshop, and then makes every one of them pay more.",
]


# ====================================================================================== emit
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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    k = e['kind']
    L = [('Type', t)]
    if k == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif k == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if k != 'REG':
        L += [('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']), ('fVisibilityPriority', 1)]
    L.append(('PrereqTech', e['tech']))
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], k)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if k != 'REG':
        L.append(('iAsset', 10 if k == 'WW' else 8))
    L.append(('Flavors', flavors(e['flav'])))
    if k == 'WW':
        L.append(('iConquestProb', 100))
    elif k == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e.get('props'):
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))


def bad_chars(s):
    return any(ord(ch) > 126 for ch in s) or any(ch in s for ch in '%<>&\t\n[]')


def check():
    problems = []
    plan_types = set(PLAN)
    seen = set()
    for t in TECHS:
        if t['type'] not in plan_types:
            problems.append('%s not a TA technology of the plan' % t['type'])
        seen.add(t['type'])
        n = words(t['pedia'])
        if not 120 <= n <= 200:
            problems.append('%s pedia %d words (120-200)' % (t['type'], n))
        if len(t['quote']) > 220 or not re.match(r'^"[^"]+" - \S', t['quote']):
            problems.append('%s quote form/length (%d)' % (t['type'], len(t['quote'])))
        for lab in ('pedia', 'quote', 'strat', 'icon', 'qsrc'):
            if bad_chars(t[lab].replace('"', '')):
                problems.append('%s %s bad character' % (t['type'], lab))
        if 'PENDING' in (t['quote'] + t['qsrc'] + t['pedia']).upper():
            problems.append('%s has a PENDING text' % t['type'])
    for p in plan_types - seen:
        problems.append('no row for %s' % p)
    keys = set()
    for e in SPEC:
        k = e['key']
        if k in keys:
            problems.append('duplicate ' + k)
        keys.add(k)
        if e['tech'] not in PLAN:
            problems.append('%s: PrereqTech %s not a TA technology' % (k, e['tech']))
        lo, hi = (90, 160)
        n = words(e['pedia'])
        if not lo <= n <= hi:
            problems.append('%s pedia %d words (%d-%d)' % (k, n, lo, hi))
        if re.search(r'\d', e['strat']):
            problems.append('%s strategy has a digit' % k)
        if len(re.findall(r'[.!?](\s|$)', e['strat'])) > 2:
            problems.append('%s strategy has more than two sentences' % k)
        for lab in ('name', 'pedia', 'strat', 'icon' if e['kind'] == 'REG' else 'icon_brief'):
            if bad_chars(e[lab]):
                problems.append('%s %s bad character' % (k, lab))
        if e['kind'] != 'REG' and bad_chars(e['splash']):
            problems.append('%s splash bad character' % k)
        if e.get('obsolete') and R['techs'][e['obsolete']]['x'] <= PLAN[e['tech']]['cost_col']:
            problems.append('%s obsolete tech not later' % k)
    for t in PLAN:
        if not any(e['tech'] == t and e['kind'] == 'REG' for e in SPEC):
            problems.append('%s unlocks no ordinary building' % t)
    return problems


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')


def main():
    problems = check()
    for e in SPEC:
        print('  %-3s %-34s %-34s %6d  pedia %3d w' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), words(e['pedia'])))
    for t in TECHS:
        print('  TECH %-34s pedia %3d w  quote %3d ch' % (t['type'], words(t['pedia']), len(t['quote'])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
    nreg = sum(1 for e in SPEC if e['kind'] == 'REG')
    nww = sum(1 for e in SPEC if e['kind'] == 'WW')
    nnw = sum(1 for e in SPEC if e['kind'] == 'NW')
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TA (round 7 "Tapestry", thread the Arch): %d buildings, %d World Wonders, %d National '
           'Wonder of building and water engineering -->' % (nreg, nww, nnw),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    write(os.path.join(TA, 'Modules', 'Horizons', 'Horizons_TA_CIV4BuildingInfos.xml'), xml)

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(tag, eng):
        txt.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % esc(eng), '\t</TEXT>'])
    for t in TECHS:
        k = 'TXT_KEY_' + t['type']
        text(k, PLAN[t['type']]['name'])
        text(k + '_PEDIA', t['pedia'])
        text(k + '_QUOTE', t['quote'])
        text(k + '_STRATEGY', t['strat'])
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        text(k, e['name'])
        text(k + '_PEDIA', e['pedia'])
        text(k + '_STRATEGY', e['strat'])
    txt.append('</Civ4GameText>')
    write(os.path.join(TA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TA_CIV4GameText.xml'), txt)

    write(os.path.join(TA, 'techs_TA.tsv'), ['type\tadvisor\tflavors\teffects\tquote_source'] +
          ['\t'.join((t['type'], t['adv'], t['flav'], t['eff'], t['qsrc'])) for t in TECHS])

    art = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        art.append('\t'.join(('hz_tech_' + t['type'][len('TECH_HZ_'):].lower(), 'icon', PLAN[t['type']]['name'] + ' (technology emblem)',
                              t['icon'] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][3:].lower()
        if e['kind'] == 'REG':
            art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' One bold silhouette, readable at 64 pixels; no text.')))
        else:
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'icon', e['name'], e['icon_brief'] + ' One bold silhouette, readable at 64 pixels; no text.')))
            art.append('\t'.join((i, 'splash', e['name'] + ' (' + label + ')',
                                  e['splash'] + ' Same subject as the icon; 720x480 wonder splash; no text.')))
    write(os.path.join(TA, 'art_TA.tsv'), art)

    write(os.path.join(TA, 'rehome_TA.tsv'), ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME])
    write(os.path.join(TA, 'gp_names_TA.tsv'), ['unit\tname\tnote'] + ['\t'.join(r) for r in GP])
    open(os.path.join(TA, 'hints_TA.json'), 'w', encoding='ascii', newline='\n').write(json.dumps(HINTS, indent=1) + '\n')
    print('written: %d techs, %d buildings (%d REG, %d WW, %d NW), %d art rows, %d re-homes, %d names, %d hints' % (
        len(TECHS), len(SPEC), nreg, nww, nnw, len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    if problems:
        sys.exit(1)


if __name__ == '__main__':
    main()
